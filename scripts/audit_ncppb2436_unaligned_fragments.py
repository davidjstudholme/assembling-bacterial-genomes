#!/usr/bin/env python3
"""Illumina exact 31-mer support for three unaligned NCPPB 2436 prefix fragments.

Compare canonical k-mers entirely inside original-prefix intervals to
the corrected chromosome, then count all of these k-mers directly in
paired FASTQ files. The fragments are (0-based half-open)
[0,56), [4522,4567), [5929,6016). Counts are exact observations, not
distinct fragments or independent events. Adjacent k-mers overlap.

This script does not show whether a read bridges the fragment to its
flanking sequence; interpret with the original 15,822bp-prefix-wide
31mer experiment and genome structural analyses.
"""
import argparse
from collections import Counter
import gzip
import statistics

RC = str.maketrans("ACGT", "TGCA")
FRAGMENTS = [("prefix_1_56", 0, 56),
             ("prefix_4523_4567", 4522, 4567),
             ("prefix_5930_6016", 5929, 6016)]


def canonical(seq):
    rc = seq.translate(RC)[::-1]
    return min(seq, rc)


def read_single_fasta(path):
    names = []
    parts = []
    with open(path) as file:
        for line in file:
            if line.startswith(">"):
                names.append(line)
            else:
                parts.append(line.strip().upper())
    if len(names) != 1:
        raise ValueError("Expected exactly one FASTA sequence: " + str(path))
    seq = "".join(parts)
    if set(seq) - set("ACGTN"):
        raise ValueError("Unexpected FASTA alphabet")
    return seq


def kmers(seq, k):
    for offset in range(len(seq) - k + 1):
        word = seq[offset:offset+k]
        if set(word) <= set("ACGT"):
            yield canonical(word)


def fastq_reads(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as f:
        while True:
            header = f.readline()
            if not header:
                return
            seq = f.readline().strip().upper()
            plus = f.readline()
            quality = f.readline().rstrip("\n")
            if not header.startswith("@") or not plus.startswith("+") or len(seq) != len(quality):
                raise ValueError("Bad FASTQ record in " + str(path))
            yield seq


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old", required=True, help="Original Medaka2 FASTA")
    p.add_argument("--candidate", required=True, help="Trial gap10 FASTA")
    p.add_argument("--r1", required=True)
    p.add_argument("--r2", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("-k", type=int, default=31)
    a = p.parse_args()
    if not (15 <= a.k <= 63):
        p.error("k must be 15 to 63")
    old = read_single_fasta(a.old)
    new = read_single_fasta(a.candidate)
    candidate_words = set(kmers(new, a.k))
    words_by_fragment = {}
    diagnostic = set()
    for name, start, end in FRAGMENTS:
        if end > len(old):
            raise ValueError(f"Original prefix too short for {name}")
        words = set(kmers(old[start:end], a.k))
        specific = words - candidate_words
        words_by_fragment[name] = (words, specific, end-start)
        diagnostic.update(specific)
    observations = Counter()
    for path in (a.r1, a.r2):
        n = 0
        for read in fastq_reads(path):
            n += 1
            for word in kmers(read, a.k):
                if word in diagnostic:
                    observations[word] += 1
        print(f"Scanned {n:,} reads: {path}", flush=True)
    header = ("fragment\tlength_bp\tall_distinct_canonical_kmers\t"
              "candidate_absent_kmers\tzero_support\tone_to_two\t"
              "three_to_nine\tat_least_ten\tmax_count\t"
              "median_count\ttotal_kmer_occurrences")
    lines = [header]
    for name, (words, specific, length) in words_by_fragment.items():
        values = [observations[word] for word in specific]
        line = "\t".join(map(str, (
            name, length, len(words), len(specific),
            sum(v == 0 for v in values),
            sum(1 <= v <= 2 for v in values),
            sum(3 <= v <= 9 for v in values),
            sum(v >= 10 for v in values),
            max(values, default=0),
            statistics.median(values) if values else "NA",
            sum(values),
        )))
        print(line, flush=True)
        lines.append(line)
    with open(a.out, "w") as dest:
        dest.write("\n".join(lines) + "\n")
    print(f"Wrote {a.out}")
    print("NOTE: exact k-mers only; a zero or low count does not alone prove"
          " a fragment biologically absent. K-mers overlap and are correlated.")


if __name__ == "__main__":
    main()
