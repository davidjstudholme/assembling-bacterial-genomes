#!/usr/bin/env python3
"""Reconcile Medaka2-to-Pypolca substitutions with targeted haploid VCF.

This deliberately assesses only exact single-nucleotide substitutions.
It does not classify indels or regard absent VCF records as negative
evidence. The VCF must be from reads mapped to Medaka2.

Usage:
  python3 scripts/audit_polishing_snp_calls.py \
    --events short-read-first/local-reports/NCPPB_2436/illumina_net.variants.tsv \
    --vcf short-read-first/local-reports/NCPPB_2436/illumina_vs_medaka2.polishing_regions.haploid.vcf.gz \
    --out short-read-first/local-reports/NCPPB_2436/illumina_net.snp_audit.tsv
"""
import argparse
import collections
import csv
import subprocess
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--vcf", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()

    # Report all records, including indels, for conservative positional checks.
    proc = subprocess.run(
        ["bcftools", "query",
         "-f", "%CHROM\\t%POS\\t%REF\\t%ALT\\t%QUAL[\\t%GT\\t%DP\\t%AD]\\n",
         str(a.vcf)],
        check=True, text=True, capture_output=True
    )
    bypos = collections.defaultdict(list)
    all_rows = []
    for line in proc.stdout.splitlines():
        fields = line.split("\t")
        if len(fields) != 8:
            raise ValueError(f"Unexpected VCF query output: {line!r}")
        chrom, pos, ref, alts, qual, gt, dp, ad = fields
        v = dict(chrom=chrom, pos=int(pos), ref=ref.upper(),
                 alt=alts.upper(), qual=qual, gt=gt, dp=dp, ad=ad)
        bypos[(chrom, int(pos))].append(v)
        all_rows.append(v)

    with a.events.open(newline="") as fh:
        events = list(csv.DictReader(fh, delimiter="\t"))
    substitutions = [ev for ev in events if ev["type"] == "substitution"]
    output = []
    for ev in substitutions:
        chrom = ev["medaka_contig"]
        pos = int(ev["medaka_start0"]) + 1
        before = ev["medaka_allele"].upper()
        after = ev["pypolca_allele"].upper()
        records = bypos.get((chrom, pos), [])
        # Exact REF/ALT is reliable for substitutions; a complex or
        # overlapping indel call needs separate normalization/assessment.
        exact = [
            v for v in records
            if v["ref"] == before and after in v["alt"].split(",")
            and len(before) == len(after) == 1
        ]
        if len(exact) == 1:
            v = exact[0]
            label = "exact_alt_call"
        elif len(exact) > 1:
            v = exact[0]
            label = "ambiguous_multiple_exact_calls"
        elif records:
            v = records[0]
            label = "different_or_complex_call_at_position"
        else:
            v = {}
            label = "no_variant_call_at_position"
        output.append(dict(
            event_id=ev["event_id"], contig=chrom, pos1=pos,
            medaka_allele=before, pypolca_allele=after,
            status=label, vcf_ref=v.get("ref", ""),
            vcf_alt=v.get("alt", ""), vcf_qual=v.get("qual", ""),
            vcf_gt=v.get("gt", ""), vcf_dp=v.get("dp", ""),
            vcf_ad=v.get("ad", "")
        ))

    if len(substitutions) != 234:
        print(f"NOTE: observed {len(substitutions)} substitution events (expected 234 for NCPPB 2436)")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(output[0]) if output else [
            "event_id", "contig", "pos1", "medaka_allele", "pypolca_allele",
            "status", "vcf_ref", "vcf_alt", "vcf_qual", "vcf_gt", "vcf_dp",
            "vcf_ad"
        ], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)

    stats = collections.Counter(v["status"] for v in output)
    dps = []
    for v in all_rows:
        try:
            dps.append(int(v["dp"]))
        except ValueError:
            pass
    print(f"VCF records: {len(all_rows)}")
    print(f"VCF calls with DP=1: {sum(v == 1 for v in dps)}")
    print(f"VCF calls with DP<10: {sum(v < 10 for v in dps)}")
    print(f"VCF calls with DP>=20: {sum(v >= 20 for v in dps)}")
    print(f"Known substitutions compared: {len(output)}")
    for key in ("exact_alt_call", "different_or_complex_call_at_position",
                "ambiguous_multiple_exact_calls", "no_variant_call_at_position"):
        print(f"  {key}: {stats[key]}")
    print("No-call means unclassified (not a confirmed Medaka allele).")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
