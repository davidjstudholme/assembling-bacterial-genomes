#!/usr/bin/env python3
"""Count independent ONT molecules spanning candidate inverted-copy boundaries.

A spanning alignment has at least --flank reference bases covered by
CIGAR M/= /X operations on BOTH sides of a candidate boundary. Deletions,
reference skips and soft clips do not count as aligned bases. Separate
primary (including any low-MAPQ) from primary MAPQ>=20 and supplementary
supports; deduplicate by molecule/read name. Secondary hits are excluded.
Coordinates provided to --boundary are 1-based BETWEEN-base coordinates:
e.g. --boundary 23942 tests alignment bridging bases 23942 and 23943.

This is only a junction-spanning screen. Mapping to a reference containing
nearly identical inverted copies does not independently verify placement;
inspect the individual reads, CIGARs, supplementary chains, and unique
flanking sequence before accepting a junction as structurally validated.

Run:
 python3 scripts/count_ont_junction_spanners.py \
   --bam short-read-first/local-reports/NCPPB_2436/ont_vs_medaka2.bam \
   --chrom contig_1 --flank 300 \
   --boundary 37 --boundary 5929 --boundary 6016 --boundary 23942 \
   --boundary 5314262 --boundary 5332199 --boundary 5332285 --boundary 5338187 \
   --out short-read-first/local-reports/NCPPB_2436/ont_junction_spanners.tsv
"""
import argparse
import collections
import csv
import re
import subprocess
from pathlib import Path

CIGAR = re.compile(r"(\d+)([MIDNSHP=X])")
ALIGNED = {"M", "=", "X"}
REF_CONSUMING = {"M", "D", "N", "=", "X"}


def aligned_flanks(pos0, cigar, boundary0):
    """Aligned query-reference bases on either side of 0-based breakpoint."""
    ref = pos0
    left = right = 0
    operations = CIGAR.findall(cigar)
    if "".join(n + op for n, op in operations) != cigar:
        raise ValueError("Unrecognised CIGAR: " + cigar)
    for n, op in operations:
        length = int(n)
        if op in ALIGNED:
            left += max(0, min(ref + length, boundary0) - ref)
            right += max(0, ref + length - max(ref, boundary0))
        if op in REF_CONSUMING:
            ref += length
    return left, right


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", type=Path, required=True)
    p.add_argument("--chrom", default="contig_1")
    p.add_argument("--boundary", type=int, action="append", required=True)
    p.add_argument("--flank", type=int, default=300)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.flank < 1 or any(b < a.flank for b in a.boundary):
        p.error("Boundaries must leave room for left and right aligned flanks")
    result = []
    for boundary in sorted(set(a.boundary)):
        # BED/SAM coordinate: boundary after 1-based base N is 0-based N.
        # Fetch a generous local region, then independently test aligned flanks.
        region = f"{a.chrom}:{boundary-a.flank+1}-{boundary+a.flank}"
        data = subprocess.run(["samtools", "view", str(a.bam), region],
                              check=True, capture_output=True, text=True).stdout
        supports = collections.defaultdict(set)
        primary_mapqs = {}
        n_align = 0
        for line in data.splitlines():
            fields = line.split("\t")
            name, flag, chrom, pos, mapq, cigar = (fields[0], int(fields[1]),
                fields[2], int(fields[3]), int(fields[4]), fields[5])
            if flag & 0x4 or flag & 0x100 or cigar == "*":
                continue
            left, right = aligned_flanks(pos - 1, cigar, boundary)
            if left < a.flank or right < a.flank:
                continue
            n_align += 1
            if flag & 0x800:
                supports["supplementary"].add(name)
            else:
                supports["primary_any_mapq"].add(name)
                primary_mapqs[name] = max(primary_mapqs.get(name, -1), mapq)
                if mapq >= 20:
                    supports["primary_mapq20"].add(name)
        result.append({
            "boundary_after_base1": boundary,
            "chrom": a.chrom,
            "minimum_aligned_flank_bp": a.flank,
            "primary_molecules_all_mapq": len(supports["primary_any_mapq"]),
            "primary_molecules_mapq20": len(supports["primary_mapq20"]),
            "supplementary_molecules": len(supports["supplementary"]),
            "unique_molecules_any_alignment": len(
                supports["primary_any_mapq"] | supports["supplementary"]),
            "qualifying_alignments": n_align,
        })
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result[0]),
                                delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    for r in result:
        print(f'{r["boundary_after_base1"]}\t'
              f'{r["primary_molecules_all_mapq"]}\t'
              f'{r["primary_molecules_mapq20"]}\t'
              f'{r["supplementary_molecules"]}')
    print("Columns: boundary_after_base1, primary_any_MAPQ, primary_MAPQ>=20, supplementary")
    print("Counts measure reference-spanning alignments, NOT validated junction structures.")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
