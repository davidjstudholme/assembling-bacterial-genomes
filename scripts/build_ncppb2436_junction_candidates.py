#!/usr/bin/env python3
"""Build two *experimental* NCPPB 2436 circular-sequence hypotheses.

From a single-contig Medaka2 chromosome, retain reference bases 15823..end.
Compare (A) direct end-to-15823 adjacency and (B) that adjacency with
GTGGCGCATA inserted between original end and retained start. Treat each
hypothesis as a circular molecule and rotate the exported linear reference
100,000 bp into the retained segment, so that the putative circular junction
is internal and can be tested by conventional ONT/Illumina mapping.

NO submitted or existing assembly is altered, and neither hypothesis
has been validated. Output files go only to the requested local folder.
"""
import argparse
import csv
from pathlib import Path


def read_single_fasta(path):
    title = None
    pieces = []
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if title is not None:
                    raise ValueError("Expected a single-contig FASTA")
                title = line[1:].strip()
            elif line.strip():
                if title is None:
                    raise ValueError("FASTA lacks initial header")
                pieces.append(line.strip().upper())
    seq = "".join(pieces)
    if not seq or any(base not in "ACGTN" for base in seq):
        raise ValueError("FASTA sequence empty or contains unexpected alphabet")
    return title, seq


def write_fasta(path, name, seq):
    with path.open("w") as handle:
        handle.write(f">{name}\n")
        for i in range(0, len(seq), 80):
            handle.write(seq[i:i + 80] + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="Local trial output directory")
    p.add_argument("--retain-from", type=int, default=15823,
                   help="Original chromosome 1-based first retained base")
    p.add_argument("--junction-sequence", default="GTGGCGCATA")
    p.add_argument("--rotate-by", type=int, default=100000,
                   help="Shift start forward in the retained reference sequence")
    a = p.parse_args()
    _, original = read_single_fasta(a.reference)
    if not (1 < a.retain_from < len(original)):
        p.error("retain-from must be within the original sequence")
    suffix = original[a.retain_from - 1:]
    gap = a.junction_sequence.upper()
    if not gap or any(x not in "ACGT" for x in gap):
        p.error("junction-sequence must be nonempty ACGT")
    if not (0 < a.rotate_by < len(suffix)):
        p.error("rotate-by must be strictly between 0 and retained length")

    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for tag, inserted in [("direct", ""), ("gap10", gap)]:
        # Circular order is retained suffix -> optional 10bp -> retained suffix.
        circular = suffix + inserted
        # An interior junction between chromosome's original end and
        # either the inserted bases or original position 15823.
        rotated = circular[a.rotate_by:] + circular[:a.rotate_by]
        junction_after_base1 = len(suffix) - a.rotate_by
        if not 0 < junction_after_base1 < len(rotated) - 1000:
            raise ValueError("Junction too close to rotated sequence end")
        name = f"NCPPB_2436_trial_{tag}_rotated"
        target = a.out / f"{name}.fasta"
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite existing trial: {target}")
        write_fasta(target, name, rotated)
        rows.append(dict(candidate=name, path=str(target),
                         original_length=len(original),
                         removed_original_prefix_bp=a.retain_from-1,
                         original_first_retained_base1=a.retain_from,
                         inserted_bases=inserted or "(none)",
                         candidate_length=len(rotated),
                         rotation_bp=a.rotate_by,
                         junction_after_rotated_base1=junction_after_base1))
    with (a.out / "candidate_manifest.tsv").open("w", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f'{r["candidate"]}: {r["candidate_length"]:,} bp; '
              f'candidate junction after rotated reference base '
              f'{r["junction_after_rotated_base1"]:,}; {r["path"]}')
    print("TRIAL ONLY: neither assembly is validated for deposition.")


if __name__ == "__main__":
    main()
