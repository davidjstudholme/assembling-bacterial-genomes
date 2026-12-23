#!/usr/bin/env python3
"""Prepare unannotated GenBank batch FASTA files from final Hybracter assemblies."""
import argparse
import csv
import hashlib
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

PROJECTS = ("xcc-murray-dec-26", "ncppb-dec-26", "si-dec-2026")
VALID_ID = re.compile(r"[A-Za-z0-9_.:*#-]{1,49}\Z")
DNA = re.compile(r"[ACGTRYSWKMBDHVN]+\Z")
SAFE_SAMPLE = re.compile(r"[A-Za-z0-9_-]+\Z")


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def keyed(records, key):
    result = {}
    for record in records:
        k = record[key]
        if k in result:
            raise ValueError(f"duplicate {key}: {k}")
        result[k] = record
    return result


def write_tsv(path, fields, records):
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def fasta(path):
    header, chunks = None, []
    with path.open(encoding="ascii") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(chunks).upper()
                header, chunks = line[1:], []
                if not header or not header.split():
                    raise ValueError("empty FASTA header")
            elif header is None:
                raise ValueError("sequence before first header")
            else:
                chunks.append(line)
    if header is not None:
        yield header, "".join(chunks).upper()


def metadata(root):
    result = {}
    accessions = {}
    for path in sorted(root.glob("ncbi_biosample_registrations_*.tsv")):
        for row in rows(path):
            project = row["local_project_candidate"]
            if project == "xcc-slovenia":
                project = "si-dec-2026"
            if project not in PROJECTS:
                continue
            key = (project, row["local_sample_candidate"])
            values = tuple(row[k] for k in ("bioproject_accession", "biosample_accession",
                                            "organism", "isolate_or_strain"))
            if key in result and result[key] != values:
                raise ValueError(f"conflicting BioSample registrations: {key}")
            if values[1] in accessions and accessions[values[1]] != key:
                raise ValueError(f"BioSample reused for multiple assemblies: {values[1]}")
            result[key] = values
            accessions[values[1]] = key
    return result


def source_qualifiers(meta, qualifier):
    project, biosample, organism, strain = meta
    if not re.fullmatch(r"PRJNA\d+", project) or not re.fullmatch(r"SAMN\d+", biosample):
        raise ValueError("missing or invalid registered accession")
    for value in (organism, strain):
        if not value.strip() or any(c in value for c in "[]\t\r\n"):
            raise ValueError("invalid organism or strain/isolate")
    return f"[organism={organism}] [{qualifier}={strain}]"


def sequence_equivalence(first, second, circular=False):
    """Exact equivalence, allowing reverse complement and (if circular) rotation."""
    if not first or len(first) != len(second):
        return None
    if first == second:
        return "identical"
    reverse = second.translate(str.maketrans("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN"))[::-1]
    if first == reverse:
        return "reverse complement"
    if circular:
        doubled = first + first
        if second in doubled:
            return "circular rotation"
        if reverse in doubled:
            return "reverse complement and circular rotation"
    return None


def duplicate_replicon_issues(output, audit):
    """Review within-genome redundancy without deleting any sequence."""
    by_length = defaultdict(list)
    for (_, seq), rec in zip(output, audit):
        if seq:
            by_length[len(seq)].append((seq, rec))
    issues = []
    for length, group in by_length.items():
        for i, (first, a) in enumerate(group):
            for second, b in group[i+1:]:
                circular = a["circular"] == b["circular"] == "true"
                relation = sequence_equivalence(first, second, circular)
                pair = f'{a["seqid"]} and {b["seqid"]} ({length} bp)'
                if relation:
                    issues.append(f"duplicate sequence: {pair}; {relation}")
                elif a["contig_type"] == b["contig_type"] == "plasmid":
                    issues.append(f"same-length plasmids: {pair}; not exactly equivalent; review alignment")
    return issues


def load_curation(root):
    """Explicit curator-approved duplicate-plasmid removals, bound to input evidence."""
    decisions = defaultdict(list)
    for row in rows(root / "assembly_curation" / "replicon_curation.tsv"):
        if row["project"] not in PROJECTS or not SAFE_SAMPLE.fullmatch(row["sample"]):
            raise ValueError("invalid curation project or sample")
        if not row["reason"].strip() or not row["approval_date"].strip():
            raise ValueError("curation requires a reason and approval date")
        decisions[row["project"], row["sample"]].append(row)
    return decisions


