#!/usr/bin/env python3
"""Verify Slovenian original/filtered/prepared FASTA provenance.

This is an offline comparison of local prepared submission files, NOT a
GenBank accession verification. Sequence fingerprints ignore FASTA headers,
line wrapping and contig order, but preserve multiplicity.
"""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

SAMPLES = (3, 5, 6, 8, 30, 31, 32)
BATCH = "si-dec-2026_PRJNA1582809_WGS_2027-12-23"
FIELDS = (
    "sample_id", "original_fasta", "filtered_fasta", "prepared_fasta",
    "original_contigs", "filtered_contigs", "prepared_contigs",
    "original_bp", "filtered_bp", "prepared_bp",
    "removed_contigs", "removed_bp", "added_or_modified_contigs",
    "original_to_filtered_subset", "filtered_to_prepared_identical",
    "filtered_sequence_set_sha256", "prepared_sequence_set_sha256",
)


def fasta(path):
    seqs = []
    parts = []
    with path.open(encoding="ascii") as handle:
        for line in handle:
            if line.startswith(">"):
                if parts:
                    seqs.append("".join(parts).upper())
                    parts = []
            else:
                parts.append(line.strip())
    if parts:
        seqs.append("".join(parts).upper())
    if not seqs or any(not seq for seq in seqs):
        raise ValueError(f"Empty or invalid FASTA: {path}")
    return seqs


def fingerprint(seqs):
    # Canonical sequence-set fingerprint: exact sequences, sorted with
    # duplicate multiplicity, independent of FASTA header/order/wrapping.
    # Length-prefixed bytes avoid ambiguous concatenations.
    h = hashlib.sha256()
    for seq in sorted(seqs):
        data = seq.encode("ascii")
        h.update(len(data).to_bytes(8, "big"))
        h.update(data)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--prepared-root", type=Path,
        default=Path.home() / "ncbi-dec26-slovenian-shortread-prepared")
    parser.add_argument(
        "--output", type=Path,
        default=Path("short-read-first/results/slovenian_submission_identity.tsv"))
    args = parser.parse_args()
    root = args.root.resolve()
    batch = args.prepared_root / BATCH
    output = args.output if args.output.is_absolute() else root / args.output
    results = []
    for n in SAMPLES:
        original_rel = f"si-dec-2026/unicycler-short-reads/{n}/assembly.fasta"
        filtered_rel = f"short-read-first/slovenian-filtered/S{n}.fasta"
        prepared_rel = f"{BATCH}/si-dec-2026_{n}_shortread.fsa"
        original = fasta(root / original_rel)
        filtered = fasta(root / filtered_rel)
        prepared = fasta(args.prepared_root / prepared_rel)
        a, b, c = (Counter(s for s in x) for x in (original, filtered, prepared))
        removed, added = a - b, b - a
        subset = not added
        identical = b == c
        if not subset or not identical:
            raise ValueError(f"S{n}: original/filtered/prepared sequence mismatch")
        results.append({
            "sample_id": f"S{n}",
            "original_fasta": original_rel,
            "filtered_fasta": filtered_rel,
            "prepared_fasta": str(args.prepared_root / prepared_rel),
            "original_contigs": len(original),
            "filtered_contigs": len(filtered),
            "prepared_contigs": len(prepared),
            "original_bp": sum(map(len, original)),
            "filtered_bp": sum(map(len, filtered)),
            "prepared_bp": sum(map(len, prepared)),
            "removed_contigs": sum(removed.values()),
            "removed_bp": sum(len(seq) * count for seq, count in removed.items()),
            "added_or_modified_contigs": sum(added.values()),
            "original_to_filtered_subset": str(subset),
            "filtered_to_prepared_identical": str(identical),
            "filtered_sequence_set_sha256": fingerprint(filtered),
            "prepared_sequence_set_sha256": fingerprint(prepared),
        })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(f"Verified {len(results)} Slovenian filtered/submission FASTA pairs: {output}")
    print(f"Removed contigs: {sum(r['removed_contigs'] for r in results)}")
    print(f"Removed bases: {sum(r['removed_bp'] for r in results)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
