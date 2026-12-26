#!/usr/bin/env python3
"""Plan or execute Unicycler SHORT-READ-ONLY assemblies from Hybracter manifests.

Safe by default: without --run it ONLY creates a TSV plan.
Inputs: five-column Hybracter CSV (sample, ONT, genome size, Illumina R1, R2),
and FINAL_OUTPUT/hybracter_summary.tsv, which must be treated as status metadata.

From repository root, example:
 python3 scripts/short_read_first_unicycler.py --projects ncppb-dec-26 si-dec-2026 xcc-murray-dec-26 --reads-root ../project-12388/P0272_261208_12388

After review, to execute only high-priority samples:
 python3 scripts/short_read_first_unicycler.py --projects ncppb-dec-26 xcc-murray-dec-26 --reads-root ../project-12388/P0272_261208_12388 --run
"""
import argparse
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path

def truth(x):
    return str(x).strip().lower() == "true"

def read_status(project):
    p = project / "hybracter-hybrid" / "FINAL_OUTPUT" / "hybracter_summary.tsv"
    if not p.exists():
        return {}
    with p.open(newline="") as fh:
        return {r["Sample"]: r for r in csv.DictReader(fh, delimiter="\t")}

def manifest(project):
    p = project / "hybracter.csv"
    if not p.is_file():
        raise FileNotFoundError(p)
    result=[]
    with p.open(newline="") as fh:
        for line_no, row in enumerate(csv.reader(fh), 1):
            if not row or row[0].strip().startswith("#"):
                continue
            if len(row) != 5:
                raise ValueError(f"{p}:{line_no}: expected exactly five CSV columns")
            sample, ont, genome_size, r1, r2 = (x.strip() for x in row)
            if not sample or not r1 or not r2:
                raise ValueError(f"{p}:{line_no}: missing sample or Illumina read")
            result.append((sample,ont,genome_size,r1,r2))
    if len(set(r[0] for r in result)) != len(result):
        raise ValueError("Duplicate sample ID in "+str(p))
    return result

def resolve_roots(roots):
    # Build one basename index, without reading FASTQ content.
    # Must not silently select ambiguous matching files.
    index = {}
    for root in roots:
        if not root.exists():
            print(f"WARNING: reads root not found: {root}", file=sys.stderr)
            continue
        for base,dirs,files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in
                        (".git","processing","hybracter-hybrid","work","results","assemblies",
                         "unicycler-short-reads","dnadiff-work")]
            for filename in files:
                if filename.endswith((".fastq.gz",".fq.gz",".fastq",".fq")):
                    index.setdefault(filename, []).append(Path(base)/filename)
    return index

def pick(index, name):
    possibilities = index.get(Path(name).name, [])
    if len(possibilities)==1: return str(possibilities[0].resolve()),"found"
    if not possibilities: return "","missing"
    return "","ambiguous"