def apply_curation(output, audit, decisions, complete):
    """Remove only explicitly reviewed, checksum-matching exact circular duplicates."""
    if not decisions:
        return output, audit
    if not complete:
        raise ValueError("duplicate-plasmid curation requires complete Hybracter output")
    indexed = {a["seqid"]: (seq, a) for (_, seq), a in zip(output, audit)}
    drops = {d["drop_seqid"] for d in decisions}
    keeps = {d["keep_seqid"] for d in decisions}
    if len(drops) != len(decisions) or drops & keeps:
        raise ValueError("conflicting duplicate-plasmid curation decisions")
    # Verify every decision before changing any output or audit row.
    for d in decisions:
        drop, keep = d["drop_seqid"], d["keep_seqid"]
        if drop not in indexed or keep not in indexed:
            raise ValueError("curation SeqID missing from assembly")
        first, a = indexed[drop]
        second, b = indexed[keep]
        for rec, expected in ((a, d["drop_sha256"]), (b, d["keep_sha256"])):
            if (rec["contig_type"] != "plasmid" or rec["circular"] != "true"
                    or rec["terminal_ns_removed"] or rec["input_sequence_sha256"] != expected):
                raise ValueError("curation type/topology/checksum mismatch: " + rec["seqid"])
        if not sequence_equivalence(first, second, True):
            raise ValueError("curation plasmids no longer exactly circular-equivalent")
    retained = []
    retained_audit = []
    for record, a in zip(output, audit):
        if a["seqid"] not in drops:
            retained.append(record)
            retained_audit.append(a)
    for d in decisions:
        a = indexed[d["drop_seqid"]][1]
        a.update(output_bp=0, output_sequence_sha256="", curation_action="removed_exact_duplicate",
                 curation_kept_seqid=d["keep_seqid"], curation_reason=d["reason"])
    return retained, retained_audit


