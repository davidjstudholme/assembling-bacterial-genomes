#!/usr/bin/env python3
"""Inventory December 2026 Illumina-only Unicycler FASTAs and Slovenian curated variants.

This supplementary manifest records local files and their SHA-256 hashes.
It does not alter assembly_runs.tsv or declare untracked files available
in a fresh clone. Filtered Slovenian sequences are curated variants of
the corresponding Unicycler run, not independent assembly runs.
"""
import argparse
import csv
import hashlib
from pathlib import Path

from generate_assembly_catalogue import fasta_stats

COLUMNS = [
    "project_directory", "sample_id", "record_type", "parent_assembly",
    "fasta_path", "file_sha256", "assembly_length_bp", "contig_count",
    "n50_bp", "l50", "longest_contig_bp", "gc_percent",
    "ambiguous_bases", "circular_contigs", "provenance",
]


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--output", type=Path,
        default=Path("short-read-first/results/dec26_unicycler_inventory.tsv"))
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output if args.output.is_absolute() else root / args.output

    originals = (
        [("ncppb-dec-26", s) for s in ("NCPPB_1106", "NCPPB_4353")]
        + [("xcc-murray-dec-26", s) for s in ("HA14_1", "HA14_2", "LPO1_4")]
        + [("si-dec-2026", str(n)) for n in (3, 5, 6, 8, 30, 31, 32)]
    )
    rows = []
    for project, sample in originals:
        relative = f"{project}/unicycler-short-reads/{sample}/assembly.fasta"
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        stats = fasta_stats(path)
        rows.append({
            "project_directory": project,
            "sample_id": sample,
            "record_type": "original_unicycler_run",
            "parent_assembly": "",
            "fasta_path": relative,
            "file_sha256": sha256_file(path),
            "assembly_length_bp": stats["assembly_length_bp"],
            "contig_count": stats["contig_count"],
            "n50_bp": stats["n50_bp"],
            "l50": stats["l50"],
            "longest_contig_bp": stats["longest_contig_bp"],
            "gc_percent": stats["gc_percent"],
            "ambiguous_bases": stats["ambiguous_bases"],
            "circular_contigs": stats["_circular"],
            "provenance": "Unicycler 0.5.1 Illumina-only assembly; local untracked FASTA",
        })

    for n in (3, 5, 6, 8, 30, 31, 32):
        sample = str(n)
        relative = f"short-read-first/slovenian-filtered/S{n}.fasta"
        parent = f"si-dec-2026/unicycler-short-reads/{n}/assembly.fasta"
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        stats = fasta_stats(path)
        rows.append({
            "project_directory": "si-dec-2026",
            "sample_id": sample,
            "record_type": "curated_filtered_variant",
            "parent_assembly": parent,
            "fasta_path": relative,
            "file_sha256": sha256_file(path),
            "assembly_length_bp": stats["assembly_length_bp"],
            "contig_count": stats["contig_count"],
            "n50_bp": stats["n50_bp"],
            "l50": stats["l50"],
            "longest_contig_bp": stats["longest_contig_bp"],
            "gc_percent": stats["gc_percent"],
            "ambiguous_bases": stats["ambiguous_bases"],
            "circular_contigs": "",  # Filtered FASTAs may lack Unicycler topology tags.
            "provenance": "Contig-subset derivative; prepared submission sequence-set identity verified in slovenian_submission_identity.tsv",
        })
    if len(rows) != 19:
        raise ValueError("Expected 12 original assembly runs and 7 curated variants")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records (12 original Unicycler runs, 7 curated variants): {output}")


if __name__ == "__main__":
    main()
