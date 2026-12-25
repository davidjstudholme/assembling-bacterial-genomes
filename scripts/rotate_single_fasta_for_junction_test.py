#!/usr/bin/env python3
"""Rotate a single-contig FASTA without reverse-complementing or polishing.

The new FASTA starts at old 1-based base --start1.
Prints the exact new 1-based left coordinate of the OLD FASTA break:
new sequence base [old_length - (start1-1)] followed by old base 1.
This junction is a candidate structural adjacency and should be tested
with raw long reads. Rotation alone is not evidence for circularity.
"""
import argparse
from pathlib import Path
import textwrap


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--start1", type=int, default=2500001)
    ap.add_argument("--name", default="NCPPB_2436_gap10_rerotated_2500001")
    args = ap.parse_args()
    names = []
    seqparts = []
    with args.input.open() as fh:
        for line in fh:
            if line.startswith(">"):
                names.append(line[1:].strip().split()[0])
            elif line.strip():
                seqparts.append(line.strip().upper())
    if len(names) != 1:
        raise ValueError(f"Expected exactly one FASTA record, got {len(names)}")
    seq = "".join(seqparts)
    length = len(seq)
    if not (2 <= args.start1 <= length):
        ap.error("--start1 must be between 2 and the contig length")
    if any(ch not in "ACGTN" for ch in seq):
        raise ValueError("Unexpected FASTA alphabet")
    cut = args.start1 - 1
    rotated = seq[cut:] + seq[:cut]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.resolve() == args.input.resolve():
        raise ValueError("Output must not overwrite input")
    with args.output.open("w") as out:
        out.write(f">{args.name}\n")
        for part in textwrap.wrap(rotated, 80):
            out.write(part + "\n")
    print(f"Original contig: {names[0]}")
    print(f"Length: {length}")
    print(f"New first base was old 1-based position: {args.start1}")
    print(f"Original FASTA break in rotated reference lies BETWEEN "
          f"1-based bases {length-cut} and {length-cut+1}")
    print(f"Reference: {args.output}")


if __name__ == "__main__":
    main()
