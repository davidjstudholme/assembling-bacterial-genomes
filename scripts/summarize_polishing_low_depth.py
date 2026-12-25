#!/usr/bin/env python3
"""Summarize positions and clustering of low-depth polishing substitutions.

Uses the previously generated per-site pileup TSV; no new read mapping.
Cluster threshold is a diagnostic distance, not a biological boundary.

Example:
 python3 scripts/summarize_polishing_low_depth.py \
   short-read-first/local-reports/NCPPB_2436/illumina_net.snp_read_support.permissive.tsv
"""
import argparse
import collections
import csv
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tsv", type=Path)
    p.add_argument("--distance", type=int, default=10000,
                   help="Maximum gap in bp between successive unresolved sites")
    p.add_argument("--show", type=int, default=20)
    args = p.parse_args()
    with args.tsv.open(newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    unresolved = sorted(
        (r for r in rows if r["classification"] == "insufficient_depth_lt10"),
        key=lambda r: (r["contig"], int(r["pos1"]))
    )
    print("All SNPs:", len(rows))
    print("Unresolved (<10 A/C/G/T observations):", len(unresolved))
    depths = collections.Counter()
    for row in unresolved:
        depth = int(row["usable_acgt_depth"])
        group = ("zero" if depth == 0 else "1-2" if depth <= 2
                 else "3-5" if depth <= 5 else "6-9")
        depths[group] += 1
    print("Unresolved usable-depth distribution:", dict(sorted(depths.items())))

    clusters = []
    for r in unresolved:
        pos = int(r["pos1"])
        if (clusters and clusters[-1]["chrom"] == r["contig"]
                and pos - clusters[-1]["end"] <= args.distance):
            clusters[-1]["end"] = pos
            clusters[-1]["rows"].append(r)
        else:
            clusters.append({"chrom": r["contig"], "start": pos,
                             "end": pos, "rows": [r]})
    clusters.sort(key=lambda c: (-len(c["rows"]), c["chrom"], c["start"]))
    print(f"Clusters (max successive gap {args.distance:,} bp):", len(clusters))
    print("Top clusters: contig start1 end1 span_bp count zero_depth")
    for c in clusters[:args.show]:
        zero = sum(int(r["usable_acgt_depth"]) == 0 for r in c["rows"])
        print(c["chrom"], c["start"], c["end"],
              c["end"] - c["start"] + 1, len(c["rows"]), zero,
              sep="\t")
    print("Unresolved sites in largest cluster:",
          len(clusters[0]["rows"]) if clusters else 0)
    print("First 15 unresolved sites: contig pos1 usable_depth Medaka_reads Pypolca_reads")
    for r in unresolved[:15]:
        print(r["contig"], r["pos1"], r["usable_acgt_depth"],
              r["medaka_reads"], r["pypolca_reads"], sep="\t")


if __name__ == "__main__":
    main()
