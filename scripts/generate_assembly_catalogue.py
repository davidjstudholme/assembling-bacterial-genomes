#!/usr/bin/env python3
"""Generate a run-level catalogue from tracked Hybracter summaries and Unicycler/SPAdes FASTA files."""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path
from collections import Counter

from assembly_read_mode import read_mode
from assembly_exclusions import load_exclusions, annotate

FIELDS = {
    "Sample": "sample_id",
    "Complete": "hybracter_complete",
    "Total_assembly_length": "assembly_length_bp",
    "Number_of_contigs": "contig_count",
    "Most_accurate_polishing_round": "polishing_round",
    "Longest_contig_length": "longest_contig_bp",
    "Longest_contig_coverage": "longest_contig_coverage",
    "Number_circular_plasmids": "circular_plasmids",
}
COLUMNS = ["project_directory", "bioproject", "run_directory",
           "historical_name_flag", *FIELDS.values(), "source_summary",
           "assembly_method", "assembly_fasta", "assembly_variant",
           "n50_bp", "l50", "gc_percent", "ambiguous_bases", "n_bases",
           "circular_contigs", "source_log", "read_mode", "assembly_status", "exclusion_reason"]


def discover(root):
    # Restrict discovery to tracked files so local scratch runs do not
    # silently change the published catalogue.
    result = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z"], text=True
    )
    return sorted({p for p in result.split("\0") if p})


def collect(root, paths):
    records = []
    seen = set()
    for relative in paths:
        path = Path(relative)
        project = path.parts[0]
        match = re.match(r"^(PRJNA\d+)(?:-|$)", project)
        run = path.parent.parent
        historical = any(re.search(r"(?:^|[._-])(?:old|backup|archive)(?:$|[._-])",
                                   part, re.I) for part in run.parts)
        with (root / path).open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            missing = set(FIELDS) - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"{relative}: missing columns {sorted(missing)}")
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError(f"{relative}: duplicate column headings")
            for row in reader:
                where = f"{relative}:{reader.line_num}"
                if None in row or any(row[k] is None for k in FIELDS):
                    raise ValueError(f"{where}: malformed row")
                values = {v: row[k].strip() for k, v in FIELDS.items()}
                sample = values["sample_id"]
                if not sample or values["hybracter_complete"] not in {"True", "False"}:
                    raise ValueError(f"{where}: invalid sample or Complete value")
                key = (relative, sample)
                if key in seen:
                    raise ValueError(f"{where}: duplicate sample within run: {sample}")
                seen.add(key)
                for field in ("assembly_length_bp", "contig_count", "longest_contig_bp"):
                    if not values[field].isdigit() or int(values[field]) <= 0:
                        raise ValueError(f"{where}: invalid {field}")
                if int(values["longest_contig_bp"]) > int(values["assembly_length_bp"]):
                    raise ValueError(f"{where}: longest contig exceeds assembly length")
                plasmids = values["circular_plasmids"]
                if plasmids != "Unknown" and not plasmids.isdigit():
                    raise ValueError(f"{where}: invalid circular plasmid count")
                records.append({
                    "project_directory": project,
                    "bioproject": match.group(1) if match else "",
                    "run_directory": run.as_posix(),
                    "historical_name_flag": "yes" if historical else "no",
                    **values,
                    "source_summary": relative,
                })
    return sorted(records, key=lambda r: (r["project_directory"],
                                         r["run_directory"], r["sample_id"]))


