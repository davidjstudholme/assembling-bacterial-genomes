#!/usr/bin/env python3
"""Audit historical-draft-unmatched spans overlapping NCPPB2436 repeat arms.

PAF target = dnaA-oriented reviewed chromosome (length 5,328,449).
Original repeat boundaries are one-based inclusive in the second-rotated
pre-Dnaapler coordinate system. No new mapping or changes to FASTA.
Coverage here means union of PAF *alignment spans*, not nucleotide identity.
"""
import argparse
from collections import defaultdict
from summarize_ncppb2436_historical_paf import merged_coverage, unaligned_intervals

SIZE = 5328449
DNAA_START_OLD = 5015613  # old 1-based coordinate that becomes new position 1
REGIONS_OLD = {
    "left_inverted_repeat": (2692822, 2706558),
    "intervening_region": (2706559, 2728449),
    "right_inverted_repeat": (2728450, 2742187),
}


def old_to_new(p):
    return ((p - DNAA_START_OLD) % SIZE) + 1


def overlap(a, b, c, d):
    """Intersection of two 0-based half-open intervals."""
    return max(0, min(b, d) - max(a, c))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--paf", required=True)
    ap.add_argument("--top-gaps", type=int, default=12)
    args = ap.parse_args()
    intervals = defaultdict(list)
    targets = {}
    with open(args.paf) as stream:
        for line in stream:
            if not line.strip() or line.startswith("#"):
                continue
            f = line.rstrip().split("\t")
            if len(f) < 12:
                raise ValueError("Malformed PAF")
            chrom, length, start, end = f[5], int(f[6]), int(f[7]), int(f[8])
            if targets and (chrom not in targets or targets[chrom] != length):
                raise ValueError("Expected exactly one target chromosome with stable length")
            targets[chrom] = length
            intervals[chrom].append((start, end))
    if len(targets) != 1:
        raise ValueError("Expected one dnaA-oriented reference target")
    chrom, length = next(iter(targets.items()))
    if length != SIZE:
        raise ValueError(f"Reference length {length} differs from expected {SIZE}")
    gaps = unaligned_intervals(intervals[chrom], SIZE)
    uncovered = sum(end - start for start, end in gaps)
    if uncovered != SIZE - merged_coverage(intervals[chrom]):
        raise ValueError("Inconsistent interval union")
    print(f"Target: {chrom}; length={SIZE:,}")
    print(f"PAF uncovered span: {uncovered:,} bp across {len(gaps)} intervals")
    converted = {}
    for label, (left, right) in REGIONS_OLD.items():
        a, b = old_to_new(left), old_to_new(right)
        if a > b:
            raise ValueError("One of the regions unexpectedly crosses dnaA origin")
        converted[label] = (a - 1, b)
        covered = sum(overlap(start, end, a - 1, b) for start, end in gaps)
        print(f"{label}: old={left}-{right}; dnaA={a}-{b}; "
              f"length={right-left+1:,}; unmatched={covered:,} bp "
              f"({100*covered/(right-left+1):.2f}% of region)")
    repeat_unmatched = sum(
        sum(overlap(start, end, *converted[name]) for start, end in gaps)
        for name in ("left_inverted_repeat", "right_inverted_repeat"))
    all_three_unmatched = sum(
        sum(overlap(start, end, *converted[name]) for start, end in gaps)
        for name in converted)
    print(f"Two repeat arms combined: {repeat_unmatched:,} / "
          f"{uncovered:,} unmatched bp "
          f"({100*repeat_unmatched/uncovered:.2f}% of all unmatched)")
    print(f"Two repeat arms + intervening region: {all_three_unmatched:,} / "
          f"{uncovered:,} unmatched bp "
          f"({100*all_three_unmatched/uncovered:.2f}% of all unmatched)")
    print(f"Remaining unmatched outside this entire structure: "
          f"{uncovered-all_three_unmatched:,} bp")
    print("Largest gap intersections with either repeat arm "
          "(1-based inclusive dnaA coordinates):")
    hits = []
    for start, end in gaps:
        bp = sum(overlap(start, end, *converted[name])
                 for name in ("left_inverted_repeat", "right_inverted_repeat"))
        if bp:
            hits.append((bp, start + 1, end, end - start))
    for bp, a, b, length in sorted(hits, reverse=True)[:args.top_gaps]:
        print(f"{a}-{b}\tunaligned={length}\tin_repeats={bp}")
    print("Note: PAF span gaps can reflect draft assembly fragmentation, "
          "repeat multi-mapping and mapping thresholds. They are not "
          "direct measurements of absent biological sequence.")


if __name__ == "__main__":
    main()
