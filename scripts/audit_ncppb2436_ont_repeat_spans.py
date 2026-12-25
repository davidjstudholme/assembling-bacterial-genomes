#!/usr/bin/env python3
"""Report primary ONT alignment spans over predefined repeat loci.

A spanning alignment covers [repeat_start - flank, repeat_end + flank]
with its ONE primary alignment; this is a preliminary structural
consistency test, not a proof of unique repeat placement. Reports
MAPQ distribution and excessive CIGAR deletion/skips separately.
Only reads with fully spanning CIGAR reference intervals count.
Avoids storing/read names or large alignments. Uses samtools on indexed BAM.
"""
import argparse
import re
import subprocess

REGIONS = [
    ("terminal_junction_flank", 5228922, 5233415),
    ("terminal_other_flank", 5202219, 5206002),
    ("internal_1213k", 1212888, 1214338),
    ("internal_1730k", 1728983, 1731721),
    ("internal_2785k", 2783786, 2786607),
    ("internal_4033k", 4032813, 4034514),
    ("unique_core", 1000000, 1004999),
]
PAT = re.compile(r"(\d+)([MIDNSHP=X])")


def ref_span(cigar):
    if cigar == "*":
        return 0, 0, 0
    offset = 0
    ref = 0
    del_bp = 0
    skip_bp = 0
    for match in PAT.finditer(cigar):
        if match.start() != offset:
            raise ValueError(f"Invalid CIGAR: {cigar}")
        number = int(match[1])
        op = match[2]
        if op in "MDN=X":
            ref += number
        if op == "D":
            del_bp += number
        if op == "N":
            skip_bp += number
        offset = match.end()
    if offset != len(cigar):
        raise ValueError(f"Invalid CIGAR: {cigar}")
    return ref, del_bp, skip_bp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bam", required=True)
    parser.add_argument("--contig", default="NCPPB_2436_trial_gap10_rotated")
    parser.add_argument("--flank", type=int, default=2000)
    parser.add_argument("--max-deletion", type=int, default=100)
    args = parser.parse_args()
    if args.flank < 0 or args.max_deletion < 0:
        parser.error("--flank and --max-deletion must not be negative")

    print("region\trepeat_start\tend\tflank_bp\t"
          "overlapping_primary\tspanning_primary\t"
          "spanning_MAPQ0\tspanning_MAPQ1_9\t"
          "spanning_MAPQ10_19\tspanning_MAPQ20plus\t"
          "spanning_no_large_del_or_skip")
    for label, start, end in REGIONS:
        left = max(1, start - args.flank)
        right = end + args.flank
        cmd = [
            "samtools", "view", "-F", "0x904",
            args.bam, f"{args.contig}:{left}-{right}"
        ]
        n = span = zero = low = med = high = clean = 0
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True)
        assert proc.stdout is not None
        for line in proc.stdout:
            parts = line.split("\t", 6)
            if len(parts) < 6:
                raise ValueError("Malformed SAM row")
            position = int(parts[3])
            mq = int(parts[4])
            span_bp, del_bp, skip_bp = ref_span(parts[5])
            if span_bp == 0:
                continue
            n += 1
            alignment_end = position + span_bp - 1
            if position > left or alignment_end < right:
                continue
            span += 1
            if mq == 0:
                zero += 1
            elif mq < 10:
                low += 1
            elif mq < 20:
                med += 1
            else:
                high += 1
            if del_bp <= args.max_deletion and skip_bp == 0:
                clean += 1
        if proc.wait() != 0:
            raise RuntimeError(f"samtools view failed for {label}")
        print(f"{label}\t{start}\t{end}\t{args.flank}\t{n}\t{span}\t"
              f"{zero}\t{low}\t{med}\t{high}\t{clean}")
    print("NOTE: spans are based on single primary alignment CIGAR "
          "coordinates and do not independently establish repeat copy number.")
    print("NOTE: flank sequence uniqueness must be verified before "
          "treating any span as unique structural evidence.")


if __name__ == "__main__":
    main()