def classify(sample,info):
    if not info: return "status_not_available", "review"
    if not truth(info.get("Complete","")):
        return "incomplete_hybracter", "rescue"
    try:
        length=int(info.get("Total_assembly_length") or 0)
        longest=int(info.get("Longest_contig_length") or 0)
    except ValueError:
        return "complete_metrics_unparseable","review"
    if longest and length > longest*1.5 and length>8000000:
        return "complete_but_unusual_assembly","review"
    return "complete_hybracter","plasmid_survey"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--projects", nargs="+",type=Path,required=True)
    p.add_argument("--samples", nargs="+", default=None,
                   help="Optional explicit sample allowlist. Restricts both plan and --run; use project-specific samples if IDs overlap.")
    p.add_argument("--reads-root", nargs="+",type=Path,default=[],
                   help="Existing directory/directories containing original Illumina FASTQ files.")
    p.add_argument("--input-source",choices=["original","hybracter-fastp"],default="original",
                   help="original: find manifest FASTQ names under --reads-root; hybracter-fastp: use processed fastp pairs")
    p.add_argument("--plan",type=Path,default=Path("short-read-first/assembly_plan.tsv"))
    p.add_argument("--run",action="store_true",help="Execute eligible samples with resolved read pairs; complete samples also require --include-complete.")
    p.add_argument("--include-complete",action="store_true",
                   help="With --run, additionally run complete or review-category samples for plasmid survey.")
    p.add_argument("--threads",type=int,default=8)
    p.add_argument("--mode",choices=["normal","bold","conservative"],default="normal")
    p.add_argument("--min-free-gb",type=float,default=20.0)
    a=p.parse_args()
    if a.threads<1:p.error("--threads must be positive")
    if a.min_free_gb<0:p.error("--min-free-gb must be nonnegative")
    if a.run and not shutil.which("unicycler"):
        p.error("Unicycler not on PATH. Activate a dedicated Unicycler environment first.")
    if a.input_source=="original" and not a.reads_root:
        p.error("--reads-root is required when --input-source original")
    index=resolve_roots(a.reads_root) if a.input_source=="original" else {}
    rows=[]
    for project in a.projects:
        status=read_status(project)
        entries=manifest(project)
        for sample,ont,genome_size,r1,r2 in entries:
            if a.samples is not None and sample not in a.samples:
                continue
            meta=status.get(sample,{})
            state,priority=classify(sample,meta)
            if a.input_source=="hybracter-fastp":
                fastp_dir=project/"hybracter-hybrid"/"processing"/"qc"/"fastp"
                def processed_read(mate):
                    path=fastp_dir/f"{sample}_{mate}.fastq.gz"
                    if path.is_file() and path.stat().st_size>0:
                        return str(path.resolve()),"found"
                    return "","missing"
                read1,r1_status=processed_read(1)
                read2,r2_status=processed_read(2)
            else:
                read1,r1_status=pick(index,r1)
                read2,r2_status=pick(index,r2)
            out=project/"unicycler-short-reads"/sample
            complete_file=out/"assembly.fasta"
            row={
              "project":str(project),"sample":sample,"input_source":a.input_source,"hybracter_status":state,
              "priority":priority,
              "hybracter_total_bp":meta.get("Total_assembly_length",""),
              "hybracter_contigs":meta.get("Number_of_contigs",""),
              "hybracter_longest_contig_bp":meta.get("Longest_contig_length",""),
              "hybracter_longest_contig_coverage":meta.get("Longest_contig_coverage",""),
              "hybracter_plasmids":meta.get("Number_circular_plasmids",""),
              "r1_filename":r1,"r2_filename":r2,
              "r1_path":read1,"r2_path":read2,
              "r1_status":r1_status,"r2_status":r2_status,
              "assembly_output":str(complete_file),
              "run_status":"already_assembled" if complete_file.is_file() else "not_started"}
            rows.append(row)
    if a.samples is not None:
        found_samples = {row["sample"] for row in rows}
        missing_allowlist = set(a.samples) - found_samples
        if missing_allowlist:
            p.error("Specified sample(s) missing in selected project manifests: "
                    + ", ".join(sorted(missing_allowlist)))
        if len(rows) != len(set((row["project"], row["sample"]) for row in rows)):
            p.error("Duplicate project/sample combinations")
    if a.run:
        for row in rows:
            if row["priority"]!="rescue" and not a.include_complete:
                continue
            if row["run_status"]=="already_assembled":
                continue
            if row["r1_status"]!="found" or row["r2_status"]!="found":
                row["run_status"]="missing_or_ambiguous_reads";continue
            out=Path(row["assembly_output"]).parent
            if out.exists() and any(out.iterdir()):
                row["run_status"]="nonempty_output_check_manually"
                continue
            out.parent.mkdir(parents=True,exist_ok=True)
            free_gb=shutil.disk_usage(out.parent).free / 1e9
            if free_gb<a.min_free_gb:
                row["run_status"]="disk_space_below_threshold"
                print(f"STOP: free space {free_gb:.1f} GB < {a.min_free_gb:.1f} GB",file=sys.stderr)
                break
            command=["unicycler","-1",row["r1_path"],"-2",row["r2_path"],
                     "-o",str(out),"-t",str(a.threads),"--mode",a.mode]
            print("RUN",row["project"],row["sample"],"with",a.threads,"threads",flush=True)
            try:
                # Unicycler creates its output directory. Do not suppress its log.
                subprocess.run(command,check=True)
                row["run_status"]="assembled" if Path(row["assembly_output"]).is_file() else "finished_missing_assembly"
            except subprocess.CalledProcessError as e:
                row["run_status"]=f"failed_exit_{e.returncode}"
                print("WARNING: failed",row["project"],row["sample"],file=sys.stderr)
    a.plan.parent.mkdir(parents=True,exist_ok=True)
    fields=["project","sample","input_source","hybracter_status","priority","hybracter_total_bp",
            "hybracter_contigs","hybracter_longest_contig_bp",
            "hybracter_longest_contig_coverage","hybracter_plasmids",
            "r1_filename","r2_filename","r1_path","r2_path",
            "r1_status","r2_status","assembly_output","run_status"]
    with a.plan.open("w",newline="") as fh:
        w=csv.DictWriter(fh,delimiter="\t",fieldnames=fields)
        w.writeheader();w.writerows(rows)
    print("Wrote plan:",a.plan)
    for row in rows:
        print(row["project"],row["sample"],row["priority"],row["hybracter_status"],
              "reads:",row["r1_status"],row["r2_status"],"run:",row["run_status"])
    print("Counts:",len(rows),"total,",sum(r["priority"]=="rescue" for r in rows),"rescue candidates,",
          sum(r["r1_status"]=="found" and r["r2_status"]=="found" for r in rows),"matched read pairs.")
    print("Input source:",a.input_source,"(hybracter-fastp inputs are cleaned Illumina reads)")
    print("Safety: assembly.fasta is NOT automatically a verified plasmid, complete genome, or replacement for the deposited assembly.")

if __name__=="__main__":main()
