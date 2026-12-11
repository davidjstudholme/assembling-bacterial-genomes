#!/usr/bin/env python3
"""Select analysis sequences using approved curated assemblies before assembler outputs.

This downstream report does not change original assembly recommendations, assess
biological accuracy, or infer public release status. Approved curated files
must pass sequence-content and assembly-statistics validation.
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from reconcile_strain_identifiers import read_rows
from verify_ncbi_sequences import read_fasta, content_hash

COLUMNS = [
    "isolate_key", "identity_status", "assembler_recommendation_status",
    "preferred_assembler_fasta", "analysis_recommendation_status",
    "preferred_analysis_fasta", "analysis_assembly_type", "analysis_method",
    "curated_approval_date", "curated_content_sha256", "curated_provenance_document",
    "curated_limitations", "assembler_review_flags", "reason",
]
REGISTRY_COLUMNS = [
    "isolate_key", "curated_fasta", "approval_status", "approval_date",
    "contig_count", "total_bp", "sequence_content_sha256",
    "provenance_document", "limitations",
]


def select(preferred, curated, excluded=False):
    if excluded:
        return "research_excluded", "", ""
    if curated:
        return "approved_curated", curated["curated_fasta"], "curated"
    if preferred:
        return "assembler_preference", preferred, "assembler"
    return "review", "", ""


def checked_path(root, value):
    path = Path(value)
    if not value or path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid repository-relative path: " + value)
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError("Missing or external file: " + value)
    return resolved


def load_research_exclusions(root):
    rows = read_rows(root / "research_exclusions.tsv", [
        "isolate_key", "research_status", "reason",
    ])
    exclusions = {}
    for row in rows:
        key = row["isolate_key"]
        if not key or key in exclusions or not row["reason"].strip():
            raise ValueError("Invalid or duplicate research exclusion: " + key)
        if row["research_status"] != "excluded_pending_ABS_clearance":
            raise ValueError("Unrecognised research exclusion status: " + key)
        exclusions[key] = row["reason"]
    return exclusions


def summarise(root):
    exclusions = load_research_exclusions(root)
    recommendations = read_rows(root / "assembly_recommendations.tsv", [
        "isolate_key", "identity_status", "recommendation_status",
        "preferred_fasta", "preferred_method", "review_flags", "reason",
    ])
    keys = [r["isolate_key"] for r in recommendations]
    if not keys or not all(keys) or len(keys) != len(set(keys)):
        raise ValueError("Empty or duplicate isolate keys in recommendations")
    registry = read_rows(root / "curated_assemblies.tsv", REGISTRY_COLUMNS)
    approved = {}
    seen = set()
    for row in registry:
        key, path = row["isolate_key"], row["curated_fasta"]
        if key not in keys or (key, path) in seen or not path:
            raise ValueError("Unknown isolate or duplicate/empty curated entry: " + key)
        seen.add((key, path))
        if row["approval_status"] not in {"approved", "candidate", "rejected"}:
            raise ValueError("Invalid approval status: " + key)
        if key in exclusions or row["approval_status"] != "approved":
            continue
        if key in approved:
            raise ValueError("Multiple approved curated assemblies: " + key)
        if not row["approval_date"] or not row["limitations"].strip():
            raise ValueError("Missing approval date or limitations statement: " + key)
        checked_path(root, row["provenance_document"])
        seqs = read_fasta(checked_path(root, path))
        if (len(seqs) != int(row["contig_count"])
                or sum(map(len, seqs)) != int(row["total_bp"])
                or content_hash(seqs) != row["sequence_content_sha256"]):
            raise ValueError("Approved curated sequence does not match registry: " + key)
        approved[key] = row

    output = []
    for row in sorted(recommendations, key=lambda r: r["isolate_key"]):
        key = row["isolate_key"]
        curated = approved.get(key, {})
        excluded = key in exclusions
        status, path, kind = select(row["preferred_fasta"], curated, excluded)
        if path:
            checked_path(root, path)
        output.append(dict(zip(COLUMNS, [
            key, row["identity_status"], row["recommendation_status"],
            row["preferred_fasta"], status, path, kind,
            "manual_curation" if curated else row["preferred_method"] if path else "",
            curated.get("approval_date", ""), curated.get("sequence_content_sha256", ""),
            curated.get("provenance_document", ""), curated.get("limitations", ""),
            row["review_flags"],
            exclusions[key] if excluded else (
                "submitter_approved_curated_assembly" if curated else row["reason"]),
        ])))
    return output


def self_test():
    assert select("original.fasta", {}) == ("assembler_preference", "original.fasta", "assembler")
    assert select("", {}) == ("review", "", "")
    c = {"curated_fasta": "curated.fasta"}
    assert select("original.fasta", c) == ("approved_curated", "curated.fasta", "curated")
    assert select("", c) == ("approved_curated", "curated.fasta", "curated")
    assert select("original.fasta", c, True) == ("research_excluded", "", "")
    assert select("original.fasta", {}, True) == ("research_excluded", "", "")
    print("Selection self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    root = args.root.resolve()
    rows = summarise(root)
    path = root / "analysis_assembly_recommendations.tsv"
    tmp = path.with_suffix(".tsv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)
    print(f"Wrote {len(rows)} isolate records to {path.name}")
    for status, count in sorted(Counter(r["analysis_recommendation_status"] for r in rows).items()):
        print(f"{status}\t{count}")
    print(f"Selected analysis sequences: {sum(bool(r['preferred_analysis_fasta']) for r in rows)}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit("ERROR: " + str(exc))
