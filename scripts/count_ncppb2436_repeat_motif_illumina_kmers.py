#!/usr/bin/env python3
"""Count exact 31-mer support for alternative NCPPB2436 TTGA motif haplotypes.

Search raw fastp Illumina FASTQ.gz pairs; bypass BWA MAPQ0 and soft/terminal
alignment artifacts. For each 4bp motif, the reference is TTGA; variable
middle two bases produce TG (reference), CG, CA or TA. Counts are per read
record containing the exact full-length 31mer or its reverse complement.
A read can be counted under multiple motifs/haplotypes if duplicated motifs
or variant strings overlap. This does not phase reads uniquely to a repeat
copy: sequence k-mer occurrence counts in the genome are reported, too.
No FASTQ/FASTA input is modified.
"""
import argparse
from collections import Counter
import gzip
import hashlib
from pathlib import Path

POSITIONS = (2729087, 2731816, 2732254)
VARIANTS = {"TG": ("T", "G"), "CG": ("C", "G"),
            "CA": ("C", "A"), "TA": ("T", "A")}
TRANSLATE = str.maketrans("ACGT", "TGCA")


def revcomp(seq):
    return seq.translate(TRANSLATE)[::-1]


def read_ref(path):
    header, pieces = [], []
    with open(path) as source:
        for line in source:
            if line.startswith(">"):
                header.append(line[1:].strip())
            elif line.strip():
                pieces.append(line.strip().upper())
    if len(header) != 1:
        raise ValueError("Expected a single chromosome FASTA")
    seq = "".join(pieces)
    if len(seq) != 5328449:
        raise ValueError("Unexpected reference length")
    return seq


def fastq_sequences(filename):
    with gzip.open(filename, "rt") as reads:
        while True:
            header = reads.readline()
            if not header:
                break
            seq = reads.readline().strip().upper()
            plus = reads.readline()
            quality = reads.readline()
            if not quality or not plus.startswith("+") or not header.startswith("@"):
                raise ValueError(f"Invalid FASTQ record in {filename}")
            if len(seq) != len(quality.strip()):
                raise ValueError(f"Sequence/quality lengths differ in {filename}")
            yield seq


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--fasta", type=Path, required=True)
    a.add_argument("--reads1", type=Path, required=True)
    a.add_argument("--reads2", type=Path, required=True)
    a.add_argument("--k", type=int, default=31)
    a.add_argument("--output", type=Path, required=True)
    args = a.parse_args()
    if args.k < 9 or args.k % 2 == 0:
        a.error("k must be an odd integer >=9")
    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite {args.output}")
    seq = read_ref(args.fasta)
    k = args.k
    # Reference motif starts at site-1 (the first T), 1-based.
    # For odd k, query positions site-1 .. site+2, with the second T
    # occupying the kmer's middle reference offset; compute bounds.
    patterns = {}
    for pos in POSITIONS:
        start = (pos - 1) - (k // 2) - 1  # 0-based start
        ref = seq[start:start + k]
        variable_offset = (pos - 1) - start
        if ref[variable_offset - 1:variable_offset + 2] != "TTG":
            raise ValueError(f"Unexpected reference motif at {pos}: {ref}")
        for name, (b1, b2) in VARIANTS.items():
            var = (ref[:variable_offset] + b1 + b2 +
                   ref[variable_offset + 2:])
            patterns[(pos, name)] = var
    # Collapse identical target sequence and its reverse complement.
    # Record how many exact locations each alternative has in this
    # same chromosome, including reverse-complement occurrences.
    rows = []
    queries = {}
    for (pos, allele), motif in patterns.items():
        canon = min(motif, revcomp(motif))
        queries.setdefault(canon, []).append((pos, allele))
        copies = seq.count(motif) + (0 if motif == revcomp(motif)
                                     else seq.count(revcomp(motif)))
        rows.append((pos, allele, motif, canon, copies))
    counts = Counter()
    totals = {}
    for label, fastq in (("R1", args.reads1), ("R2", args.reads2)):
        total = 0
        for read in fastq_sequences(fastq):
            total += 1
            for canon in queries:
                if canon in read or revcomp(canon) in read:
                    counts[(label, canon)] += 1
        totals[label] = total
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write("site\tvariable_pair\tkmer\tgenome_occurrences_both_strands\t"
                     "R1_read_records\tR2_read_records\ttotal_read_records\n")
        for pos, allele, motif, canon, copies in rows:
            v1 = counts[("R1", canon)]
            v2 = counts[("R2", canon)]
            stream.write(f"{pos}\t{allele}\t{motif}\t{copies}\t{v1}\t{v2}\t{v1+v2}\n")
    print("Read records:", totals)
    for pos, allele, motif, canon, copies in rows:
        total = counts[("R1", canon)] + counts[("R2", canon)]
        print(f"{pos}: {allele}: genome occurrences={copies}, "
              f"Illumina read records={total}")
    print(f"Result: {args.output}")
    print("Important: exact 31mer matching is insensitive to BWA MAPQ, "
          "but k-mers shared between repeat copies cannot assign the "
          "allele to an individual repeat. Counts are not independent "
          "molecules and should not be used as per-copy allele depths.")


if __name__ == "__main__":
    main()
