#!/usr/bin/env python3
"""Audit ONT primary alignment continuity over an arbitrary reference junction.

Counts independent read identifiers whose single primary alignment spans
--flank bases on each side of a given 1-based left-base boundary.
Only one primary alignment is expected per read, but deduplicates
read identifiers explicitly. CIGAR filtering tests total deletions
and reference skips; it does not validate nucleotide sequence.
"""
import argparse
import re
import subprocess

PAT = re.compile(r"(\d+)([MIDNSHP=X])")


def cigar_metrics(cigar):
    offset = span = deletion = skipped = 0
    for match in PAT.finditer(cigar):
        if match.start() != offset:
            raise ValueError("Invalid CIGAR: " + cigar)
        count, op = int(match[1]), match[2]
        if op in "MDN=X":
            span += count
        if op == "D":
            deletion += count
        if op == "N":
            skipped += count
        offset = match.end()
    if offset != len(cigar):
        raise ValueError("Invalid CIGAR: " + cigar)
    return span, deletion, skipped


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", required=True)
    p.add_argument("--contig", required=True)
    p.add_argument("--boundary", type=int, required=True,
                   help="1-based base immediately LEFT of the proposed join")
    p.add_argument("--flank", type=int, default=2000)
    p.add_argument("--max-deletion", type=int, default=100)
    a = p.parse_args()
    if a.flank <= 0 or a.boundary < a.flank or a.max_deletion < 0:
        p.error("Invalid boundary, flank or max-deletion")
    left = a.boundary - a.flank + 1
    right = a.boundary + a.flank
    cmd = ["samtools", "view", "-F", "0x904",
           a.bam, f"{a.contig}:{left}-{right}"]
    overlapping = set()
    spanning = {}
    with subprocess.Popen(cmd, text=True, stdout=subprocess.PIPE) as proc:
        for line in proc.stdout:
            f = line.rstrip("\n").split("\t")
            if len(f) < 6:
                raise ValueError("Malformed SAM record")
            name, start, mapq, cigar = f[0], int(f[3]), int(f[4]), f[5]
            ref_span, deletion, skipped = cigar_metrics(cigar)
            if ref_span == 0:
                continue
            overlapping.add(name)
            end = start + ref_span - 1
            if start > left or end < right:
                continue
            clean = deletion <= a.max_deletion and skipped == 0
            # Keep strongest available primary alignment if data anomalous.
            if name not in spanning or mapq > spanning[name][0]:
                spanning[name] = (mapq, clean)
        if proc.wait() != 0:
            raise RuntimeError("samtools view failed")
    mapq0 = sum(mq == 0 for mq, _ in spanning.values())
    mapq1_19 = sum(1 <= mq < 20 for mq, _ in spanning.values())
    mapq20 = sum(mq >= 20 for mq, _ in spanning.values())
    clean = sum(c for _, c in spanning.values())
    clean_high = sum(mq >= 20 and c for mq, c in spanning.values())
    print(f"Contig: {a.contig}")
    print(f"Reference junction: between {a.boundary} and {a.boundary+1}")
    print(f"Required spanning interval: {left}-{right}, "
          f"{a.flank} bp each side")
    print(f"Primary overlapping read identifiers: {len(overlapping)}")
    print(f"Primary spanning read identifiers: {len(spanning)}")
    print(f"Spanning MAPQ0: {mapq0}")
    print(f"Spanning MAPQ1-19: {mapq1_19}")
    print(f"Spanning MAPQ20+: {mapq20}")
    print(f"Spanning without >{a.max_deletion}-bp total deletion "
          f"or reference skip: {clean}")
    print(f"Spanning MAPQ20+ and without large deletion/skip: {clean_high}")
    print("NOTE: CIGAR reference coverage is not the same as perfect "
          "read support; inspect per-base alignment and alternatives.")
    print("NOTE: Full-reference mapping reduces but does not eliminate "
          "reference preference or ambiguity from repeat families.")


if __name__ == "__main__":
    main()