def prepare(path, summary, source, complete, decisions=()):
    sample = path.name.removesuffix("_final.fasta")
    stats = keyed(rows(path.with_name(sample + "_per_contig_stats.tsv")), "contig_name")
    if not stats:
        raise ValueError("empty per-contig stats")
    records = list(fasta(path))
    if not records:
        raise ValueError("empty FASTA")
    issues = []
    output = []
    seen = set()
    num_chromosomes = 0
    plasmid_no = 0
    audit = []
    original_total = 0
    for header, seq in records:
        seqid = header.split()[0]
        if not VALID_ID.fullmatch(seqid) or seqid in seen:
            raise ValueError(f"invalid or duplicate SeqID: {seqid}")
        seen.add(seqid)
        if seqid not in stats:
            raise ValueError(f"SeqID absent from stats: {seqid}")
        rec = stats[seqid]
        original_total += len(seq)
        if int(rec["length"]) != len(seq):
            raise ValueError(f"length disagreement: {seqid}")
        stated_len = re.search(r"\blen=(\d+)\b", header)
        if stated_len and int(stated_len[1]) != len(seq):
            raise ValueError(f"header length disagreement: {seqid}")
        if not DNA.fullmatch(seq):
            raise ValueError(f"empty or invalid DNA sequence: {seqid}")
        kind = rec.get("contig_type", "").lower()
        flag = rec.get("circular", "").lower()
        if complete and (kind not in {"chromosome", "plasmid"} or flag not in {"true", "false"}):
            raise ValueError(f"unknown replicon type or topology: {seqid}")
        header_flag = re.search(r"\bcircular=(true|false)\b", header, re.I)
        if header_flag and flag and header_flag[1].lower() != flag:
            raise ValueError(f"header topology disagrees with stats: {seqid}")
        if complete and flag == "false":
            issues.append(f"non-circular {kind} {seqid}: review replicon assignment")
        if complete and kind == "chromosome":
            num_chromosomes += 1
        trimmed = seq.strip("N")
        removed = len(seq) - len(trimmed)
        if removed and flag == "true":
            issues.append(f"{seqid}: terminal Ns on circular replicon")
        if len(trimmed) < 200:
            issues.append(f"{seqid}: under 200 nt after terminal-N trimming")
        if "N" in trimmed:
            issues.append(f"{seqid}: internal Ns require gap review")
        if re.search(r"[^ACGTN]", trimmed):
            issues.append(f"{seqid}: ambiguous IUPAC bases require review")
        qualifiers = source
        if complete and kind == "chromosome":
            qualifiers += " [location=chromosome]"
        elif complete and kind == "plasmid":
            plasmid_no += 1
            qualifiers += f" [plasmid-name=unnamed{plasmid_no}]"
        if complete and flag == "true" and not removed and "N" not in trimmed:
            qualifiers += " [topology=circular] [completeness=complete]"
        output.append((seqid + " " + qualifiers, trimmed))
        audit.append(dict(seqid=seqid, contig_type=kind or "unassigned",
                          circular=flag or "unknown", input_bp=len(seq), output_bp=len(trimmed),
                          terminal_ns_removed=removed, input_sequence_sha256=hashlib.sha256(seq.encode()).hexdigest(),
                          output_sequence_sha256=hashlib.sha256(trimmed.encode()).hexdigest(),
                          curation_action="retained", curation_kept_seqid="", curation_reason=""))
    if seen != set(stats):
        raise ValueError("stats contain contigs absent from final FASTA")
    if original_total != int(summary["Total_assembly_length"]) or len(records) != int(summary["Number_of_contigs"]):
        raise ValueError("final FASTA disagrees with Hybracter assembly summary")
    output, retained_audit = apply_curation(output, audit, decisions, complete)
    issues.extend(duplicate_replicon_issues(output, retained_audit))
    if complete and num_chromosomes != 1:
        issues.append(f"{num_chromosomes} chromosome assignments: review possible mixed culture")
    # Project-specific review gates, NOT general NCBI length or coverage requirements.
    if not 3_000_000 <= original_total <= 9_000_000:
        issues.append("assembly size outside 3–9 Mb project review range")
    coverage = float(summary["Longest_contig_coverage"])
    if coverage < 20:
        issues.append("longest-contig coverage below 20x project review threshold")
    return output, audit, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--project", choices=PROJECTS, action="append")
    parser.add_argument("--out", type=Path, required=True,
                        help="new output directory outside the repository (including for check-only)")
    parser.add_argument("--check-only", action="store_true", help="write reports but not FASTA")
    parser.add_argument("--si-release-date", default="2027-12-23",
                        help="planned embargo end; adjust for actual submission date")
    parser.add_argument("--qualifier", choices=("strain", "isolate"), default="strain",
                        help="verify against the actual BioSample source attribute")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if out == root or root in out.parents:
        parser.error("output must be outside repository to avoid accidental publication")
    release = date.fromisoformat(args.si_release_date)
    if release <= date.today():
        parser.error("Slovenian release date must be in the future")
    meta = metadata(root)
    curation = load_curation(root)
    deferrals = {r["isolate_key"]: r["reason"] for r in rows(root / "submission_deferrals.tsv")}
    exclusions = {(r["run_directory"], r["sample_id"]): r["exclusion_reason"]
                  for r in rows(root / "assembly_exclusions.tsv")}
    submissions = rows(root / "ncbi_submission_status.tsv")
    submitted_accessions = {r["biosample_accession"] for r in submissions if r.get("biosample_accession")}
    submitted_keys = {r["isolate_key"] for r in submissions if r.get("isolate_key")}
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    report, contigs = [], []
    batches = defaultdict(list)
    for project in args.project or PROJECTS:
        run = root / project / "hybracter-hybrid" / "FINAL_OUTPUT"
        summaries = keyed(rows(run / "hybracter_summary.tsv"), "Sample")
        files = defaultdict(list)
        for state in ("complete", "incomplete"):
            for path in sorted((run / state).glob("*_final.fasta")):
                files[path.name.removesuffix("_final.fasta")].append(path)
        samples = sorted(set(files) | set(summaries) | {s for p, s in meta if p == project})
        for sample in samples:
            m = meta.get((project, sample), ("", "", "", ""))
            plan = args.si_release_date if project == "si-dec-2026" else "immediate"
            entry = dict(project=project, sample=sample, bioproject=m[0], biosample=m[1],
                         organism=m[2], strain_or_isolate=m[3], release_plan=plan,
                         assembly_type="", status="HOLD", reason="", input_path="", output_path="",
                         input_bp="", output_bp="", longest_contig_coverage="", fasta_sha256="",
                         curation_removed_bp="", curation_actions="")
            issues = []
            try:
                if not SAFE_SAMPLE.fullmatch(sample):
                    raise ValueError("unsafe local sample name")
                if len(files[sample]) != 1:
                    raise ValueError("no final FASTA available" if not files[sample] else "multiple final FASTAs")
                path = files[sample][0]
                entry["input_path"] = str(path.relative_to(root))
                summary = summaries[sample]
                complete = path.parent.name == "complete"
                if summary["Complete"].lower() != str(complete).lower():
                    raise ValueError("directory and summary completeness disagree")
                entry["assembly_type"] = "non-WGS" if complete else "WGS"
                entry["longest_contig_coverage"] = summary["Longest_contig_coverage"]
                entry["input_bp"] = summary["Total_assembly_length"]
                source = source_qualifiers(m, args.qualifier)
                decisions = curation.get((project, sample), [])
                for d in decisions:
                    if d["input_path"] != entry["input_path"] or d["biosample"] != m[1]:
                        raise ValueError("curation input path or BioSample mismatch")
                output, audit, problems = prepare(path, summary, source, complete, decisions)
                removed = [a for a in audit if a["curation_action"] == "removed_exact_duplicate"]
                entry["curation_removed_bp"] = sum(a["input_bp"] for a in removed)
                entry["curation_actions"] = "; ".join(a["seqid"] + " redundant with " + a["curation_kept_seqid"] for a in removed)
                issues.extend(problems)
                if sample in deferrals:
                    issues.append("recorded submission deferral: " + deferrals[sample])
                if (project + "/hybracter-hybrid", sample) in exclusions:
                    issues.append("recorded assembly exclusion")
                if m[1] in submitted_accessions or sample in submitted_keys:
                    issues.append("existing submission record: reconcile before submitting again")
                entry["output_bp"] = sum(len(seq) for _, seq in output)
                for rec in audit:
                    contigs.append(dict(project=project, sample=sample, **rec))
                if not issues:
                    batch = out / project / m[0] / entry["assembly_type"] / plan
                    name = f"{project}_{sample}.fsa"
                    if not args.check_only:
                        batch.mkdir(parents=True, exist_ok=True)
                        dest = batch / name
                        temp = dest.with_suffix(".tmp")
                        with temp.open("x", encoding="utf-8", newline="\n") as handle:
                            for header, seq in output:
                                handle.write(">" + header + "\n")
                                for start in range(0, len(seq), 80):
                                    handle.write(seq[start:start+80] + "\n")
                        if list(fasta(temp)) != output:
                            temp.unlink()
                            raise ValueError("written FASTA failed round-trip verification")
                        temp.rename(dest)
                        entry["fasta_sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
                        entry["output_path"] = str(dest.relative_to(out))
                        batches[batch].append(dict(biosample_accession=m[1], filename=name,
                                                   assembly_method="Hybracter", assembly_method_version="0.12.0",
                                                   genome_coverage="REVIEW",
                                                   sequencing_technology="Illumina; Oxford Nanopore"))
                    entry["status"] = "PASS_CHECK" if args.check_only else "PREPARED"
            except (ValueError, OSError, KeyError, UnicodeError) as exc:
                issues.append(str(exc))
            if issues:
                entry["status"] = "HOLD"
                entry["reason"] = "; ".join(issues)
            report.append(entry)
    fields = ["project", "sample", "bioproject", "biosample", "organism", "strain_or_isolate",
              "release_plan", "assembly_type", "status", "reason", "input_path", "output_path",
              "input_bp", "output_bp", "longest_contig_coverage", "fasta_sha256",
              "curation_removed_bp", "curation_actions"]
    write_tsv(out / "assembly_audit.tsv", fields, report)
    write_tsv(out / "contig_audit.tsv", ["project", "sample", "seqid", "contig_type", "circular",
              "input_bp", "output_bp", "terminal_ns_removed", "input_sequence_sha256",
              "output_sequence_sha256", "curation_action", "curation_kept_seqid", "curation_reason"], contigs)
    for batch, records in batches.items():
        write_tsv(batch / "genome-info-draft.tsv", list(records[0]), records)
    for status in ("PASS_CHECK", "PREPARED", "HOLD"):
        print(f"{status}: {sum(r['status'] == status for r in report)}")
    print("Review", out / "assembly_audit.tsv")
    return 1 if any(r["status"] == "HOLD" for r in report) else 0


if __name__ == "__main__":
    sys.exit(main())