def fasta_stats(path):
    """Compute contig metrics from DNA FASTA; GC uses A+C+G+T denominator."""
    lengths = []
    counts = Counter()
    length = None
    circular = 0
    marked = 0
    with path.open(encoding="ascii") as handle:
        for number, raw in enumerate(handle, 1):
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                if length is not None:
                    if not length:
                        raise ValueError(f"{path}:{number}: empty contig")
                    lengths.append(length)
                if not line[1:].strip():
                    raise ValueError(f"{path}:{number}: empty FASTA header")
                length = 0
                flag = re.search(r"\bcircular\s*=\s*(true|false)\b", line, re.I)
                if flag:
                    marked += 1
                    circular += flag.group(1).lower() == "true"
            else:
                if length is None:
                    raise ValueError(f"{path}:{number}: sequence before header")
                seq = line.upper()
                if re.search(r"[^ACGTRYSWKMBDHVN]", seq):
                    raise ValueError(f"{path}:{number}: invalid DNA characters")
                counts.update(seq)
                length += len(seq)
    if not length:
        raise ValueError(f"{path}: missing sequence or empty final contig")
    lengths.append(length)
    total = sum(lengths)
    acgt = sum(counts[b] for b in "ACGT")
    cumulative = 0
    for l50, n50 in enumerate(sorted(lengths, reverse=True), 1):
        cumulative += n50
        if cumulative * 2 >= total:
            break
    return {
        "assembly_length_bp": total, "contig_count": len(lengths),
        "longest_contig_bp": max(lengths), "n50_bp": n50, "l50": l50,
        "gc_percent": f"{100 * (counts['G'] + counts['C']) / acgt:.4f}" if acgt else "",
        "ambiguous_bases": total - acgt, "n_bases": counts["N"],
        # Unicycler marks circular contigs explicitly. No marked headers
        # means circularity is unknown unless we know this is Unicycler.
        "circular_contigs": circular if marked == len(lengths) else "",
        "_marked": marked, "_circular": circular,
    }


def enrich_hybracter(root, records, tracked):
    for row in records:
        row["assembly_method"] = "Hybracter"
        status = "complete" if row["hybracter_complete"] == "True" else "incomplete"
        relative = (Path(row["run_directory"]) / "FINAL_OUTPUT" / status /
                    (row["sample_id"] + "_final.fasta")).as_posix()
        if relative not in tracked:
            print(f"WARNING: no tracked final FASTA for {row['source_summary']}: "
                  f"{row['sample_id']}", file=sys.stderr)
            continue
        path = root / relative
        if path.is_symlink():
            raise ValueError(f"{relative}: expected original FASTA, not symlink")
        stats = fasta_stats(path)
        # Retain summary-derived values; report discrepancies rather than
        # silently replacing them.
        for field in ("assembly_length_bp", "contig_count", "longest_contig_bp"):
            if int(row[field]) != stats[field]:
                print(f"WARNING: {relative}: {field}: summary={row[field]}, "
                      f"FASTA={stats[field]}", file=sys.stderr)
        row["assembly_fasta"] = relative
        for field in ("n50_bp", "l50", "gc_percent", "ambiguous_bases", "n_bases",
                      "circular_contigs"):
            row[field] = stats[field]


def collect_unicycler(root, paths, tracked):
    records = []
    for relative in paths:
        path = Path(relative)
        run = path.parent
        project = path.parts[0]
        match = re.match(r"^(PRJNA\d+)(?:-|$)", project)
        sample = run.name[:-len(".unicycler")]
        variant = ""
        if sample.endswith(".unfiltered"):
            sample = sample[:-len(".unfiltered")]
            variant = "unfiltered"
        if not sample:
            raise ValueError(f"{relative}: empty sample name")
        if (root / path).is_symlink():
            raise ValueError(f"{relative}: expected original FASTA, not symlink")
        stats = fasta_stats(root / path)
        # Unicycler uses circular=true on circular contigs; absence of the
        # tag is not proof of linearity. Count explicit positive tags only.
        stats["circular_contigs"] = stats.pop("_circular")
        stats.pop("_marked")
        log = (run / "unicycler.log").as_posix()
        historical = any(re.search(r"(?:^|[._-])(?:old|backup|archive)(?:$|[._-])",
                                   part, re.I) for part in run.parts)
        records.append({
            "project_directory": project,
            "bioproject": match.group(1) if match else "",
            "run_directory": run.as_posix(),
            "historical_name_flag": "yes" if historical else "no",
            "sample_id": sample,
            "assembly_method": "Unicycler",
            "assembly_fasta": relative,
            "assembly_variant": variant,
            "source_log": log if log in tracked else "",
            **stats,
        })
    return records


