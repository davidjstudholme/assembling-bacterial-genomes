#!/usr/bin/env python3
"""Summarise Pypolca/FreeBayes VCF candidate calls for NCPPB 2436.

No library dependencies; does not apply any changes.
Important: VCF GT=1 is NOT equivalent to a Pypolca-accepted correction.
Report allele depth/ration, mapping quality, and interval annotations
for the second-rotated 5,328,449-bp gap10 candidate.
"""
import argparse
from collections import Counter
from pathlib import Path

# Rerotated reference old position 2,500,001 -> new 1.
OLD_LENGTH = 5328449
CUT = 2500000
# Previous gap10 rotated reference coordinate intervals, 1-based inclusive.
OLD_REGIONS = [
    ("left_repeat_arm", 5192822, 5206558),
    ("intervening_edge_3", 5206559, 5228439),
    ("repaired_10bp_junction", 5228440, 5228449),
    ("right_repeat_arm", 5228450, 5242187),
]
# Original old FASTA end/start is new 2,828,449 / 2,828,450.
OLD_BREAK = OLD_LENGTH - CUT


def info_map(s):
    output = {}
    for field in s.split(";"):
        if "=" in field:
            k, v = field.split("=", 1)
            output[k] = v
        elif field:
            output[field] = True
    return output


def number(obj, key):
    try:
        return float(obj[key])
    except (KeyError, TypeError, ValueError):
        return None


def old_pos(new):
    return ((new + CUT - 1) % OLD_LENGTH) + 1


def region_for(new):
    previous = old_pos(new)
    labels = [label for label, a, b in OLD_REGIONS if a <= previous <= b]
    if abs(new - OLD_BREAK) <= 2000:
        labels.append("original_fasta_join_2kb")
    if (5228440 - 2000) <= previous <= (5228449 + 2000):
        labels.append("repaired_junction_2kb")
    return ",".join(labels) if labels else "other"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vcf", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    counts = Counter()
    classes = Counter()
    rows = []
    with open(args.vcf) as stream:
        for line in stream:
            if line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 10:
                raise ValueError("Missing VCF genotype columns")
            chrom, pos, _, ref, alt, qual, filt, inf = f[:8]
            position = int(pos)
            gt_fields = dict(zip(f[8].split(":"), f[9].split(":")))
            gt = gt_fields.get("GT", "?")
            info = info_map(inf)
            ro = number(info, "RO")
            ao = number(info, "AO")
            mq_alt = number(info, "MQM")
            mq_ref = number(info, "MQMR")
            dp = number(info, "DP")
            ratio = (ao / ro if ro is not None and ro > 0 and ao is not None
                     else float("inf") if ro == 0 and ao is not None and ao > 0
                     else None)
            classes[gt] += 1
            region = region_for(position)
            counts[region] += 1
            rows.append((chrom, position, old_pos(position), ref, alt, gt,
                         int(dp) if dp is not None else "NA",
                         int(ro) if ro is not None else "NA",
                         int(ao) if ao is not None else "NA",
                         ("INF" if ratio == float("inf") else f"{ratio:.3f}") if ratio is not None else "NA",
                         f"{mq_ref:.2f}" if mq_ref is not None else "NA",
                         f"{mq_alt:.2f}" if mq_alt is not None else "NA",
                         region, filt))
    rows.sort(key=lambda row: row[1])
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as dest:
        dest.write("contig\tpos_rerotated\tpos_old_gap10\tref\talt\tGT\t"
                   "DP\tRO\tAO\tAO_over_RO\tMQMR\tMQM\tregion\tFILTER\n")
        for row in rows:
            dest.write("\t".join(map(str, row)) + "\n")
    print(f"VCF records: {len(rows)}")
    print("Genotypes:", " ".join(f"{g}={n}" for g, n in sorted(classes.items())))
    for label in ("left_repeat_arm", "intervening_edge_3", "repaired_10bp_junction",
                  "right_repeat_arm", "original_fasta_join_2kb",
                  "repaired_junction_2kb"):
        print(f"{label}: {sum(label in row[12].split(',') for row in rows)} calls")
    print("GT=1 calls grouped by AO/RO and alternate mapping quality:")
    for label, predicate in (
        ("AO/RO>=3 (includes RO=0)", lambda r: r[9] != "NA" and (r[9] == "INF" or float(r[9]) >= 3)),
        ("AO/RO<3", lambda r: r[9] not in ("NA", "INF") and float(r[9]) < 3),
        ("MQM<20", lambda r: r[11] != "NA" and float(r[11]) < 20),
        ("MQM>=20", lambda r: r[11] != "NA" and float(r[11]) >= 20),
    ):
        print(f"{label}: {sum(r[5] == '1' and predicate(r) for r in rows)}")
    print(f"Full call table: {out}")
    print("NOTE: a GT=1 FreeBayes call alone does not establish an accepted"
          " Pypolca correction; multiple allele or mapping criteria apply.")


if __name__ == "__main__":
    main()
