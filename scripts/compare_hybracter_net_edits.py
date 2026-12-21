#!/usr/bin/env python3
"""Compare ONT Medaka2 and final hybrid FASTAs via MUMmer dnadiff.

Examples:
 python3 scripts/compare_hybracter_net_edits.py ncppb-dec-26 --limit 1
 python3 scripts/compare_hybracter_net_edits.py ncppb-dec-26
 python3 scripts/compare_hybracter_net_edits.py ncppb-dec-26 --out polishing-analysis/ncppb_net_dnadiff.tsv

Dependencies: dnadiff (MUMmer3/4). Output consists only of QC summaries;
per-sample detailed alignment files remain in the work directory.

Caveat: dnadiff TotalIndels counts single-base indels, not indel events.
Mismatch totals depend on correct one-to-one alignment; use aligned coverage
to flag incomplete/ambiguous alignments, circular-rotation differences etc.
"""
import argparse
import csv
import re
import shutil
import subprocess
from pathlib import Path


def fasta_info(path):
    names = []
    bp = 0
    with path.open() as fh:
        for line in fh:
            if line.startswith(">"):
                names.append(line[1:].strip().split()[0])
            elif line.strip():
                bp += len(line.strip())
    return len(names), bp


def parse_report(path):
    report = {}
    section = None
    with path.open() as fh:
        for line in fh:
            line=line.strip()
            if line.startswith("[") and line.endswith("]"):
                section=line.strip("[]")
                continue
            parts=line.split()
            if len(parts) >= 3 and section and not line.startswith("NUCMER"):
                if parts[0] in ("TotalBases","AlignedBases","TotalSNPs","TotalIndels","AvgIdentity","TotalGIndels"):
                    report[(section,parts[0])]=parts[1:3]
    def metric(name, section):
        return report.get((section,name), ["",""])
    ref_total,qry_total=metric("TotalBases","Bases")
    ref_aligned,qry_aligned=metric("AlignedBases","Bases")
    def number(x):
        return float(re.sub(r"\([^)]*\)","",x).replace(",","").strip())
    cov_ref = 100*number(ref_aligned)/number(ref_total) if ref_total and ref_aligned and number(ref_total) else ""
    cov_qry = 100*number(qry_aligned)/number(qry_total) if qry_total and qry_aligned and number(qry_total) else ""
    snps=metric("TotalSNPs","SNPs")[0]
    indels=metric("TotalIndels","SNPs")[0]
    return dict(aligned_ref_pct=round(cov_ref,4) if cov_ref!="" else "",
                aligned_qry_pct=round(cov_qry,4) if cov_qry!="" else "",
                total_snps=snps,total_indel_bases=indels,
                mean_identity_pct=metric("AvgIdentity","Alignments")[0])

def resolve_inputs(root, sample):
    medaka_candidates=[
      root/"processing/complete/medaka_rd_2"/sample/"consensus.fasta",
      root/"processing/complete/medaka_round_2"/sample/"consensus.fasta"
    ]
    final_candidates=[
      root/"processing/complete/pypolca"/sample/(sample+"_corrected.fasta"),
      root/"FINAL_OUTPUT/complete"/sample/"chromosome.fasta",
    ]
    medaka=next((p for p in medaka_candidates if p.is_file()),None)
    final=next((p for p in final_candidates if p.is_file()),None)
    return medaka,final

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("--limit",type=int,default=0,help="Only first N sorted samples, to trial workflow")
    p.add_argument("--out",type=Path,default=Path("polishing-analysis/ncppb_net_dnadiff.tsv"))
    p.add_argument("--work",type=Path,default=Path("polishing-analysis/dnadiff-work"))
    p.add_argument("--force",action="store_true",help="Rerun existing dnadiff reports")
    p.add_argument("--min-coverage",type=float,default=99.0)
    args=p.parse_args()
    if shutil.which("dnadiff") is None:
        p.error("dnadiff was not found; install MUMmer, e.g. conda install -c bioconda mummer4")
    root=args.project/"hybracter-hybrid"
    summary=root/"FINAL_OUTPUT/hybracter_summary.tsv"
    if not summary.exists(): p.error("Missing Hybracter summary: "+str(summary))
    with summary.open(newline="") as f:
        samples=sorted((r["Sample"] for r in csv.DictReader(f,delimiter="\t")
                        if r.get("Complete","").lower()=="true"))
    if args.limit: samples=samples[:args.limit]
    output=[]
    for s in samples:
        medaka,final=resolve_inputs(root,s)
        row=dict(project=args.project.name,sample=s,status="missing_fasta",
                 medaka_path=str(medaka or ""),final_path=str(final or ""),
                 medaka_contigs="",final_contigs="",medaka_bp="",final_bp="",
                 aligned_ref_pct="",aligned_qry_pct="",total_snps="",
                 total_indel_bases="",mean_identity_pct="")
        if not medaka or not final:
            output.append(row)
            continue
        row["medaka_contigs"],row["medaka_bp"]=fasta_info(medaka)
        row["final_contigs"],row["final_bp"]=fasta_info(final)
        work=args.work/args.project.name/s
        work.mkdir(parents=True,exist_ok=True)
        prefix=work/"medaka2_vs_pypolca"
        report=Path(str(prefix)+".report")
        if args.force or not report.is_file():
            cmd=["dnadiff","-p",str(prefix),str(medaka.resolve()),str(final.resolve())]
            try:
                subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
            except subprocess.CalledProcessError as exc:
                row["status"]="dnadiff_error"
                print(s,"dnadiff failed:",(exc.stderr or "")[-500:])
                output.append(row)
                continue
        try:
            row.update(parse_report(report))
            a=row["aligned_ref_pct"];b=row["aligned_qry_pct"]
            if a=="" or b=="" or row["total_snps"]=="" or row["total_indel_bases"]=="":
                row["status"]="incomplete_report"
            elif min(a,b)<args.min_coverage:
                row["status"]="low_alignment_coverage"
            else:
                row["status"]="aligned_review_required"
        except (ValueError,KeyError,ZeroDivisionError) as exc:
            row["status"]="report_parse_error"
            print(s,"parse error",exc)
        output.append(row)
        print(s,row["status"],"SNPs",row["total_snps"],"indel bases",row["total_indel_bases"],"alignment coverage",row["aligned_ref_pct"],row["aligned_qry_pct"])
    cols=["project","sample","status","medaka_path","final_path","medaka_contigs",
          "final_contigs","medaka_bp","final_bp","aligned_ref_pct","aligned_qry_pct",
          "total_snps","total_indel_bases","mean_identity_pct"]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("w",newline="") as f:
        writer=csv.DictWriter(f,delimiter="\t",fieldnames=cols)
        writer.writeheader();writer.writerows(output)
    print("Wrote",len(output),"samples to",args.out)
    print("Treat these as alignment-based differences, not independently validated corrections.")
    print("Review all low-coverage, multi-contig and anomalously large SNP/indel counts.")

if __name__=="__main__":
    main()
