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
import gzip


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


def unaligned_intervals(intervals, length):
    """Return zero-based half-open target gaps between merged PAF spans."""
    merged = []
    for start, end in sorted(intervals):
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    gaps = []
    last = 0
    for start, end in merged:
        if start > last:
            gaps.append((last, start))
        last = end
    if last < length:
        gaps.append((last, length))
    return gaps


def fasta_lengths(path):
    opener = gzip.open if str(path).endswith('.gz') else open
    lengths = {}
    name = None
    with opener(path, 'rt') as inp:
        for line in inp:
            if line.startswith('>'):
                name = line[1:].split()[0]
                if name in lengths:
                    raise ValueError(f'Duplicate FASTA sequence name: {name}')
                lengths[name] = 0
            elif line.strip():
                if name is None:
                    raise ValueError('Sequence before FASTA header')
                lengths[name] += len(line.strip())
    return lengths


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--paf", required=True)
    ap.add_argument("--query-fasta", required=True, help="Full historical draft FASTA, may be .gz")
    ap.add_argument("--target-fasta", required=True, help="Full reviewed chromosome FASTA")
    ap.add_argument("--min-mapq", type=int, default=0)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--top-gaps", type=int, default=20, help="Largest target spans not aligned to draft")
    args = ap.parse_args()
    query_lengths = fasta_lengths(args.query_fasta)
    target_lengths = fasta_lengths(args.target_fasta)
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
            if query_lengths.get(q) != qlen:
                raise ValueError(f"Inconsistent query length: {q}")
            if target_lengths.get(t) != tlen:
                raise ValueError(f"Inconsistent target length: {t}")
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
          "(all query contigs included via FASTA)")
    print(f"Query total FASTA length: {observed_query:,} bp")
    print(f"Query union aligned span: {covered_query:,} bp "
          f"({100*covered_query/observed_query:.3f}% of all query contigs)")
    print(f"Query unaligned span across all contigs: "
          f"{observed_query-covered_query:,} bp")
    print(f"Target union aligned span: {covered_target:,} bp "
          f"({100*covered_target/observed_target:.3f}% of "
          f"PAF-present target sequence)")
    print(f"Target not within any alignment span: "
          f"{observed_target-covered_target:,} bp")
    print(f"Total pairwise matching/alignment bases (non-independent if "
          f"overlapping alignments): {matches:,}/{aln_bases:,} "
          f"({100*matches/aln_bases:.2f}%)")
    print(f"Completely unaligned query contigs: {sum(q_cov.get(q, 0)==0 for q in query_lengths)}")
    print(f"Lowest query covered contigs (up to {args.top}):")
    for q, qlen in sorted(query_lengths.items(),
                         key=lambda item: (q_cov.get(item[0], 0) /
                                           item[1], -item[1]))[:args.top]:
        covered = q_cov.get(q, 0)
        print(f"{q}\tlength={qlen}\tcovered={covered}\t"
              f"fraction={covered/qlen:.4f}\talignments={counts[q]}")
    gaps = []
    for t, length in target_lengths.items():
        gaps.extend((end - start, t, start + 1, end)
                    for start, end in unaligned_intervals(t_intervals[t], length))
    print(f"Target unaligned intervals: {len(gaps)}")
    print(f"Largest {args.top_gaps} unaligned target intervals "
          "(1-based inclusive):")
    for length, chrom, start, end in sorted(gaps, reverse=True)[:args.top_gaps]:
        print(f"{chrom}\t{start}\t{end}\tlength={length}")
    assert sum(gap[0] for gap in gaps) == observed_target - covered_target
    print("CAUTION: union PAF span is not exact base identity; "
          "supplementary/split mappings and repeat copies require "
          "careful inspection. Unaligned entire contigs are omitted "
          "from the query denominator unless external FASTA lengths "
          "are included. Do not equate length difference with missing "
          "genomic sequence.")


if __name__ == "__main__":
    main()
