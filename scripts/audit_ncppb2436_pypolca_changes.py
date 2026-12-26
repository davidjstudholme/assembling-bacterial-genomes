#!/usr/bin/env python3
"""Audit Pypolca consensus edits on the second-rotated NCPPB 2436 chromosome.

The input/output FASTAs must each contain one ACGTN sequence; the output is
never modified. Coordinates are 1-based on the second-rotated 5,328,449-bp
reference (start1=2,500,001 on the earlier gap10-rotated FASTA). This is
a direct positional comparison, valid only when lengths are unchanged.
"""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

CUT = 2500000
REGIONS = [
    ("left_inverted_arm", 5192822, 5206558),
    ("intervening_edge_3", 5206559, 5228439),
    ("repaired_10bp", 5228440, 5228449),
    ("right_inverted_arm", 5228450, 5242187),
]


def read_fasta(path):
    heads, chunks = [], []
    with open(path) as inp:
        for line in inp:
            if line.startswith(">"):
                heads.append(line[1:].strip())
            elif line.strip():
                chunks.append(line.strip().upper())
    if len(heads) != 1:
        raise ValueError(f"Expected one sequence in {path}: found {len(heads)}")
    seq = "".join(chunks)
    if set(seq) - set("ACGTN"):
        raise ValueError(f"Unexpected sequence alphabet in {path}")
    return heads[0], seq


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--before", type=Path, required=True)
    p.add_argument("--after", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--flank", type=int, default=2000)
    a = p.parse_args()
    old_head, old = read_fasta(a.before)
    new_head, new = read_fasta(a.after)
    print(f"Before header: {old_head}\nAfter header: {new_head}")
    for label, sequence in (("Before", old), ("After", new)):
        print(f"{label}: length={len(sequence):,}, Ns={sequence.count('N')}, "
              f"sha256={hashlib.sha256(sequence.encode()).hexdigest()}")
    if len(old) != len(new):
        raise SystemExit("ERROR: sequences differ in length; cannot perform a "
                         "position-by-position SNP audit; perform a full alignment.")
    n = len(old)
    if n != 5328449:
        raise SystemExit(f"ERROR: unexpected sequence length {n}")
    cut_boundary = n - CUT  # new positions cut_boundary and cut_boundary + 1
    changes, classes, bases = [], Counter(), Counter()
    for index, (ref, alt) in enumerate(zip(old, new)):
        if ref == alt:
            continue
        pos = index + 1
        orig_pos = ((pos + CUT - 1) % n) + 1
        labels = [label for label, start, end in REGIONS
                  if start <= orig_pos <= end]
        if abs(orig_pos - 5228444.5) <= a.flank:
            labels.append("repaired_junction_flank")
        if abs(pos - (cut_boundary + 0.5)) <= a.flank:
            labels.append("old_fasta_join_flank")
        if not labels:
            labels = ["elsewhere"]
        changes.append((pos, orig_pos, ref, alt, ",".join(labels)))
        for label in labels:
            classes[label] += 1
        bases[(ref, alt)] += 1
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w") as h:
        h.write("pos_rerotated_1based\tpos_gap10_1based\tbefore\t"
                "after\tregion\n")
        for row in changes:
            h.write("\t".join(map(str, row)) + "\n")
    print(f"Changed positions: {len(changes)}")
    for label, count in sorted(classes.items()):
        print(f"  region {label}: {count}")
    for (ref, alt), count in sorted(bases.items()):
        print(f"  {ref}>{alt}: {count}")
    print(f"Full per-base audit: {a.out}")
    if len(changes) != 127:
        print("WARNING: observed edit count differs from reported 127 substitutions.")
    if any("repaired_10bp" in record[-1] or
           "repaired_junction_flank" in record[-1] or
           "old_fasta_join_flank" in record[-1] for record in changes):
        print("REVIEW REQUIRED: edits fall within a validated junction window.")
    print("NOTE: sequence-level validation does not establish which allele is"
          " correct in multi-mapping inverted repeats.")


if __name__ == "__main__":
    main()
