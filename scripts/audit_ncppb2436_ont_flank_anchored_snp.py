#!/usr/bin/env python3
"""Audit copy-anchored ONT bases at NCPPB 2436 right inverted-repeat SNP.

Streams a single-site samtools view query (requires samtools on PATH); counts
primary MAPQ-filtered alignments with at least --flank bp beyond either repeat
boundary. Reads are explicitly traced through their CIGAR to find the base
aligned at --pos. No remapping; no edits to any FASTA/BAM.
SAM SEQ is oriented to the reference, including reverse-strand alignments.

Default coordinates are 1-based on the second-rotated gap10 reference.
"""
import argparse
from collections import Counter
import re
import subprocess

CIGAR = re.compile(r"(\d+)([MIDNSHP=X])")
REF_CONSUMING = set("MDN=X")
QUERY_CONSUMING = set("MIS=X")


def read_site_from_cigar(start, cigar, sequence, qualities, pos):
    ref_pos = start
    query_pos = 0
    consumed = 0
    for match in CIGAR.finditer(cigar):
        if match.start() != consumed:
            raise ValueError(f"Invalid CIGAR {cigar}")
        consumed = match.end()
        length, op = int(match.group(1)), match.group(2)
        if op in "M=X" and ref_pos <= pos < ref_pos + length:
            offset = query_pos + pos - ref_pos
            base = sequence[offset].upper()
            baseq = ord(qualities[offset]) - 33 if qualities != "*" else -1
            return base, baseq
        if op in "DN" and ref_pos <= pos < ref_pos + length:
            return "DEL" if op == "D" else "SKIP", -1
        if op in REF_CONSUMING:
            ref_pos += length
        if op in QUERY_CONSUMING:
            query_pos += length
    if consumed != len(cigar):
        raise ValueError(f"Invalid trailing CIGAR {cigar}")
    return "NO_BASE", -1


def ref_end(start, cigar):
    return start + sum(int(m.group(1)) for m in CIGAR.finditer(cigar)
                       if m.group(2) in REF_CONSUMING) - 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", required=True)
    p.add_argument("--ref-name", default="NCPPB_2436_gap10_rerotated_2500001")
    p.add_argument("--pos", type=int, default=2734038)
    p.add_argument("--arm-start", type=int, default=2728450)
    p.add_argument("--arm-end", type=int, default=2742187)
    p.add_argument("--flank", type=int, default=1000)
    p.add_argument("--mapq", type=int, default=20)
    p.add_argument("--baseq", type=int, default=10)
    args = p.parse_args()
    if not args.arm_start <= args.pos <= args.arm_end:
        p.error("Disputed position must fall inside the repeat arm")
    region = f"{args.ref_name}:{args.pos}-{args.pos}"
    cmd = ["samtools", "view", "-F", "0x900", "-q", str(args.mapq),
           args.bam, region]
    print(f"Site: {region}")
    print(f"Unique flanks: reference <= {args.arm_start - args.flank}; "
          f"reference >= {args.arm_end + args.flank}")
    counts = Counter()
    names = set()
    rows = []
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    for line in proc.stdout:
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 11:
            raise ValueError("Truncated SAM alignment")
        name = fields[0]
        flag, left, mapq = int(fields[1]), int(fields[3]), int(fields[4])
        cigar, seq, quals = fields[5], fields[9], fields[10]
        right = ref_end(left, cigar)
        anchors = []
        if left <= args.arm_start - args.flank:
            anchors.append("left")
        if right >= args.arm_end + args.flank:
            anchors.append("right")
        if not anchors:
            counts["not_anchored"] += 1
            continue
        base, bq = read_site_from_cigar(left, cigar, seq, quals, args.pos)
        if name in names:
            counts["duplicate_id"] += 1
            continue
        names.add(name)
        label = "/".join(anchors)
        counts["anchored_reads"] += 1
        counts[f"anchor_{label}"] += 1
        counts[f"base_{base}"] += 1
        if bq >= args.baseq and base in "ACGT":
            counts[f"pass_{base}"] += 1
        else:
            counts["low_bq_or_no_base"] += 1
        rows.append((name, label, left, right, mapq, bq, base,
                     "reverse" if flag & 16 else "forward"))
    stderr = proc.stderr.read()
    ret = proc.wait()
    if ret != 0:
        raise SystemExit(f"samtools failed ({ret}): {stderr}")
    print("read_name\tanchor\talignment_left\talignment_right\tMAPQ\tbaseQ\tbase\tstrand")
    for row in rows:
        print("\t".join(map(str, row)))
    print("=== Summary ===")
    for name in sorted(counts):
        print(f"{name}: {counts[name]}")
    print("Caution: aligned-coordinate flank extension plus MAPQ supports "
          "copy assignment, but does not prove that every flanking base "
          "aligns uniquely. Inspect any conflicting reads directly.")
if __name__ == "__main__":
    main()
