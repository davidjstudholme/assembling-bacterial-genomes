#!/usr/bin/env python3
"""Compute original ONT yield and read-level Q metrics from Dorado sequencing summaries.

Uses the Hybracter sample CSV to match sample IDs to sequencing-summary filenames.
Does NOT read FASTQ, and never commits per-read identifiers or raw QC to GitHub.

Example (from repository root):
 python3 scripts/summarise_dorado_qc.py \
   --qc-dir ../project-12388/P0272_261208_12388/09_QC_reports \
   --projects ncppb-dec-26 si-dec-2026 \
   --covariates polishing-analysis/ont_vs_polishing.tsv \
   --output polishing-analysis/dorado_read_quality.tsv

Pass/fail classification uses passes_filtering. Q20/Q30 metrics are fractions of
READS or BASES in reads whose reported *mean read Q* meets the threshold;
they are not fractions of individual bases with base quality >= Q20/Q30.
"""
import argparse
import csv
import gzip
import math
import statistics
from pathlib import Path

def read_tsv(path):
    if not path or not path.is_file():
        return []
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def rank(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    result = [0.] * len(x)
    i = 0
    while i < len(x):
        j = i + 1
        while j < len(x) and x[order[i]] == x[order[j]]:
            j += 1
        for k in range(i, j):
            result[order[k]] = (i + 1 + j) / 2
        i = j
    return result

def spearman(pairs):
    if len(pairs) < 4:
        return ""
    rx, ry = (rank(list(v)) for v in zip(*pairs))
    mx, my = statistics.mean(rx), statistics.mean(ry)
    numerator = sum((x-mx)*(y-my) for x,y in zip(rx,ry))
    denominator = math.sqrt(sum((x-mx)**2 for x in rx)*sum((y-my)**2 for y in ry))
    return round(numerator/denominator, 4) if denominator else ""

def n50(lengths, total):
    covered = 0
    for length in sorted(lengths, reverse=True):
        covered += length
        if covered * 2 >= total:
            return length
    return ""

def calculate(path):
    all_reads = 0
    all_bases = 0
    fail_reads = 0
    pass_lens, pass_qual = [], []
    pass_bases = pass_q20_bases = pass_q30_bases = 0
    q20_reads = q30_reads = 0
    invalid = 0
    with gzip.open(path, "rt", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        required = {"passes_filtering", "sequence_length_template", "mean_qscore_template"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(str(path) + " missing columns: " + ", ".join(sorted(missing)))
        for row in reader:
            try:
                length = int(row["sequence_length_template"])
                score = float(row["mean_qscore_template"])
            except (TypeError, ValueError):
                invalid += 1
                continue
            if length < 1 or not math.isfinite(score):
                invalid += 1
                continue
            all_reads += 1
            all_bases += length
            flag = (row["passes_filtering"] or "").strip().upper()
            if flag != "TRUE":
                fail_reads += 1
                continue
            pass_lens.append(length)
            pass_qual.append(score)
            pass_bases += length
            if score >= 20:
                q20_reads += 1
                pass_q20_bases += length
            if score >= 30:
                q30_reads += 1
                pass_q30_bases += length
    n_pass = len(pass_lens)
    return {
        "total_read_count": all_reads,
        "total_yield_bp": all_bases,
        "pass_read_count": n_pass,
        "pass_yield_bp": pass_bases,
        "fail_read_count": fail_reads,
        "pass_read_pct": round(100*n_pass/all_reads, 3) if all_reads else "",
        "pass_yield_pct": round(100*pass_bases/all_bases, 3) if all_bases else "",
        "pass_read_n50_bp": n50(pass_lens, pass_bases) if n_pass else "",
        "pass_median_read_bp": statistics.median(pass_lens) if n_pass else "",
        "pass_mean_read_q": round(statistics.mean(pass_qual), 4) if n_pass else "",
        "pass_median_read_q": round(statistics.median(pass_qual), 4) if n_pass else "",
        "pass_reads_q20_pct": round(100*q20_reads/n_pass, 3) if n_pass else "",
        "pass_bases_in_reads_q20_pct": round(100*pass_q20_bases/pass_bases, 3) if pass_bases else "",
        "pass_reads_q30_pct": round(100*q30_reads/n_pass, 3) if n_pass else "",
        "pass_bases_in_reads_q30_pct": round(100*pass_q30_bases/pass_bases, 3) if pass_bases else "",
        "invalid_rows": invalid,
    }

def manifest_samples(project):
    manifest = project / "hybracter.csv"
    if not manifest.is_file():
        raise FileNotFoundError(manifest)
    with manifest.open(newline="") as fh:
        for row in csv.reader(fh):
            if not row or row[0].strip().lower() in ("sample", "sample_id"):
                continue
            if len(row) < 2:
                raise ValueError("Incomplete manifest row in " + str(manifest))
            sample, fastq = row[0].strip(), Path(row[1].strip()).name
            if "_PBM" not in fastq:
                raise ValueError("Unexpected ONT FASTQ name for " + sample + ": " + fastq)
            # Preserves case: 12388_SI_4 and 12388_Sl_4 must not be conflated.
            yield sample, fastq.split("_PBM", 1)[0]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--qc-dir", type=Path, required=True)
    p.add_argument("--projects", nargs="+", required=True, type=Path)
    p.add_argument("--covariates", type=Path, default=None)
    p.add_argument("--output", type=Path, default=Path("polishing-analysis/dorado_read_quality.tsv"))
    a = p.parse_args()
    covars = {(r["project"],r["sample"]):r for r in read_tsv(a.covariates)}
    data = []
    for project in a.projects:
        for sample, prefix in manifest_samples(project):
            matches = sorted(a.qc_dir.glob(prefix + "_*_sequencing_summary.txt.gz"))
            # Every flowcell is aggregated as distinct input; a missing file is not zero.
            record = {"project": project.name, "sample": sample,
                      "qc_files": len(matches), "qc_status": "missing"}
            if len(matches) == 1:
                record.update(calculate(matches[0]))
                record["qc_status"] = "ok"
            elif len(matches) > 1:
                record["qc_status"] = "multiple_files_review_needed"
            matched = covars.get((project.name,sample), {})
            record["gross_illumina_blocks"] = matched.get("gross_illumina_blocks","")
            record["net_illumina_edits"] = matched.get("net_illumina_edits","")
            record["hybracter_ont_filtered_bp"] = matched.get("ont_filtered_bp","")
            record["hybracter_ont_read_n50"] = matched.get("ont_read_n50","")
            data.append(record)
    metrics = ["total_read_count","total_yield_bp","pass_read_count","pass_yield_bp",
               "fail_read_count","pass_read_pct","pass_yield_pct","pass_read_n50_bp",
               "pass_median_read_bp","pass_mean_read_q","pass_median_read_q",
               "pass_reads_q20_pct","pass_bases_in_reads_q20_pct",
               "pass_reads_q30_pct","pass_bases_in_reads_q30_pct","invalid_rows"]
    columns = ["project","sample","qc_files","qc_status"] + metrics + [
        "gross_illumina_blocks","net_illumina_edits",
        "hybracter_ont_filtered_bp","hybracter_ont_read_n50"]
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, delimiter="\t", fieldnames=columns)
        writer.writeheader()
        writer.writerows(data)
    print("Wrote", len(data), "sample rows to", a.output)
    for project in a.projects:
        subset = [r for r in data if r["project"] == project.name]
        print("\n" + project.name + ": " + str(len(subset)) + " samples; " +
              str(sum(r["qc_status"] == "ok" for r in subset)) + " QC summaries matched")
        for outcome in ("gross_illumina_blocks", "net_illumina_edits"):
            print("Outcome", outcome)
            for predictor in ("total_yield_bp", "pass_yield_bp","pass_median_read_q",
                              "pass_bases_in_reads_q20_pct","pass_read_n50_bp"):
                pairs=[]
                for r in subset:
                    try:
                        if r["qc_status"] == "ok":
                            pairs.append((float(r[predictor]), float(r[outcome])))
                    except (ValueError, TypeError, KeyError):
                        pass
                print("  {}: n={} rho={}".format(predictor, len(pairs), spearman(pairs) or "NA"))
    print("\nCAUTION: exploratory correlations only; read-Q threshold metrics are based on mean Q per read.")

if __name__ == "__main__":
    main()
