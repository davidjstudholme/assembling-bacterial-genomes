#!/usr/bin/env python3
"""Correlate Hybracter polishing summaries with filtered ONT read metrics.
Run: python3 scripts/ont_polishing_covariates.py ncppb-dec-26 si-dec-2026
Run summarise_hybracter_polishing.py first. Requires Python standard library.
"""
import argparse
import csv
import math
from pathlib import Path

def rows(path):
    if not path.is_file():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def rank(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    output = [0.] * len(v)
    i = 0
    while i < len(v):
        j = i + 1
        while j < len(v) and v[order[j]] == v[order[i]]:
            j += 1
        for k in range(i, j):
            output[order[k]] = (i + 1 + j) / 2
        i = j
    return output

def rho(pairs):
    if len(pairs) < 4:
        return None
    a, b = [rank(list(q)) for q in zip(*pairs)]
    am, bm = sum(a)/len(a), sum(b)/len(b)
    num = sum((x-am)*(y-bm) for x,y in zip(a,b))
    den = math.sqrt(sum((x-am)**2 for x in a)*sum((y-bm)**2 for y in b))
    return num/den if den else None

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("projects", nargs="+", type=Path)
    p.add_argument("--counts", type=Path, default=Path("polishing-analysis/stage_counts.tsv"))
    p.add_argument("--out", type=Path, default=Path("polishing-analysis/ont_vs_polishing.tsv"))
    a = p.parse_args()
    counts = {(r["project"],r["sample"],r["stage"]):r
              for r in rows(a.counts)}
    output = []
    for project in a.projects:
        root = project/"hybracter-hybrid"
        assemblies = rows(root/"FINAL_OUTPUT/hybracter_summary.tsv")
        net = {r["sample"]:r for r in rows(project/"polishing-qc/results-all/pairwise_changes.tsv")
               if r["before"]=="medaka_rd_2" and r["after"]=="pypolca"}
        for asm in assemblies:
            s = asm["Sample"]
            seq = rows(root/"processing/qc/seqkit"/(s+"_long.txt"))
            qc = seq[0] if seq else {}
            cv = {}
            for k in ("lr","sr"):
                path = root/"processing/qc/coverage"/(s+"_"+k+".txt")
                cv[k] = path.read_text().strip() if path.exists() else ""
            passes = [counts.get((project.name,s,k)) for k in ("polypolish","pypolca")]
            valid = all(t and t["status"]=="parsed" for t in passes)
            gross = sum(int(t["reported_difference_blocks"]) for t in passes) if valid else ""
            n = net.get(s)
            net_events = sum(int(n[k]) for k in ("substitutions","insertion_events","deletion_events")) if n and n["status"] in ("identical","full_alignment") else ""
            output.append(dict(project=project.name,sample=s,complete=asm.get("Complete",""),
              assembly_bp=asm.get("Total_assembly_length",""),
              ont_filtered_bp=qc.get("sum_len",""),ont_reads=qc.get("num_seqs",""),
              ont_read_n50=qc.get("N50",""),ont_mean_length=qc.get("avg_len",""),
              ont_long_coverage=cv["lr"],illumina_coverage=cv["sr"],
              gross_illumina_blocks=gross,net_illumina_edits=net_events,
              net_status=n["status"] if n else "not_analysed"))
    fields=["project","sample","complete","assembly_bp","ont_filtered_bp","ont_reads",
            "ont_read_n50","ont_mean_length","ont_long_coverage",
            "illumina_coverage","gross_illumina_blocks","net_illumina_edits","net_status"]
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter="\t")
        w.writeheader()
        w.writerows(output)
    print("Wrote",len(output),"samples to",a.out)
    for project in a.projects:
        rs=[r for r in output if r["project"]==project.name]
        print("\n",project.name)
        for y in ("gross_illumina_blocks","net_illumina_edits"):
            for x in ("ont_filtered_bp","ont_read_n50","ont_mean_length","ont_long_coverage","illumina_coverage"):
                pairs=[]
                for r in rs:
                    try: pairs.append((float(r[x]),float(r[y])))
                    except (ValueError,TypeError): pass
                v=rho(pairs)
                print(x,y,"n=",len(pairs),"rho=",round(v,3) if v is not None else "NA")
    print("Caution: post-filtering ONT yield may be capped near 100x; correlation is not causal.")

if __name__=="__main__":
    main()
