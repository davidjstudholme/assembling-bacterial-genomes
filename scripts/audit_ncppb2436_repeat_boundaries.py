#!/usr/bin/env python3
"""Count primary ONT alignments across four putative inverted-arm boundaries.

Checks CIGAR reference spans extending at least --flank bp on both
sides of each adjacency in the rotated gap10 reference. Excludes
unmapped, supplementary, and secondary alignments. Counts of
alignment spans do NOT alone establish copy number or exclude
alternatives. Report metrics for structural triage.
"""
import argparse
import re
import subprocess

# Boundary b is between reference bases b and b+1 (1-based).
BOUNDARIES = [
    ("left_outer", 5192821),
    ("left_inner", 5206558),
    ("right_inner_after_gap10", 5228449),
    ("right_outer", 5242187),
]
CIGAR = re.compile(r"(\d+)([MIDNSHP=X])")


def cigar_ref_stats(value):
    pos = bases = deletions = skips = 0
    for match in CIGAR.finditer(value):
        if match.start() != pos:
            raise ValueError(f"Unexpected CIGAR: {value}")
        n = int(match.group(1))
        operation = match.group(2)
        if operation in "MDN=X":
            bases += n
        if operation == "D":
            deletions += n
        if operation == "N":
            skips += n
        pos = match.end()
    if pos != len(value):
        raise ValueError(f"Unexpected CIGAR: {value}")
    return bases, deletions, skips


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", required=True)
    p.add_argument("--contig", default="NCPPB_2436_trial_gap10_rotated")
    p.add_argument("--flank", type=int, default=2000)
    p.add_argument("--max-deletion", type=int, default=100)
    a = p.parse_args()
    if a.flank < 1 or a.max_deletion < 0:
        p.error("--flank must be positive and --max-deletion nonnegative")
    print("boundary\tleft_base\tflank\tprimary_overlapping\t"
          "primary_spanning\tspanning_mapq0\tspanning_mapq1_19\t"
          "spanning_mapq20plus\tspanning_no_large_deletion_or_skip")
    for label, left_base in BOUNDARIES:
        span_start = left_base - a.flank + 1
        span_end = left_base + a.flank
        if span_start < 1:
            raise ValueError("Flank extends before reference start")
        cmd = [
            "samtools", "view", "-F", "0x904", a.bam,
            f"{a.contig}:{span_start}-{span_end}",
        ]
        overlap = span = mapq0 = mapq1_19 = mapq20 = clean = 0
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as proc:
            for line in proc.stdout:
                columns = line.rstrip("\n").split("\t")
                if len(columns) < 6:
                    raise ValueError("Malformed SAM line")
                start = int(columns[3])
                mq = int(columns[4])
                aligned, deletions, skips = cigar_ref_stats(columns[5])
                if not aligned:
                    continue
                overlap += 1
                end = start + aligned - 1
                if start > span_start or end < span_end:
                    continue
                span += 1
                if mq == 0:
                    mapq0 += 1
                elif mq < 20:
                    mapq1_19 += 1
                else:
                    mapq20 += 1
                if deletions <= a.max_deletion and skips == 0:
                    clean += 1
            if proc.wait() != 0:
                raise RuntimeError(f"samtools view failed at {label}")
        print(f"{label}\t{left_base}\t{a.flank}\t{overlap}\t"
              f"{span}\t{mapq0}\t{mapq1_19}\t{mapq20}\t{clean}")
    print("Interpretation: a primary alignment spans each boundary with "
          "the requested reference length on each side.")
    print("WARNING: reference spans can include local small indels; "
          "these counts do not compare alternative junctions "
          "or prove unique anchor placement.")


if __name__ == "__main__":
    main()
