#!/usr/bin/env python3
"""Summarize read-level ONT evidence at NCPPB 2436 trial junctions.

Uses SAM SEQ and CIGAR, not only a generic reference-spanning count.
For the direct candidate, examine insertions around the adjacency
(after base 5228439). For the gap10 candidate, assess whether reads
match each of the ten proposed bases (positions 5228440..5228449).

Only primary, mapped, MAPQ>=20 alignments are considered. For an
individual read to be 'anchored', it must have at least 100 M/= /X
reference-aligned bases on each side of the complete candidate locus.
This is a *local sequence* diagnostic, not proof of global circularity.
"""
import argparse
import collections
import re
import subprocess

CIGAR_RE = re.compile(r"(\d+)([MIDNSHP=X])")
REF_OPS = set("MDN=X")
QUERY_OPS = set("MIS=X")
MATCH_OPS = set("M=X")


def events(fields, left, right):
    """Return matched read base per position and insertion events."""
    ref = int(fields[3]) - 1  # zero-based ref position
    query = 0
    seq = fields[9].upper()
    bases = {}
    ins = []
    cigar = fields[5]
    chunks = CIGAR_RE.findall(cigar)
    if "".join(n+op for n,op in chunks) != cigar:
        raise ValueError("Bad CIGAR for " + fields[0])
    for length, op in chunks:
        n = int(length)
        if op in MATCH_OPS:
            if ref < right and ref + n > left:
                start = max(left, ref)
                end = min(right, ref + n)
                for k in range(start, end):
                    bases[k] = seq[query + k - ref]
        if op == "I" and left - 20 <= ref <= right + 20:
            ins.append((ref, seq[query:query+n]))
        if op in REF_OPS:
            ref += n
        if op in QUERY_OPS:
            query += n
    return bases, ins


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", required=True)
    p.add_argument("--chrom", required=True)
    p.add_argument("--boundary", type=int, default=5228439,
                   help="1-based reference base immediately before candidate locus")
    p.add_argument("--inserted", default="",
                   help="Reference sequence at candidate locus, empty for direct")
    p.add_argument("--flank", type=int, default=100)
    a = p.parse_args()
    locus = a.inserted.upper()
    if any(x not in "ACGT" for x in locus):
        p.error("--inserted must contain only A/C/G/T")
    # Coordinate model: 0-based half-open span for reference insertion.
    # left edge is after 1-based base 'boundary', thus 0-based index boundary.
    start = a.boundary
    finish = start + len(locus)
    left = start - a.flank
    right = finish + a.flank
    region = f"{a.chrom}:{left+1}-{right}"
    output = subprocess.run(
        ["samtools", "view", "-F", "0x900", a.bam, region],
        check=True, capture_output=True, text=True
    ).stdout
    selected = {}
    insertion_counts = collections.Counter()
    ins_locations = collections.Counter()
    reference_strings = collections.Counter()
    coverage = collections.Counter()
    matching = collections.Counter()
    for line in output.splitlines():
        f = line.split("\t")
        if int(f[4]) < 20 or f[5] == "*" or f[9] == "*":
            continue
        b, insertions = events(f, left, right)
        left_n = sum(x in b for x in range(left, start))
        right_n = sum(x in b for x in range(finish, right))
        if left_n < a.flank or right_n < a.flank:
            continue
        name = f[0]
        if name in selected:
            continue
        selected[name] = True
        if locus:
            read_string = "".join(b.get(i, "-") for i in range(start, finish))
            reference_strings[read_string] += 1
            for i, ref_base in enumerate(locus):
                pos = start + i
                if pos in b:
                    coverage[i] += 1
                    if b[pos] == ref_base:
                        matching[i] += 1
        for pos, ins in insertions:
            if abs(pos - start) <= 15:
                insertion_counts[(pos - start, ins)] += 1
                ins_locations[pos - start] += 1
    print("Reference:", a.chrom)
    print("Candidate locus: after 1-based base", a.boundary)
    print("Candidate inserted sequence:", locus or "(none)")
    print("Anchored primary ONT molecules MAPQ>=20:", len(selected))
    if locus:
        print("Observed read strings across candidate bases:")
        for sequence, n in reference_strings.most_common(15):
            print(f"  {sequence}\t{n}")
        print("Per-base reference support (position, ref, matching, callable):")
        for i, base in enumerate(locus):
            print(f"  {a.boundary + 1 + i}\t{base}\t{matching[i]}\t{coverage[i]}")
    print("Insertion sequences within +/-15 bp of junction:")
    for (offset, ins), n in insertion_counts.most_common(25):
        print(f"  offset={offset:+d}\t{ins}\t{n}")
    if not selected:
        print("WARNING: no reads satisfy strict flank criteria.")
    print("Do not equate CIGAR-derived counts to independently validated structure.")


if __name__ == "__main__":
    main()