def collect_spades(root, paths, tracked):
    """Catalogue final contigs, not scaffolds or intermediate k-mer outputs."""
    records = []
    for relative in paths:
        path = Path(relative)
        run = path.parent
        project = path.parts[0]
        match = re.match(r"^(PRJNA\d+)(?:-|$)", project)
        sample = run.name[:-len(".spades")]
        if not sample:
            raise ValueError(f"{relative}: empty sample name")
        if (root / path).is_symlink():
            raise ValueError(f"{relative}: expected original FASTA, not symlink")
        stats = fasta_stats(root / path)
        stats.pop("_marked")
        stats.pop("_circular")
        stats["circular_contigs"] = ""
        log = (run / "spades.log").as_posix()
        historical = any(re.search(r"(?:^|[._-])(?:old|backup|archive)(?:$|[._-])",
                                   part, re.I) for part in run.parts)
        records.append({
            "project_directory": project,
            "bioproject": match.group(1) if match else "",
            "run_directory": run.as_posix(),
            "historical_name_flag": "yes" if historical else "no",
            "sample_id": sample,
            "assembly_method": "SPAdes",
            "assembly_fasta": relative,
            "source_log": log if log in tracked else "",
            **stats,
        })
    return records



def collect_manifest_unicycler(root, tracked, existing):
    """Register local-only Unicycler runs from tracked, immutable QC metadata.

    assembly_fasta is deliberately blank: the original FASTA is untracked,
    and a clean clone cannot use it as a preferred sequence. The actual
    path and file checksum are kept in the supplementary inventory TSV.
    """
    relative = "short-read-first/results/dec26_unicycler_inventory.tsv"
    if relative not in tracked:
        return []
    required = {
        "project_directory", "sample_id", "record_type", "parent_assembly",
        "fasta_path", "file_sha256", "assembly_length_bp", "contig_count",
        "n50_bp", "l50", "longest_contig_bp", "gc_percent",
        "ambiguous_bases", "circular_contigs",
    }
    found = set(existing)
    new = []
    with (root / relative).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{relative}: missing required columns")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{relative}:{reader.line_num}: malformed manifest row")
            if row["record_type"] == "curated_filtered_variant":
                continue  # A curated derivative is NOT an assembly run.
            if row["record_type"] != "original_unicycler_run":
                raise ValueError(f"{relative}:{reader.line_num}: unknown record type")
            project, sample = row["project_directory"], row["sample_id"]
            path = Path(row["fasta_path"])
            if (not project or not sample or path.is_absolute()
                or ".." in path.parts
                or path.as_posix() !=
                f"{project}/unicycler-short-reads/{sample}/assembly.fasta"):
                raise ValueError(f"{relative}:{reader.line_num}: unexpected FASTA path")
            run = path.parent.as_posix()
            key = (run, sample)
            if key in found:
                raise ValueError(f"{relative}:{reader.line_num}: duplicate run/sample")
            found.add(key)
            hashval = row["file_sha256"]
            if not re.fullmatch(r"[0-9a-f]{64}", hashval):
                raise ValueError(f"{relative}:{reader.line_num}: invalid SHA-256")
            for metric in ("assembly_length_bp", "contig_count",
                           "n50_bp", "l50", "longest_contig_bp"):
                if not row[metric].isdigit() or int(row[metric]) <= 0:
                    raise ValueError(f"{relative}:{reader.line_num}: invalid {metric}")
            if int(row["longest_contig_bp"]) > int(row["assembly_length_bp"]):
                raise ValueError(f"{relative}:{reader.line_num}: longest contig exceeds total")
            if int(row["n50_bp"]) > int(row["longest_contig_bp"]):
                raise ValueError(f"{relative}:{reader.line_num}: N50 exceeds longest contig")
            if not row["ambiguous_bases"].isdigit():
                raise ValueError(f"{relative}:{reader.line_num}: invalid ambiguity count")
            if not row["circular_contigs"].isdigit():
                raise ValueError(f"{relative}:{reader.line_num}: invalid circular contig count")
            if int(row["circular_contigs"]) > int(row["contig_count"]):
                raise ValueError(f"{relative}:{reader.line_num}: circular contigs exceed total")
            try:
                gc = float(row["gc_percent"])
            except ValueError:
                raise ValueError(f"{relative}:{reader.line_num}: invalid GC percentage")
            if not (0 <= gc <= 100):
                raise ValueError(f"{relative}:{reader.line_num}: GC out of range")
            # The inventory is trusted as a historical snapshot, NOT silently
            # recomputed from optional local working files.
            new.append({
                "project_directory": project,
                "bioproject": "",
                "run_directory": run,
                "historical_name_flag": "no",
                "sample_id": sample,
                "source_summary": relative,
                "assembly_method": "Unicycler",
                "assembly_fasta": "",
                "assembly_variant": "external_untracked",
                "n50_bp": row["n50_bp"],
                "l50": row["l50"],
                "gc_percent": row["gc_percent"],
                "ambiguous_bases": row["ambiguous_bases"],
                "n_bases": "",
                "circular_contigs": row["circular_contigs"],
                "source_log": "",
                "read_mode": "short_only",
                "assembly_length_bp": row["assembly_length_bp"],
                "contig_count": row["contig_count"],
                "longest_contig_bp": row["longest_contig_bp"],
            })
    if len(new) != 12:
        raise ValueError(f"{relative}: expected 12 original Unicycler runs, got {len(new)}")
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("assembly_runs.tsv"),
                        help="Output path relative to repository root, or absolute path")
    args = parser.parse_args()
    root = args.root.resolve()
    output = (root / args.output).resolve()
    try:
        tracked = set(discover(root))
        paths = sorted(p for p in tracked if p.endswith('/FINAL_OUTPUT/hybracter_summary.tsv'))
        unicycler = sorted(p for p in tracked if p.endswith('.unicycler/assembly.fasta')
                           and not p.startswith('for-submission/'))
        spades = sorted(p for p in tracked if p.endswith('.spades/contigs.fasta')
                        and not p.startswith('for-submission/'))
        if not paths and not unicycler and not spades:
            raise ValueError('No tracked assembly sources found')
        if output != root / "assembly_runs.tsv":
            raise ValueError("Output must be the root assembly_runs.tsv")
        records = collect(root, paths)
        enrich_hybracter(root, records, tracked)
        hybrid_count = len(records)
        records.extend(collect_unicycler(root, unicycler, tracked))
        records.extend(collect_spades(root, spades, tracked))
        existing = {(r["run_directory"], r["sample_id"]) for r in records}
        records.extend(collect_manifest_unicycler(root, tracked, existing))
        for row in records:
            if row.get("assembly_variant") != "external_untracked":
                row['read_mode'] = read_mode(root, row)
        records.sort(key=lambda r: (r['project_directory'], r['run_directory'], r['sample_id']))
        if not records:
            raise ValueError("No assembly records found")
        annotate(records, load_exclusions(root, records))
        # Validate everything before replacing the previous catalogue.
        temporary = output.with_suffix(".tsv.tmp")
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS,
                                    delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
        temporary.replace(output)
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    manifest_count = sum(r.get("assembly_variant") == "external_untracked" for r in records)
    print(f"Wrote {len(records)} assembly records: {hybrid_count} Hybracter "
          f"({len(paths)} summaries), {len(unicycler) + manifest_count} Unicycler "
          f"({len(unicycler)} tracked FASTAs, {manifest_count} manifest-only), "
          f"{len(spades)} SPAdes: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
