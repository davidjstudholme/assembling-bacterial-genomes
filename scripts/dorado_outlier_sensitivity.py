#!/usr/bin/env python3
"""Leave-one-out sensitivity of Dorado quality versus Illumina polishing.

Run:
 python3 scripts/dorado_outlier_sensitivity.py \
   polishing-analysis/dorado_read_quality.tsv \
   --out polishing-analysis/dorado_outlier_sensitivity.tsv

No SciPy dependency. Recomputes tie-aware Spearman correlation using
the full data and each single-sample exclusion, with no p-values.
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

PREDICTORS = ["pass_read_n50_bp", "pass_median_read_q",
              "pass_bases_in_reads_q20_pct", "total_yield_bp"]
OUTCOMES = ["gross_illumina_blocks", "net_illumina_edits"]

def ranks(v):
    order=sorted(range(len(v)),key=lambda i:v[i])
    result=[0.0]*len(v)
    i=0
    while i<len(v):
        j=i+1
        while j<len(v) and v[order[j]]==v[order[i]]:j+=1
        for k in range(i,j): result[order[k]]=(i+1+j)/2
        i=j
    return result

def spearman(pairs):
    if len(pairs)<4:return None
    a,b=map(ranks,zip(*pairs))
    ma=sum(a)/len(a);mb=sum(b)/len(b)
    ab=sum((x-ma)*(y-mb) for x,y in zip(a,b))
    aa=sum((x-ma)**2 for x in a)
    bb=sum((y-mb)**2 for y in b)
    return ab/math.sqrt(aa*bb) if aa>0 and bb>0 else None

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input",type=Path)
    ap.add_argument("--out",type=Path,default=Path("polishing-analysis/dorado_outlier_sensitivity.tsv"))
    args=ap.parse_args()
    with args.input.open(newline="") as fh: data=list(csv.DictReader(fh,delimiter="\t"))
    by_project=defaultdict(list)
    for r in data:
        if r.get("qc_status")=="ok":
            by_project[r["project"]].append(r)
    output=[]
    for project, rs in sorted(by_project.items()):
        for target in OUTCOMES:
            for metric in PREDICTORS:
                valid=[]
                for r in rs:
                    try:valid.append((r["sample"],float(r[metric]),float(r[target])))
                    except (KeyError,ValueError,TypeError):pass
                if len(valid)<4:continue
                base=spearman([(x,y) for _,x,y in valid])
                output.append(dict(project=project,predictor=metric,outcome=target,
                    excluded_sample="NONE",n=len(valid),spearman_rho="" if base is None else round(base,5)))
                for i,(sample,_,_) in enumerate(valid):
                    subset=[(x,y) for j,(_,x,y) in enumerate(valid) if i!=j]
                    estimate=spearman(subset)
                    output.append(dict(project=project,predictor=metric,outcome=target,
                        excluded_sample=sample,n=len(subset),
                        spearman_rho="" if estimate is None else round(estimate,5)))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    cols=["project","predictor","outcome","excluded_sample","n","spearman_rho"]
    with args.out.open("w",newline="") as fh:
        writer=csv.DictWriter(fh,fieldnames=cols,delimiter="\t")
        writer.writeheader();writer.writerows(output)
    for project in sorted(by_project):
        print("\n"+project)
        for target in OUTCOMES:
            for metric in ("pass_read_n50_bp","pass_bases_in_reads_q20_pct"):
                sub=[x for x in output if x["project"]==project and x["predictor"]==metric and x["outcome"]==target]
                if not sub:continue
                whole=next(x for x in sub if x["excluded_sample"]=="NONE")
                singles=[x for x in sub if x["excluded_sample"]!="NONE" and x["spearman_rho"]!=""]
                if not singles:continue
                lo=min(singles,key=lambda x:x["spearman_rho"])
                hi=max(singles,key=lambda x:x["spearman_rho"])
                print(target,metric,"all",whole["spearman_rho"],"omit-one range",
                      lo["spearman_rho"],"to",hi["spearman_rho"],
                      "(omitted",lo["excluded_sample"],"and",hi["excluded_sample"]+")")
    print("Saved",args.out,"; descriptive only; do not interpret as an accuracy benchmark.")

if __name__=="__main__":main()
