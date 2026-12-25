#!/usr/bin/env python3
"""Summarize high-quality ONT pileup at an internal reference junction.

Uses samtools mpileup with mapping/base-quality filters. Counts reference
matches, explicit SNVs, deletions, and insertion/deletion-start events
from mpileup's read-bases grammar. The depth field is a separate samtools
measure and can include deletion/skipped placeholders. This is an
aggregate check, not an alternative-assembly or circularity proof.
"""
import argparse
import subprocess


def parse_bases(bases):
    i = ref = mismatch = deletion = skip = insertion_events = deletion_events = 0
    while i < len(bases):
        c = bases[i]
        if c == "^":
            i += 2  # alignment start followed by mapping-quality character
        elif c == "$":
            i += 1
        elif c in "+-":
            typ = c
            i += 1
            j = i
            while i < len(bases) and bases[i].isdigit():
                i += 1
            if j == i:
                raise ValueError("Malformed pileup indel length")
            length = int(bases[j:i])
            if i + length > len(bases):
                raise ValueError("Pileup indel sequence truncated")
            if typ == "+":
                insertion_events += 1
            else:
                deletion_events += 1
            i += length
        elif c in ".,":
            ref += 1
            i += 1
        elif c in "ACGTNacgtn":
            mismatch += 1
            i += 1
        elif c in "*#":
            deletion += 1
            i += 1
        elif c in "<>":
            skip += 1
            i += 1
        else:
            raise ValueError(f"Unknown pileup read-bases symbol {c!r}")
    return ref, mismatch, deletion, skip, insertion_events, deletion_events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", required=True)
    p.add_argument("--bam", required=True)
    p.add_argument("--contig", required=True)
    p.add_argument("--boundary", type=int, required=True,
                   help="1-based reference base immediately to left of junction")
    p.add_argument("--window", type=int, default=50,
                   help="Bases to examine on each side")
    p.add_argument("--min-mapq", type=int, default=20)
    p.add_argument("--min-baseq", type=int, default=10)
    a = p.parse_args()
    if a.window < 1 or a.boundary < a.window or a.min_baseq < 0:
        p.error("Invalid window, boundary or quality threshold")
    start = a.boundary - a.window + 1
    end = a.boundary + a.window
    cmd = ["samtools", "mpileup", "-aa", "-f", a.reference,
           "-q", str(a.min_mapq), "-Q", str(a.min_baseq),
           "-r", f"{a.contig}:{start}-{end}", a.bam]
    print("position\tref\tpileup_depth\tref_matches\tmismatches\t"
          "deletion_placeholders\tinsertion_starts\tdeletion_starts")
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as proc:
        lines = 0
        for line in proc.stdout:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 5:
                raise ValueError("Malformed pileup output")
            chrom, pos, refbase, depth, bases = fields[:5]
            if chrom != a.contig:
                raise ValueError("Unexpected pileup contig")
            r, m, d, skipped, ins, dels = parse_bases(bases)
            lines += 1
            print(f"{pos}\t{refbase}\t{depth}\t{r}\t{m}\t{d}\t{ins}\t{dels}")
        if proc.wait() != 0:
            raise RuntimeError("samtools mpileup failed")
    if lines != 2*a.window:
        raise RuntimeError(f"Expected {2*a.window} positions; got {lines}")
    print("NOTE: explicit mismatches include ambiguous N bases; "
          "insertion/deletion starts are events at the reference base. "
          "Pileup aggregate does not independently verify which read "
          "spans both flanks.")


if __name__ == "__main__":
    main()
