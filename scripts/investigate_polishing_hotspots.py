#!/usr/bin/env python3
"""Characterise polishing comparison-context clustering and reference sequence context.

Input: summarise_hybracter_polishing.py 'intervals.tsv' (approximate
comparison *context* coordinates, not exact edit positions) and the
corresponding Medaka round 2 FASTA.

Example:
 python3 scripts/investigate_polishing_hotspots.py \
  --intervals polishing-analysis/intervals.tsv \
  --sample NCPPB_2436 --project ncppb-dec-26 \
  --stage polypolish \
  --fasta ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta \
  --out polishing-analysis/NCPPB_2436_polypolish_hotspots.tsv

Counts each approximate comparison region once based on its midpoint,
not the number of altered bases. Repeat metrics are descriptive and
do not establish a causal mechanism.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

def load_fasta(path):
    result = {}
    key = None
    chunks = []
    with path.open() as f:
        for line in f:
            if line.startswith(">"):
                if key is not None:
                    if key in result:
                        raise ValueError("Duplicate FASTA identifier "+key)
                    result[key] = "".join(chunks).upper()
                key = line[1:].strip().split()[0]
                chunks = []
            elif line.strip():
                chunks.append(line.strip())
        if key is not None:
            result[key] = "".join(chunks).upper()
    if not result: raise ValueError("Empty FASTA: "+str(path))
    return result

def frac_gc(s):
    n = sum(x in "ACGT" for x in s)
    return round(100*sum(x in "GC" for x in s)/n,3) if n else ""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--intervals",type=Path,required=True)
    p.add_argument("--sample",required=True)
    p.add_argument("--project",required=True)
    p.add_argument("--stage",default="polypolish")
    p.add_argument("--fasta",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--window",type=int,default=10000)
    p.add_argument("--hotspot-bp",type=int,default=20000)
    p.add_argument("--k",type=int,default=15)
    a=p.parse_args()
    if min(a.window,a.hotspot_bp,a.k)<1:p.error("All numerical arguments must be positive")
    seqs=load_fasta(a.fasta)
    with a.intervals.open(newline="") as f:
        rows=[r for r in csv.DictReader(f,delimiter="\t")
              if r["sample"]==a.sample and r["project"]==a.project and r["stage"]==a.stage]
    if not rows:p.error("No comparison-context rows matched sample/project/stage")
    names=set(r["contig"] for r in rows)
    mapping={}
    for name in names:
        if name in seqs: mapping[name]=name
        elif len(names)==len(seqs)==1:
            mapping[name]=next(iter(seqs))
            print("WARNING: mapping sole comparison contig",name,"to sole FASTA contig",mapping[name],
                  "; confirm coordinates refer to same chromosome and orientation")
        else:
            p.error("Cannot match comparison contig "+name+" to FASTA identifiers: "+",".join(seqs))
    by_contig=Counter()
    by_bin=Counter()
    skipped=0
    for row in rows:
        try: mid=int(row["midpoint"])
        except ValueError:
            skipped+=1
            continue
        contig=mapping[row["contig"]]
        if mid<0 or mid>=len(seqs[contig]):
            skipped+=1
            continue
        by_contig[contig]+=1
        by_bin[(contig,mid//a.window)]+=1
    outputs=[]
    for contig,seq in seqs.items():
        if contig not in by_contig:continue
        # Repeated k-mers counted across entire contig, once per contig.
        freq=Counter(seq[i:i+a.k] for i in range(len(seq)-a.k+1)
                     if all(c in "ACGT" for c in seq[i:i+a.k]))
        for b in range((len(seq)+a.window-1)//a.window):
            start=b*a.window;end=min(len(seq),start+a.window)
            window=seq[start:end]
            n=0;multi=0
            for i in range(start,max(start,end-a.k+1)):
                kmer=seq[i:i+a.k]
                if len(kmer)==a.k and all(c in "ACGT" for c in kmer):
                    n+=1;multi+=freq[kmer]>1
            outputs.append(dict(project=a.project,sample=a.sample,stage=a.stage,
                contig=contig,start=start,end=end,window_bp=end-start,
                context_regions=by_bin.get((contig,b),0),
                contexts_per_10kb=round(by_bin.get((contig,b),0)*10000/(end-start),4),
                gc_pct=frac_gc(window),
                repeated_kmer_pct=round(100*multi/n,3) if n else ""))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    fields=["project","sample","stage","contig","start","end","window_bp",
            "context_regions","contexts_per_10kb","gc_pct","repeated_kmer_pct"]
    with a.out.open("w",newline="") as f:
        w=csv.DictWriter(f,delimiter="\t",fieldnames=fields)
        w.writeheader();w.writerows(outputs)
    for contig,seq in seqs.items():
        if contig not in by_contig:continue
        n=sum(count for (c,b),count in by_bin.items() if c==contig)
        hot=sum(count for (c,b),count in by_bin.items() if c==contig and b*a.window<a.hotspot_bp)
        # Exact midpoint criterion rather than whole-bin count in case
        # hotspot length is not divisible by window size.
        precise=sum(1 for r in rows if mapping[r["contig"]]==contig and
                    0<=int(r["midpoint"])<min(len(seq),a.hotspot_bp))
        print(contig,"length",len(seq),"context regions",n,
              "midpoints in first",a.hotspot_bp,"bp:",precise,
              "(" + str(round(100*precise/n,2))+"% of valid context regions)",
              "window fraction of chromosome",round(100*min(a.hotspot_bp,len(seq))/len(seq),3),"%")
    if skipped:print("WARNING: skipped",skipped,"invalid/out-of-range comparison contexts")
    print("Wrote",a.out)
    print("Reminder: these positions reflect approximate comparison contexts, not verified net SNP/indel coordinates.")

if __name__=="__main__":main()
