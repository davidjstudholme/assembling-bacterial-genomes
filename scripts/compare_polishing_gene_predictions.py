#!/usr/bin/env python3
"""Compare Medaka-2 versus final Pypolca Prodigal metrics and sequence edits.

Usage:
  python3 scripts/compare_polishing_gene_predictions.py \
    si-dec-2026/polishing-qc/results-all \
    --out si-dec-2026/polishing-qc/results-all/gene_prediction_changes.tsv

Inputs: stage_metrics.tsv and pairwise_changes.tsv produced by the existing
polishing-QC pipeline. No external Python packages are needed.
This compares counts ONLY; it does not establish gene homology or prove
frameshifts have been repaired. Missing/unresolved comparisons remain NA.
"""
import argparse
import csv
from pathlib import Path


def read_table(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_table(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("qc_dir", type=Path)
    p.add_argument("--out", type=Path, default=Path("gene_prediction_changes.tsv"))
    args = p.parse_args()
    metrics = read_table(args.qc_dir / "stage_metrics.tsv")
    diffs = read_table(args.qc_dir / "pairwise_changes.tsv")
    by_sample = {}
    for r in metrics:
        if r["stage"] in ("medaka_rd_2", "pypolca"):
            key = (r["sample"], r["stage"])
            if key in by_sample:
                raise ValueError("Duplicate stage/sample " + repr(key))
            by_sample[key] = r
    net = {}
    for r in diffs:
        if r["before"] == "medaka_rd_2" and r["after"] == "pypolca":
            if r["sample"] in net:
                raise ValueError("Duplicate net comparison for " + r["sample"])
            net[r["sample"]] = r
    rows = []
    samples = sorted({sample for sample, stage in by_sample}, key=lambda s: (not s.isdigit(), int(s) if s.isdigit() else s))
    for sample in samples:
        a, b = by_sample.get((sample, "medaka_rd_2")), by_sample.get((sample, "pypolca"))
        n = net.get(sample)
        if not a or not b:
            continue
        result = dict(sample=sample, status="missing_or_unresolved",
                      cds_before=a["cds"], cds_after=b["cds"],
                      cds_delta=int(b["cds"]) - int(a["cds"]),
                      protein_aa_delta=int(b["protein_aa"]) - int(a["protein_aa"]),
                      short_protein_delta=int(b["proteins_lt100aa"]) - int(a["proteins_lt100aa"]),
                      substitutions="", insertion_events="", deletion_events="",
                      inserted_bp="", deleted_bp="", ale_delta="")
        if n and n["status"] in ("identical", "full_alignment"):
            result.update(status=n["status"],
                          substitutions=n["substitutions"],
                          insertion_events=n["insertion_events"],
                          deletion_events=n["deletion_events"],
                          inserted_bp=n["inserted_bp"], deleted_bp=n["deleted_bp"],
                          ale_delta=n["ale_delta"])
        rows.append(result)
    fields = ["sample", "status", "cds_before", "cds_after", "cds_delta",
              "protein_aa_delta", "short_protein_delta", "substitutions",
              "insertion_events", "deletion_events", "inserted_bp",
              "deleted_bp", "ale_delta"]
    write_table(args.out, rows, fields)
    valid = [r for r in rows if r["status"] in ("identical", "full_alignment")]
    up = sum(r["cds_delta"] > 0 for r in valid)
    down = sum(r["cds_delta"] < 0 for r in valid)
    same = sum(r["cds_delta"] == 0 for r in valid)
    print("Samples with resolved sequence comparison:", len(valid))
    print("Predicted CDS counts increased/decreased/unchanged:", up, down, same)
    print("Net sum of CDS count changes:", sum(r["cds_delta"] for r in valid))
    print("Output:", args.out)


if __name__ == "__main__":
    main()
