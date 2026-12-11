#!/usr/bin/env python3
"""Compare documented shallow-coverage Hybracter assemblies with corrected runs."""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

from reconcile_strain_identifiers import read_rows, reconcile
from assembly_exclusions import load_exclusions, eligible_records
from verify_ncbi_sequences import read_fasta, content_hash

METRICS = {
    "TotalSeqs": "contigs", "AlignedSeqs": "aligned_contigs",
    "TotalBases": "bp", "AlignedBases": "aligned_bp", "UnalignedBases": "unaligned_bp",
    "Breakpoints": "breakpoints", "Relocations": "relocations",
    "Translocations": "translocations", "Inversions": "inversions",
    "Insertions": "insertions", "InsertionSum": "insertion_bp",
    "TandemIns": "tandem_insertions", "TandemInsSum": "tandem_insertion_bp",
    "TotalSNPs": "total_snps", "TotalGSNPs": "total_gsnps",
    "TotalIndels": "total_indels", "TotalGIndels": "total_gindels",
}
COLUMNS = ["isolate_key", "corrected_fasta", "shallow_fasta",
           "equivalent_corrected_fastas", "corrected_coverage", "shallow_coverage",
           "corrected_content_sha256", "shallow_content_sha256", "nucmer_version",
           "report_path"] + [
    side + "_" + metric for metric in METRICS.values() for side in ("corrected", "shallow")
] + ["corrected_aligned_percent", "shallow_aligned_percent",
     "corrected_1to1_identity", "shallow_1to1_identity"]


def parse_report(path):
    result = {}
    alignment = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) != 3:
            continue
        label, a, b = fields
        if label in {"1-to-1", "M-to-M"}:
            alignment = label
        if label == "AvgIdentity" and alignment == "1-to-1":
            result["corrected_1to1_identity"] = float(a)
            result["shallow_1to1_identity"] = float(b)
        if label in METRICS:
            for side, value in (("corrected", a), ("shallow", b)):
                key = side + "_" + METRICS[label]
                if key in result:
                    raise ValueError(f"{path}: duplicate metric {label}")
                result[key] = int(value.split("(")[0])
    required = {side + "_" + metric for metric in METRICS.values()
                for side in ("corrected", "shallow")}
    required.update(("corrected_1to1_identity", "shallow_1to1_identity"))
    if required - result.keys():
        raise ValueError(f"{path}: missing report fields {sorted(required - result.keys())}")
    for side in ("corrected", "shallow"):
        total = result[side + "_bp"]
        aligned = result[side + "_aligned_bp"]
        if total <= 0 or aligned + result[side + "_unaligned_bp"] != total:
            raise ValueError(f"{path}: inconsistent aligned bases")
        result[side + "_aligned_percent"] = f"{100 * aligned / total:.8f}"
    return result


def pairs(root, groups, shallow_runs):
    for key, entries in sorted(groups.items()):
        rows = [r for r, _ in entries if r["assembly_method"] == "Hybracter"]
        shallow = [r for r in rows if r["run_directory"] in shallow_runs]
        if not shallow:
            continue
        if len(shallow) != 1 or not re.fullmatch(r"NCPPB_\d+", key):
            raise ValueError(f"{key}: ambiguous shallow run or unresolved identifier")
        low = shallow[0]
        high = [r for r in rows if r["run_directory"] not in shallow_runs
                and r["project_directory"] == low["project_directory"]]
        if not high or any(not r["assembly_fasta"] for r in high + shallow):
            raise ValueError(f"{key}: missing paired assembly")
        if any(int(r["longest_contig_coverage"]) <= int(low["longest_contig_coverage"]) for r in high):
            raise ValueError(f"{key}: unexpected coverage ordering; inspect provenance")
        fingerprints = {r["assembly_fasta"]: content_hash(read_fasta(root / r["assembly_fasta"]))
                        for r in high}
        if len(set(fingerprints.values())) != 1:
            raise ValueError(f"{key}: multiple distinct corrected candidates; review manually")
        high.sort(key=lambda r: (r["historical_name_flag"] == "yes", r["run_directory"], r["sample_id"]))
        yield key, high[0], low, [r["assembly_fasta"] for r in high[1:]], fingerprints[high[0]["assembly_fasta"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", ["run_directory", "sample_id",
            "project_directory", "assembly_method", "assembly_fasta", "historical_name_flag",
            "longest_contig_coverage", "assembly_length_bp", "contig_count"])
        aliases = read_rows(root / "strain_aliases.tsv", ["project_directory", "sample_id",
            "status", "proposed_isolate_id", "note"])
        notes = read_rows(root / "assembly_run_notes.tsv", ["run_directory", "note_type"])
        shallow_runs = {r["run_directory"] for r in notes
                        if r["note_type"] == "expected_genome_size_tenfold_underestimate"}
        if not shallow_runs or not shallow_runs.issubset({r["run_directory"] for r in runs}):
            raise ValueError("Missing or stale shallow-coverage run notes")
        groups = reconcile(eligible_records(runs, load_exclusions(root, runs)), aliases)
        planned = list(pairs(root, groups, shallow_runs))
        if not planned:
            raise ValueError("No eligible pairs")
        version = subprocess.run(["nucmer", "--version"], capture_output=True,
                                 text=True, check=True)
        version = " ".join((version.stdout + version.stderr).split())
        output = []
        for key, high, low, duplicates, high_hash in planned:
            directory = root / "coverage_comparisons" / key
            directory.mkdir(parents=True, exist_ok=True)
            prefix = directory / "comparison"
            print(f"Comparing {key}", flush=True)
            # Always rerun; do not trust an existing report from another comparison.
            subprocess.run(["dnadiff", "-p", str(prefix),
                            str(root / high["assembly_fasta"]),
                            str(root / low["assembly_fasta"])], check=True)
            report = prefix.with_suffix(".report")
            metrics = parse_report(report)
            for side, row in (("corrected", high), ("shallow", low)):
                if (metrics[side + "_bp"] != int(row["assembly_length_bp"])
                        or metrics[side + "_contigs"] != int(row["contig_count"])):
                    raise ValueError(f"{key}: report and catalogue disagree")
            output.append(dict(isolate_key=key, corrected_fasta=high["assembly_fasta"],
                shallow_fasta=low["assembly_fasta"], equivalent_corrected_fastas=";".join(duplicates),
                corrected_coverage=high["longest_contig_coverage"],
                shallow_coverage=low["longest_contig_coverage"], corrected_content_sha256=high_hash,
                shallow_content_sha256=content_hash(read_fasta(root / low["assembly_fasta"])),
                nucmer_version=version, report_path=report.relative_to(root).as_posix(), **metrics))
        path = root / "coverage_comparisons.tsv"
        temporary = path.with_suffix(".tsv.tmp")
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(output)
        temporary.replace(path)
        print(f"Wrote {len(output)} paired coverage comparisons")
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
