#!/usr/bin/env python3
"""Audit ONT split alignment geometry near NCPPB 2436 position 15823.

Reads SAM from the coordinate-sorted BAM, collecting candidate primary
alignments that BEGIN at the specified reference position, and every
supplementary alignment for exactly those read IDs. Computes 0-based
half-open query intervals on the ORIGINAL sequenced molecule (accounting
for reverse-strand and both soft/hard clipping). Reports the reference
interval of each alignment and the intervening query gap or overlap.
No claim of structural correctness is made from these alignments alone.

Run:
 python3 scripts/audit_ont_split_junction.py \
   --bam short-read-first/local-reports/NCPPB_2436/ont_vs_medaka2.bam \
   --out short-read-first/local-reports/NCPPB_2436/ont_15823_split_chains.tsv
"""
import argparse
import collections
import csv
import re
import subprocess
from pathlib import Path

CIGAR = re.compile(r"(\d+)([MIDNSHP=X])")
QUERY_ALIGNED = set("MI=X")
REFERENCE_ALIGNED = set("MDN=X")
QUERY_CONSUMING = set("MIS=X")


def segment(fields):
    flag = int(fields[1])
    cigar = fields[5]
    chunks = [(int(n), op) for n, op in CIGAR.findall(cigar)]
    if not chunks or "".join(f"{n}{op}" for n, op in chunks) != cigar:
        raise ValueError("Invalid CIGAR for " + fields[0])
    total_query = sum(n for n, op in chunks if op in QUERY_CONSUMING or op == "H")
    aligned_query = sum(n for n, op in chunks if op in QUERY_ALIGNED)
    front_clip = chunks[0][0] if chunks[0][1] in "SH" else 0
    # Some records include hard then soft clipping: use all leading clips.
    front_clip = 0
    for n, op in chunks:
        if op not in "SH":
            break
        front_clip += n
    if flag & 16:
        q0 = total_query - front_clip - aligned_query
    else:
        q0 = front_clip
    q1 = q0 + aligned_query
    if q0 < 0 or q1 > total_query:
        raise ValueError("Invalid query alignment interval for " + fields[0])
    r0 = int(fields[3]) - 1
    r1 = r0 + sum(n for n, op in chunks if op in REFERENCE_ALIGNED)
    return dict(name=fields[0], type="supplementary" if flag & 2048 else "primary",
                strand="-" if flag & 16 else "+", mapq=int(fields[4]),
                q0=q0, q1=q1, query_length=total_query,
                r0=r0, r1=r1, chrom=fields[2])


def sam_records(args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True
    ).stdout.splitlines()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", type=Path, required=True)
    p.add_argument("--chrom", default="contig_1")
    p.add_argument("--start", type=int, default=15823,
                   help="1-based alignment start for candidate primary reads")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    candidate = {}
    for line in sam_records(["samtools", "view", "-F", "0x900", str(a.bam),
                             f"{a.chrom}:{a.start}-{a.start+1}"]):
        f = line.split("\t")
        if f[2] == a.chrom and int(f[3]) == a.start:
            candidate[f[0]] = segment(f)
    if not candidate:
        raise ValueError("No primary read starts at specified position")
    supp = collections.defaultdict(list)
    for line in sam_records(["samtools", "view", "-f", "0x800",
                             "-F", "0x100", str(a.bam)]):
        f = line.split("\t")
        if f[0] in candidate:
            supp[f[0]].append(segment(f))
    rows = []
    for name, primary in sorted(candidate.items()):
        others = sorted(supp[name], key=lambda x:x["q0"])
        if not others:
            rows.append(dict(read=name, primary_mapq=primary["mapq"],
                             primary_strand=primary["strand"],
                             primary_ref_start1=primary["r0"]+1,
                             primary_ref_end1=primary["r1"],
                             primary_query_start0=primary["q0"],
                             primary_query_end0=primary["q1"],
                             supp_count=0, supp_strand="", supp_mapq="",
                             supp_ref_start1="", supp_ref_end1="",
                             supp_query_start0="", supp_query_end0="",
                             query_gap_bp="", query_overlap_bp="",
                             query_length=primary["query_length"]))
            continue
        for s in others:
            if s["query_length"] != primary["query_length"]:
                raise ValueError("Inconsistent reconstructed read lengths for " + name)
            gap = max(0, max(primary["q0"], s["q0"]) -
                      min(primary["q1"], s["q1"]))
            overlap = max(0, min(primary["q1"], s["q1"]) -
                          max(primary["q0"], s["q0"]))
            rows.append(dict(read=name, primary_mapq=primary["mapq"],
                             primary_strand=primary["strand"],
                             primary_ref_start1=primary["r0"]+1,
                             primary_ref_end1=primary["r1"],
                             primary_query_start0=primary["q0"],
                             primary_query_end0=primary["q1"],
                             supp_count=len(others), supp_strand=s["strand"],
                             supp_mapq=s["mapq"],
                             supp_ref_start1=s["r0"]+1,
                             supp_ref_end1=s["r1"],
                             supp_query_start0=s["q0"],
                             supp_query_end0=s["q1"],
                             query_gap_bp=gap, query_overlap_bp=overlap,
                             query_length=primary["query_length"]))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]),
                                delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Candidate primary ONT molecules: {len(candidate)}")
    print(f"With >=1 supplementary alignment: {sum(bool(supp[n]) for n in candidate)}")
    print("read_prefix\tprimary_strand\tprimary_ref_start-end\t"
          "supp_strand\t supp_ref_start-end\tquery_gap\tquery_overlap")
    for row in rows:
        print(f'{row["read"][:8]}\t{row["primary_strand"]}\t'
              f'{row["primary_ref_start1"]}-{row["primary_ref_end1"]}\t'
              f'{row["supp_strand"]}\t'
              f'{row["supp_ref_start1"]}-{row["supp_ref_end1"]}\t'
              f'{row["query_gap_bp"]}\t{row["query_overlap_bp"]}')
    print("Small query gaps/overlaps indicate an adjacent split on the read, "
          "not independently established chromosome structure.")
    print("TSV:", a.out)


if __name__ == "__main__":
    main()
