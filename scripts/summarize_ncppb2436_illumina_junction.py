#!/usr/bin/env python3
"""Summarize high-quality Illumina bases/insertions at a trial junction.

Uses samtools mpileup with minimum mapping/base quality and an indexed
reference. Count reference-matching bases, mismatches, indels, and the
specific 10-bp insertion at the direct-join boundary. This is a *local*
alignment audit, not global evidence that the omitted prefix is absent.

Examples:
 python3 scripts/summarize_ncppb2436_illumina_junction.py \
   --bam trial/illumina_trial_gap10.bam \
   --reference trial/NCPPB_2436_trial_gap10_rotated.fasta \
   --chrom NCPPB_2436_trial_gap10_rotated \
   --boundary 5228439 --inserted GTGGCGCATA
"""
import argparse
import collections
import re
import subprocess

BASES = set("ACGTNacgtn")
INDEL = re.compile(r"(\d+)")


def parse_bases(raw):
    """Return (ref_matches, mismatches, insertions, deletions, other)."""
    match = 0
    mismatches = collections.Counter()
    insertions = collections.Counter()
    deletions = collections.Counter()
    other = collections.Counter()
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == "^":  # Start-of-read marker, followed by MAPQ character
            i += 2
            continue
        if ch == "$":
            i += 1
            continue
        if ch in "+-":
            m = INDEL.match(raw, i + 1)
            if m is None:
                raise ValueError("Malformed pileup indel: " + raw)
            n = int(m.group(1))
            sequence = raw[m.end():m.end() + n].upper()
            if len(sequence) != n:
                raise ValueError("Truncated pileup indel")
            if ch == "+":
                insertions[sequence] += 1
            else:
                deletions[sequence] += 1
            i = m.end() + n
            continue
        if ch in ".,":
            match += 1
        elif ch in BASES:
            mismatches[ch.upper()] += 1
        else:
            other[ch] += 1  # '*', '#', '>', '<' etc.
        i += 1
    return match, mismatches, insertions, deletions, other


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bam", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--chrom", required=True)
    ap.add_argument("--boundary", type=int, default=5228439)
    ap.add_argument("--inserted", default="", help="Reference inserted bases, if any")
    ap.add_argument("--mapq", type=int, default=30)
    ap.add_argument("--baseq", type=int, default=30)
    a = ap.parse_args()
    target = a.inserted.upper()
    if any(x not in "ACGT" for x in target):
        ap.error("--inserted must consist of A,C,G,T only")
    # Query immediate boundary +/- 2 plus the full proposed insertion.
    start = a.boundary - 2
    end = a.boundary + max(3, len(target) + 2)
    region = f"{a.chrom}:{start}-{end}"
    cmd = ["samtools", "mpileup", "-f", a.reference, "-q", str(a.mapq),
           "-Q", str(a.baseq), "-d", "100000",
           "-r", region, a.bam]
    completed = subprocess.run(cmd, check=True, text=True,
                               capture_output=True)
    print("Region:", region, "MAPQ >=", a.mapq, "baseQ >=", a.baseq)
    print("Position\tRef\tPileupDepth\tMatching\tMismatches\tInsertions\tDeletions\tOther")
    seen = set()
    for line in completed.stdout.splitlines():
        fields = line.split("\t")
        chrom, pos, ref, depth, bases = fields[:5]
        pos = int(pos)
        matching, mism, ins, dels, other = parse_bases(bases)
        seen.add(pos)
        def fmt(counter):
            return ",".join(f"{k}:{v}" for k,v in counter.most_common()) or "-"
        print(f"{pos}\t{ref}\t{depth}\t{matching}\t{fmt(mism)}\t"
              f"{fmt(ins)}\t{fmt(dels)}\t{fmt(other)}")
    for pos in range(start, end + 1):
        if pos not in seen:
            print(f"{pos}\t(no emitted pileup entry)")
    if target:
        print(f"Expected junction reference sequence: {target}")
        print(f"Expected positions: {a.boundary+1}..{a.boundary+len(target)}")
    else:
        print(f"Check insertion occurrences anchored after base {a.boundary}.")
    print("Pileup may mask overlapping mates and alignment effects; "
          "pair-level and structural validation remain necessary.")


if __name__ == "__main__":
    main()
