#!/usr/bin/env python3
"""Summarize draft-vs-complete minimap2 PAF with interval-union coverage.

Reference = new single-contig NCPPB 2436; query = historical CFBP 7407
draft assembly. Include supplementary hits; prefer --secondary=no to avoid
counting paralogous alternative mappings as independent query coverage.
Reports union of aligned coordinate spans, NOT nucleotide identity, ANI,
or base-perfect structural agreement. Query span can include internal
mismatches/indels. Preserve all raw data.
"""
import argparse
from collections import defaultdict


def merged_coverage(intervals):
    if not intervals:
        return 0
    data = sorted(intervals)
    total = 0
    left, right = data[0]
    for a, b in data[1:]:
        if a <= right:
            right = max(right, b)
        else:
            total += right - left
            left, right = a, b
    return total + right - left


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--paf", required=True)
    ap.add_argument("--min-mapq", type=int, default=0)
    ap.add_argument("--top", type=int, default=12)
    args = ap.parse_args()
    query_lengths = {}
    target_lengths = {}
    q_intervals = defaultdict(list)
    t_intervals = defaultdict(list)
    counts = defaultdict(int)
    matches, aln_bases, alignments = 0, 0, 0
    with open(args.paf) as stream:
        for row in stream:
            if not row.strip() or row.startswith("#"):
                continue
            fields = row.rstrip("\n").split("\t")
            if len(fields) < 12:
                raise ValueError("Expected 12-column minimum PAF")
            q, qlen, qs, qe, strand, t, tlen, ts, te, nm, alen, mq = (
                fields[0], int(fields[1]), int(fields[2]),
                int(fields[3]), fields[4], fields[5],
                int(fields[6]), int(fields[7]), int(fields[8]),
                int(fields[9]), int(fields[10]), int(fields[11]))
            if q in query_lengths and query_lengths[q] != qlen:
                raise ValueError(f"Inconsistent query length: {q}")
            if t in target_lengths and target_lengths[t] != tlen:
                raise ValueError(f"Inconsistent target length: {t}")
            query_lengths[q] = qlen
            target_lengths[t] = tlen
            if mq < args.min_mapq:
                continue
            q_intervals[q].append((qs, qe))
            t_intervals[t].append((ts, te))
            counts[q] += 1
            matches += nm
            aln_bases += alen
            alignments += 1
    if not query_lengths or not target_lengths:
        raise SystemExit("No alignments found; verify PAF and minimap2.")
    q_cov = {q: merged_coverage(iv) for q, iv in q_intervals.items()}
    t_cov = {t: merged_coverage(iv) for t, iv in t_intervals.items()}
    observed_query = sum(query_lengths.values())
    observed_target = sum(target_lengths.values())
    covered_query = sum(q_cov.values())
    covered_target = sum(t_cov.values())
    print(f"PAF alignments: {alignments}, MAPQ >= {args.min_mapq}")
    print(f"Query contigs appearing in PAF: {len(query_lengths)} "
          "(unaligned contigs cannot be counted without a full FASTA index)")
    print(f"Query total length represented in PAF: {observed_query:,} bp")
    print(f"Query union aligned span: {covered_query:,} bp "
          f"({100*covered_query/observed_query:.3f}% of PAF-present contigs)")
    print(f"Query unaligned span within PAF-present contigs: "
          f"{observed_query-covered_query:,} bp")
    print(f"Target union aligned span: {covered_target:,} bp "
          f"({100*covered_target/observed_target:.3f}% of "
          f"PAF-present target sequence)")
    print(f"Target not within any alignment span: "
          f"{observed_target-covered_target:,} bp")
    print(f"Total pairwise matching/alignment bases (non-independent if "
          f"overlapping alignments): {matches:,}/{aln_bases:,} "
          f"({100*matches/aln_bases:.2f}%)")
    print(f"Lowest query covered contigs (up to {args.top}):")
    for q, qlen in sorted(query_lengths.items(),
                         key=lambda item: (q_cov.get(item[0], 0) /
                                           item[1], -item[1]))[:args.top]:
        covered = q_cov.get(q, 0)
        print(f"{q}\tlength={qlen}\tcovered={covered}\t"
              f"fraction={covered/qlen:.4f}\talignments={counts[q]}")
    print("CAUTION: union PAF span is not exact base identity; "
          "supplementary/split mappings and repeat copies require "
          "careful inspection. Unaligned entire contigs are omitted "
          "from the query denominator unless external FASTA lengths "
          "are included. Do not equate length difference with missing "
          "genomic sequence.")


if __name__ == "__main__":
    main()
