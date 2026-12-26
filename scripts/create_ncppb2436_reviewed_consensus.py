#!/usr/bin/env python3
"""Create a reviewed NCPPB 2436 consensus: retain 126 Pypolca SNPs, revert repeat C to G.

Input is Pypolca v0.3.1 careful run1 second-rotated corrected FASTA.
The sole reversal is 1-based position 2,734,038 C->G, based on 34
high-base-quality G calls from copy-flank-anchored ONT molecules (0 C).
Both reference and polished FASTAs remain untouched. Strict checks guard
against input confusion and unexpected sequence differences.

SHA256 values are computed on the uppercase concatenated sequence, not
on the FASTA file as a whole. No remapping or downstream QC is performed.
"""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

POSITION = 2734038
LENGTH = 5328449
OLD_SHA = "7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5"
POLISHED_SHA = "41038493cb47dd768cf03665740436dfe78f7ee4c07a48da07a2747257c696bc"


def read_single(path):
    headers, parts = [], []
    with open(path) as source:
        for line in source:
            if line.startswith(">"):
                headers.append(line[1:].strip())
            elif line.strip():
                parts.append(line.strip().upper())
    if len(headers) != 1:
        raise ValueError(f"{path}: expected 1 FASTA record, got {len(headers)}")
    seq = "".join(parts)
    if set(seq) - set("ACGT"):
        raise ValueError(f"{path}: FASTA contains unexpected or ambiguous bases")
    return headers[0], seq


def digest(seq):
    return hashlib.sha256(seq.encode("ascii")).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--before", type=Path, required=True,
                    help="Unpolished second-rotated gap10 reference FASTA")
    ap.add_argument("--polished", type=Path, required=True,
                    help="Original Pypolca careful run1 corrected FASTA")
    ap.add_argument("--output", type=Path, required=True,
                    help="New reviewed FASTA: must not exist")
    args = ap.parse_args()
    old_header, old = read_single(args.before)
    polished_header, polished = read_single(args.polished)
    if len(old) != LENGTH or digest(old) != OLD_SHA:
        raise SystemExit("FAIL: unexpected unpolished sequence or checksum")
    if len(polished) != LENGTH or digest(polished) != POLISHED_SHA:
        raise SystemExit("FAIL: unexpected Pypolca sequence or checksum")
    if old_header != polished_header:
        raise SystemExit("FAIL: input headers differ")
    offset = POSITION - 1
    if old[offset] != "G" or polished[offset] != "C":
        raise SystemExit("FAIL: disputed SNP not G>C at expected position")
    edits = [(i + 1, a, b) for i, (a, b) in
             enumerate(zip(old, polished)) if a != b]
    if len(edits) != 127 or any(len(a) != 1 or len(b) != 1 for _, a, b in edits):
        raise SystemExit(f"FAIL: expected 127 polishing substitutions; got {len(edits)}")
    reviewed = polished[:offset] + "G" + polished[offset + 1:]
    final_edits = [(i + 1, a, b) for i, (a, b) in
                   enumerate(zip(old, reviewed)) if a != b]
    classes = Counter((a, b) for _, a, b in final_edits)
    if (len(final_edits) != 126 or
        classes != Counter({("A", "G"): 82, ("T", "C"): 44})):
        raise SystemExit(f"FAIL: reviewed edit count/type unexpected: {classes}")
    # Require exact preservation of all positions other than the intended reversion.
    assert sum(a != b for a, b in zip(polished, reviewed)) == 1
    assert reviewed[offset] == old[offset] == "G"
    if args.output.exists():
        raise SystemExit(f"REFUSING TO OVERWRITE: {args.output}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation; no input files are modified.
    with args.output.open("x") as dest:
        dest.write(">" + old_header + "\n")
        for start in range(0, len(reviewed), 80):
            dest.write(reviewed[start:start + 80] + "\n")
    reread_header, reread_seq = read_single(args.output)
    if reread_seq != reviewed or reread_header != old_header:
        raise SystemExit("FAIL: output verification error")
    print(f"Reviewed FASTA: {args.output}")
    print(f"Contigs=1; length={len(reviewed)}; Ns=0")
    print(f"Restored repeat-copy position {POSITION}: C->G")
    print(f"Pypolca edits retained: {len(final_edits)} "
          f"(A>G={classes[('A','G')]}, T>C={classes[('T','C')]})")
    print(f"Original unpolished SHA256: {digest(old)}")
    print(f"Original Pypolca SHA256:   {digest(polished)}")
    print(f"Reviewed uppercase-sequence SHA256: {digest(reviewed)}")
    print("Next: remap/validate both circular joins, repeat copy and whole-genome QC "
          "before any NCBI assembly replacement.")


if __name__ == "__main__":
    main()
