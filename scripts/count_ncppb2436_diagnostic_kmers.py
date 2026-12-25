#!/usr/bin/env python3
"""Targeted no-dependency 31-mer comparison of NCPPB 2436 terminal alternatives.

Counts exact strand-invariant (canonical) k-mers in paired Illumina FASTQs.
"prefix-only" k-mers occur in the 15,822-bp omitted prefix and nowhere
in the gap10 candidate. "retained-only" k-mers occur exactly once in
the full candidate, within its inverted-homolog alignment intervals,
and nowhere in the omitted prefix. These are *candidate-specific
sequence markers*, not a one-to-one SNP comparison or copy-number
estimate. Low-complexity and sequencing-error k-mers need scrutiny.

No extra installation. Streams compressed FASTQs one read at a time.
Writes only summary TSVs, never read sequences or large k-mer inventories.
"""
import argparse
from collections import Counter
import gzip
from pathlib import Path
import statistics


RC = str.maketrans("ACGT", "TGCA")


def canonical(s):
    rev = s.translate(RC)[::-1]
    return s if s <= rev else rev


def fasta(path):
    parts, n = [], 0
    with open(path) as h:
        for line in h:
            if line.startswith(">"):
                n += 1
            elif line.strip():
                parts.append(line.strip().upper())
    if n != 1:
        raise ValueError(f"Expected one sequence in {path}, got {n}")
    seq = "".join(parts)
    if any(c not in "ACGTN" for c in seq):
        raise ValueError(f"Unexpected sequence alphabet in {path}")
    return seq


def windows(seq, k, start=0, end=None):
    if end is None:
        end = len(seq)
    for i in range(start, end - k + 1):
        word = seq[i:i+k]
        if "N" not in word:
            yield canonical(word)


def paf_intervals(path):
    target_intervals = []
    with open(path) as h:
        for line in h:
            if not line.strip():
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 12:
                raise ValueError("Malformed PAF record")
            target_intervals.append((int(f[7]), int(f[8])))
    if not target_intervals:
        raise ValueError("No PAF alignments")
    return target_intervals


def fastq_sequences(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as f:
        while True:
            header = f.readline()
            if not header:
                break
            seq = f.readline().strip().upper()
            plus = f.readline()
            qual = f.readline()
            if not plus or not qual or not header.startswith("@") or not plus.startswith("+"):
                raise ValueError(f"Bad or truncated FASTQ: {path}")
            if len(seq) != len(qual.strip()):
                raise ValueError(f"FASTQ sequence/quality length mismatch: {path}")
            yield seq


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prefix", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--paf", type=Path, required=True)
    p.add_argument("--r1", type=Path, required=True)
    p.add_argument("--r2", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("-k", type=int, default=31)
    args = p.parse_args()
    k = args.k
    if not (15 <= k <= 63) or k % 2 != 1:
        p.error("Choose an odd k between 15 and 63")
    prefix = fasta(args.prefix)
    candidate = fasta(args.candidate)
    intervals = paf_intervals(args.paf)
    candidate_kmers = Counter(windows(candidate, k))
    prefix_kmers = Counter(windows(prefix, k))
    query_only = {
        s for s in prefix_kmers
        if s not in candidate_kmers and prefix_kmers[s] == 1
    }
    # Target positions from PAF are 0-based half-open. Restrict windows
    # to within individual alignment intervals, no window crossing breaks.
    retained = set()
    for start, end in intervals:
        if start < 0 or end > len(candidate) or start >= end:
            raise ValueError("PAF target coordinates invalid")
        for word in windows(candidate, k, start, end):
            if candidate_kmers[word] == 1 and word not in prefix_kmers:
                retained.add(word)
    if not query_only or not retained:
        raise ValueError(
            f"Too few diagnostic k-mers: prefix_only={len(query_only)}, "
            f"retained_only={len(retained)}; inspect PAF and FASTAs"
        )
    markers = query_only | retained
    observed = Counter()
    seqcounts = {}
    for label, file in (("R1", args.r1), ("R2", args.r2)):
        n = 0
        for seq in fastq_sequences(file):
            n += 1
            for word in windows(seq, k):
                if word in markers:
                    observed[word] += 1
        seqcounts[label] = n
        print(f"{label}: scanned {n:,} reads", flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w") as handle:
        handle.write("class\tmarker_count\tzero_support\tone_to_two\t"
                     "three_to_nine\tat_least_ten\tmedian_count\tmean_count\t"
                     "total_occurrences\n")
        for label, words in (("omitted_prefix_only", query_only),
                             ("retained_homolog_only", retained)):
            values = [observed[w] for w in words]
            n = len(values)
            row = [
                label, n, sum(v == 0 for v in values),
                sum(1 <= v <= 2 for v in values),
                sum(3 <= v <= 9 for v in values),
                sum(v >= 10 for v in values),
                f"{statistics.median(values):.2f}",
                f"{statistics.mean(values):.2f}",
                sum(values)
            ]
            handle.write("\t".join(map(str, row)) + "\n")
            print(f"{label}: markers={n:,}, zero={row[2]:,}, "
                  f">=10={row[5]:,}, median={row[6]}, "
                  f"mean={row[7]}", flush=True)
    print(f"Summary: {args.out}")
    print("NOTE: adjacent k-mers from one variant are correlated; "
          "counts are not independent allele observations.")
    print("NOTE: retained k-mers are tested within PAF blocks, "
          "not necessarily orthologous one-for-one against query k-mers.")


if __name__ == "__main__":
    main()
