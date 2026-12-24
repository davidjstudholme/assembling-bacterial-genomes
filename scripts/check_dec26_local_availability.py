#!/usr/bin/env python3
"""Verify local December Unicycler FASTAs against committed SHA-256 inventory.

Writes a machine-local availability report; does not alter catalogue files or
automatically approve any assembly as preferred. A clean clone with absent
FASTA files produces 'missing' records rather than failing.
"""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from generate_assembly_catalogue import fasta_stats

INVENTORY = "short-read-first/results/dec26_unicycler_inventory.tsv"
CATALOGUE = "assembly_runs.tsv"
QC = "short-read-first/results/rescue_checkm2_quality.tsv"
OUTPUT = "short-read-first/local-reports/dec26_sequence_availability.tsv"
FIELDS = [
    "project_directory", "sample_id", "record_type", "fasta_path",
    "parent_assembly", "isolate_key", "availability_status",
    "review_status", "expected_file_sha256", "observed_file_sha256",
    "assembly_length_bp", "contig_count", "n50_bp", "circular_contigs",
    "checkm2_completeness_pct", "checkm2_contamination_pct", "note",
]


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def file_digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def check_relative(root, relative):
    path = Path(relative)
    if not relative or path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid manifest FASTA path: " + relative)
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("FASTA escapes repository: " + relative)
    return resolved


def check_stats(path, record):
    observed = fasta_stats(path)
    for field in ("assembly_length_bp", "contig_count", "n50_bp",
                  "l50", "longest_contig_bp", "ambiguous_bases"):
        if str(observed[field]) != record[field]:
            return "stat_mismatch:" + field
    if abs(float(observed["gc_percent"]) - float(record["gc_percent"])) > 0.00011:
        return "stat_mismatch:gc_percent"
    if record["record_type"] == "original_unicycler_run":
        if str(observed["_circular"]) != record["circular_contigs"]:
            return "stat_mismatch:circular_contigs"
    return ""


def isolate_key(row):
    sample = row["sample_id"]
    return (sample if sample.startswith("NCPPB_")
            else f"local:{row['project_directory']}:{sample}")


def audit(root, inventory, catalogue, qc):
    runs = {(r["run_directory"], r["sample_id"]): r for r in catalogue}
    qc_by_sample = {r["Name"]: r for r in qc}
    if len(qc_by_sample) != len(qc) or len(qc) != 5:
        raise ValueError("Expected five unique CheckM2 rescue records")
    results = []
    seen = set()
    for record in inventory:
        key = (record["record_type"], record["project_directory"], record["sample_id"])
        if key in seen:
            raise ValueError("Duplicate inventory row: " + repr(key))
        seen.add(key)
        kind = record["record_type"]
        if kind not in ("original_unicycler_run", "curated_filtered_variant"):
            raise ValueError("Unknown record type: " + kind)
        relative = record["fasta_path"]
        path = check_relative(root, relative)
        if kind == "original_unicycler_run":
            run_key = (str(Path(relative).parent), record["sample_id"])
            if run_key not in runs or runs[run_key]["assembly_variant"] != "external_untracked":
                raise ValueError("Missing metadata-only catalogue run: " + repr(run_key))
        elif record["parent_assembly"] != (
                f"si-dec-2026/unicycler-short-reads/{record['sample_id']}/assembly.fasta"):
            raise ValueError("Unexpected filtered variant parent: " + relative)
        expected = record["file_sha256"]
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("Invalid inventory SHA-256: " + relative)
        observed = ""
        reason = "local sequence file not present"
        status = "missing"
        if path.is_file():
            observed = file_digest(path)
            if observed != expected:
                status, reason = "checksum_mismatch", "file bytes differ from committed inventory"
            else:
                problem = check_stats(path, record)
                if problem:
                    status, reason = "stats_mismatch", problem
                else:
                    status, reason = "verified", "SHA-256 and FASTA assembly statistics verified"
        sample = record["sample_id"]
        quality = qc_by_sample.get(sample) if kind == "original_unicycler_run" else None
        completeness, contamination = "", ""
        review = "requires_sequence_verification"
        if quality:
            completeness = quality["Completeness"]
            contamination = quality["Contamination"]
            for manifest_field, checkm_field in (
                ("assembly_length_bp", "Genome_Size"),
                ("contig_count", "Total_Contigs"),
                ("n50_bp", "Contig_N50"),
            ):
                if record[manifest_field] != quality[checkm_field]:
                    raise ValueError(f"{sample}: CheckM2 metadata mismatch: {manifest_field}")
            review = ("candidate_for_manual_review" if status == "verified"
                      else "not_selectable_without_verified_local_fasta")
            reason += "; CheckM2 result is supportive, not automatic approval"
        elif kind == "curated_filtered_variant":
            review = ("curated_variant_verified" if status == "verified"
                      else "curated_variant_not_locally_verified")
        elif status == "verified":
            review = "verified_original_requires_review"
        results.append({
            "project_directory": record["project_directory"],
            "sample_id": sample,
            "record_type": kind,
            "fasta_path": relative,
            "parent_assembly": record["parent_assembly"],
            "isolate_key": isolate_key(record),
            "availability_status": status,
            "review_status": review,
            "expected_file_sha256": expected,
            "observed_file_sha256": observed,
            "assembly_length_bp": record["assembly_length_bp"],
            "contig_count": record["contig_count"],
            "n50_bp": record["n50_bp"],
            "circular_contigs": record["circular_contigs"],
            "checkm2_completeness_pct": completeness,
            "checkm2_contamination_pct": contamination,
            "note": reason,
        })
    if len(results) != 19 or len([r for r in results if r["record_type"] == "original_unicycler_run"]) != 12:
        raise ValueError("Expected 12 original Unicycler assemblies and 7 curated variants")
    return results


def self_test():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        test_path = root / "demo.fasta"
        test_path.write_text(">c1\nACGT\n")
        assert file_digest(test_path) == hashlib.sha256(b">c1\nACGT\n").hexdigest()
        assert check_relative(root, "demo.fasta") == test_path
        try:
            check_relative(root, "../escape.fasta")
        except ValueError:
            pass
        else:
            raise AssertionError("Path traversal not rejected")
        stats = fasta_stats(test_path)
        row = dict(record_type="original_unicycler_run", circular_contigs="0",
                   **{field: str(stats[field]) for field in (
                       "assembly_length_bp", "contig_count", "n50_bp", "l50",
                       "longest_contig_bp", "ambiguous_bases", "gc_percent")})
        assert check_stats(test_path, row) == ""
        row["n50_bp"] = "3"
        assert check_stats(test_path, row) == "stat_mismatch:n50_bp"
    print("Local availability self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path(OUTPUT))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    root = args.root.resolve()
    inventory = read_tsv(root / INVENTORY)
    catalogue = read_tsv(root / CATALOGUE)
    qc = read_tsv(root / QC)
    results = audit(root, inventory, catalogue, qc)
    output = args.output if args.output.is_absolute() else root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tsv.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    temporary.replace(output)
    counts = Counter(row["availability_status"] for row in results)
    print(f"Wrote {len(results)} local sequence records: {output}")
    print("Availability:", ", ".join(f"{status}={count}" for status, count in sorted(counts.items())))
    print("Verified rescue candidates requiring manual review:",
          sum(r["review_status"] == "candidate_for_manual_review" for r in results))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit("ERROR: " + str(exc))
