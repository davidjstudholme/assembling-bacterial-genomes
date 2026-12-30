#!/usr/bin/env python3
"""Read-only audit of Illumina-only Unicycler assemblies from a plan TSV.

Uses Python standard library only; avoids user-site Biopython/NumPy issues.
Produces one sample-level TSV and one candidate-level TSV.
No FASTA, graph or plan is modified.
"""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

def fasta_records(path):
    header = None
    parts = []
    with path.open() as fh:
        for line in fh:
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(parts)
                header = line[1:].strip()
                parts = []
            elif line.strip():
                if header is None:
                    raise ValueError(f"Sequence before FASTA header in {path}")
                parts.append(line.strip().upper())
        if header is not None:
            yield header, "".join(parts)

def classify(header):
    h = header.lower()
    return "circular=true" in h or "[topology=circular]" in h or "topology=circular" in h

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", type=Path, default=Path("short-read-first/plasmid_survey_all46_results.tsv"))
    p.add_argument("--output-prefix", type=Path, default=Path("short-read-first/plasmid_survey_all46_inventory"))
    p.add_argument("--small-max", type=int, default=200000, help="Include all contigs <= this length alongside any circular contig.")
    a = p.parse_args()
    if a.small_max < 1:
        p.error("--small-max must be positive")
    if not a.plan.is_file():
        p.error(f"Plan not found: {a.plan}")
    samples = []
    candidates = []
    with a.plan.open(newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    if len({(r["project"],r["sample"]) for r in rows}) != len(rows):
        p.error("Duplicate project/sample rows in plan")
    for row in rows:
        f = Path(row["assembly_output"])
        is_main = row.get("hybracter_status") == "complete_hybracter"
        item = dict(project=row["project"], sample=row["sample"],
                    cohort="primary_46" if is_main else "rescue_or_review",
                    run_status=row.get("run_status",""), fasta=str(f),
                    fasta_present=str(f.is_file()), contigs=0, total_bp=0,
                    circular_contigs=0, circular_small_contigs=0,
                    small_contigs=0, candidate_contigs=0, errors="")
        if f.is_file():
            try:
                contigs = 0
                total = 0
                for header, seq in fasta_records(f):
                    contigs += 1
                    total += len(seq)
                    circ = classify(header)
                    small = len(seq) <= a.small_max
                    item["circular_contigs"] += int(circ)
                    item["small_contigs"] += int(small)
                    item["circular_small_contigs"] += int(circ and small)
                    if circ or small:
                        item["candidate_contigs"] += 1
                        ident = header.split()[0]
                        depth = ""
                        for tok in header.split():
                            if tok.startswith("depth="):
                                depth = tok.split("=",1)[1]
                                break
                        candidates.append(dict(project=row["project"],sample=row["sample"],
                                               cohort=item["cohort"],contig=ident,
                                               length_bp=len(seq),circular=str(circ),
                                               relative_depth=depth,
                                               sha256=hashlib.sha256(seq.encode()).hexdigest(),
                                               header=header, fasta=str(f),
                                               category="circular" if circ else "small_non_circular"))
                item["contigs"] = contigs
                item["total_bp"] = total
                if not contigs:
                    item["errors"] = "empty_or_no_fasta_records"
            except (OSError, ValueError) as exc:
                item["errors"] = str(exc)
        else:
            item["errors"] = "missing_fasta"
        samples.append(item)
    sample_dest=Path(str(a.output_prefix)+"_samples.tsv")
    candidate_dest=Path(str(a.output_prefix)+"_candidates.tsv")
    for path in (sample_dest,candidate_dest):
        if path.exists():
            p.error(f"Refusing to overwrite {path}")
    sample_dest.parent.mkdir(parents=True,exist_ok=True)
    with sample_dest.open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(samples[0]),delimiter="\t")
        w.writeheader();w.writerows(samples)
    candidate_fields=["project","sample","cohort","contig","length_bp","circular",
                      "relative_depth","sha256","header","fasta","category"]
    with candidate_dest.open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=candidate_fields,delimiter="\t")
        w.writeheader();w.writerows(candidates)
    print("Samples in plan:",len(samples))
    print("Run statuses:",dict(Counter(r["run_status"] for r in samples)))
    print("Missing/invalid FASTAs:",sum(bool(r["errors"]) for r in samples))
    print("Cohorts:",dict(Counter(r["cohort"] for r in samples)))
    for cohort in ("primary_46","rescue_or_review"):
        group=[r for r in samples if r["cohort"]==cohort]
        print(cohort, "samples",len(group),
              "circular-containing samples",sum(r["circular_contigs"]>0 for r in group),
              "circular contigs",sum(r["circular_contigs"] for r in group))
        for r in group:
            if r["circular_contigs"]:
                print("  CIRCULAR",r["project"],r["sample"],r["circular_contigs"])
    print("Candidate contigs (circular or <=small-max):",len(candidates))
    print("Sample summary:",sample_dest)
    print("Candidate inventory:",candidate_dest)
    print("NOTE: Circularity and small size do not establish plasmid identity.")

if __name__ == "__main__":
    main()
