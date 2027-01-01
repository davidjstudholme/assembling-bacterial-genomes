#!/usr/bin/env python3
"""Prepare and assemble the five unresolved chromosome-rescue candidates.

Uses the Illumina pairs recorded in Hybracter manifests where available. Missing
SRA pairs are recovered into an external cache. For NCPPB_2064 only, the archived
NovaSeq X run is an explicit fallback; equivalence to facility FASTP processing
has not been established.
Runs serially, preserving existing outputs. No repository push or NCBI submission.
"""
import argparse
import csv
import gzip
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

# project, manifest basename, assembly sample, ONT filename, estimate, R1, R2, SRA pair
SAMPLES = {
    "NCPPB_2064": ("PRJNA1437458-xanthomonas", "hybracter.csv", "NCPPB_2064_lablab",
                   "12037_2064_PBK60708_pass_dtrim.fastq.gz", "4700000",
                   "12037_2064_S60_R1_001_fastp_val_1.fq.gz", "12037_2064_S60_R2_001_fastp_val_2.fq.gz", ""),
    "NCPPB_2352": ("PRJNA1131460-maculifoliigardeniae", "PRJNA1131460.csv", "NCPPB_2352",
                   "SRR30037789_1.fastq.gz", "4500000", "SRR29695343_1.fastq.gz", "SRR29695343_2.fastq.gz", "SRR29695343"),
    "NCPPB_488": ("PRJNA1129907-ricini", "ricini.csv", "NCPPB_488",
                  "SRR30041327_1.fastq.gz", "4500000", "SRR29654670_1.fastq.gz", "SRR29654670_2.fastq.gz", "SRR29654670"),
    "NCPPB_3086": ("PRJNA742925", "hybracter.csv", "NCPPB_3086",
                   "SRR30016546_1.fastq.gz", "4500000", "SRR29692758_1.fastq.gz", "SRR29692758_2.fastq.gz", "SRR29692758"),
    "NCPPB_3758": ("PRJNA1130018-cyamopsidis", "PRJNA1130018.csv", "NCPPB_3758",
                   "SRR30037602_1.fastq.gz", "4500000", "SRR29655429_1.fastq.gz", "SRR29655429_2.fastq.gz", "SRR29655429"),
}

def valid(path):
    return path.is_file() and path.stat().st_size > 0

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while data := f.read(1024*1024):
            h.update(data)
    return h.hexdigest()

def run_env(env, args, **kwargs):
    return subprocess.run(["conda", "run", "--no-capture-output", "-n", env, *map(str,args)],
                          check=True, **kwargs)

def verify_manifest(project, manifest, expected):
    with (project / manifest).open(newline="") as f:
        hits = [r for r in csv.reader(f) if r and r[0] == expected[0]]
    if len(hits) != 1 or hits[0] != list(expected):
        raise ValueError(f"Original manifest does not match recorded row: {project/manifest}: {expected[0]}")

def recover_pair(run, r1_name, r2_name, cache, env, threads):
    dest = cache / run
    dest.mkdir(parents=True, exist_ok=True)
    pair = dest/r1_name, dest/r2_name
    if all(valid(p) for p in pair):
        return pair
    if any(p.exists() for p in pair):
        raise ValueError(f"Incomplete pair in cache {dest}; review before retry")
    sra = cache / "sra"
    sra.mkdir(exist_ok=True)
    run_env(env, ["prefetch", "--max-size", "100G", "-O", sra, run])
    with tempfile.TemporaryDirectory(prefix=run+"-", dir=cache) as temp:
        tmp = Path(temp)
        run_env(env, ["fasterq-dump", sra/run/(run+".sra"), "--split-files",
                     "-e", str(min(threads,8)), "-t", tmp, "-O", tmp])
        for name, final in zip((r1_name,r2_name),pair):
            fq = tmp / name.removesuffix(".gz")
            if not valid(fq):
                raise ValueError(f"Missing fetched mate: {fq}")
            with fq.open("rb") as fi, gzip.open(tmp/name,"wb",compresslevel=4) as fo:
                shutil.copyfileobj(fi,fo)
            if not valid(tmp/name):
                raise ValueError(f"Empty compressed mate: {name}")
        for name, final in zip((r1_name,r2_name),pair):
            if final.exists():
                raise ValueError(f"Refusing overwrite: {final}")
            (tmp/name).rename(final)
    return pair

def check_reads(pair, env, case):
    result = run_env(env, ["seqkit", "stats", "-a", "-T", *pair], capture_output=True, text=True)
    (case/"short_read_input_stats.tsv").write_text(result.stdout)
    rows = list(csv.DictReader(result.stdout.splitlines(), delimiter="\t"))
    if len(rows) != 2:
        raise ValueError("Expected exactly two read-stat rows")
    counts = [int(r["num_seqs"].replace(",","")) for r in rows]
    if counts[0] != counts[1] or counts[0] == 0:
        raise ValueError(f"Read count mismatch: {counts}")
    return counts[0]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--cache", type=Path, default=Path.home()/"chromosome-rescue-reads")
    p.add_argument("--threads", type=int, default=12)
    p.add_argument("--read-env", default="trycycler_env")
    p.add_argument("--assembly-env", default="unicycler_env")
    p.add_argument("--sample", choices=SAMPLES, action="append")
    p.add_argument("--facility-r1", type=Path)
    p.add_argument("--facility-r2", type=Path)
    p.add_argument("--prepare-only", action="store_true")
    a = p.parse_args()
    if a.threads < 1:
        p.error("Threads must be positive")
    if bool(a.facility_r1) != bool(a.facility_r2):
        p.error("Supply both facility overrides together")
    root = a.root.resolve()
    cache = a.cache.expanduser().resolve()
    cache.mkdir(parents=True, exist_ok=True)
    base = root/"short-read-first/chromosome-rescue"
    base.mkdir(parents=True, exist_ok=True)
    runid = time.strftime("%Y%m%d-%H%M%S")
    summary = base / ("unicycler_batch_"+runid+".tsv")
    failures = []
    with summary.open("x", newline="") as handle:
        report = csv.writer(handle, delimiter="\t", lineterminator="\n")
        report.writerow(["isolate","status","read_source","R1","R2","read_pairs","assembly","message"])
        for isolate in a.sample or list(SAMPLES):
            project, manifest, sample, ont, estimate, r1, r2, sra = SAMPLES[isolate]
            project = root/project
            case = base/isolate
            case.mkdir(parents=True, exist_ok=True)
            out = case/"unicycler-short-only"
            source = ""
            pair = ("","")
            count = ""
            status = "failed"
            message = ""
            print(f"=== {isolate} ===", flush=True)
            try:
                verify_manifest(project, manifest, (sample,ont,estimate,r1,r2))
                original_pair = (project/r1, project/r2)
                if isolate=="NCPPB_2064" and a.facility_r1:
                    pair = a.facility_r1.resolve(), a.facility_r2.resolve()
                    if tuple(x.name for x in pair) != (r1,r2):
                        raise ValueError("Facility override filenames must match the original manifest")
                    source = "facility_override"
                elif all(valid(x) for x in original_pair):
                    pair, source = original_pair, "original_local_pair"
                elif isolate == "NCPPB_2064":
                    # NCBI SRA RunInfo verified 2027-01-01: paired NovaSeq X,
                    # NCPPB_2064, SAMN56511367, PRJNA1437458, University of Exeter.
                    # Keep the original manifest unchanged and use genuine SRA filenames.
                    run = "SRR37629092"
                    pair = recover_pair(run, run+"_1.fastq.gz", run+"_2.fastq.gz",
                                        cache, a.read_env, a.threads)
                    source = ("SRA:"+run+";BioSample=SAMN56511367;"
                              "BioProject=PRJNA1437458;facility_FASTP_equivalence_unverified")
                elif sra:
                    pair, source = recover_pair(sra,r1,r2,cache,a.read_env,a.threads), "SRA:"+sra
                else:
                    raise ValueError(f"Missing exact facility pair: {original_pair}; supply verified --facility-r1 and --facility-r2")
                if not all(valid(x) for x in pair):
                    raise ValueError("Invalid FASTQ pair")
                pair = tuple(x.resolve() for x in pair)
                count = check_reads(pair,a.read_env,case)
                provenance = case/"short_read_input_provenance.tsv"
                record = (f"isolate\tmanifest\tR1\tR2\tR1_SHA256\tR2_SHA256\tread_pairs\tsource\n"
                          f"{isolate}\t{project/manifest}\t{pair[0]}\t{pair[1]}\t"
                          f"{sha256(pair[0])}\t{sha256(pair[1])}\t{count}\t{source}\n")
                if provenance.exists() and provenance.read_text() != record:
                    raise ValueError("Existing read provenance differs; review before replacing")
                provenance.write_text(record)
                if a.prepare_only:
                    status = "reads_ready"
                elif out.exists():
                    status = "existing_output_review"
                    message = "Existing output preserved; verify before reuse"
                else:
                    log = case/("unicycler_"+runid+".log")
                    with log.open("x") as f:
                        run_env(a.assembly_env, ["unicycler","--version"], stdout=f, stderr=subprocess.STDOUT)
                        run_env(a.assembly_env, ["unicycler","-1",pair[0],"-2",pair[1],
                                               "-o",out,"-t",a.threads,"--mode","normal"],
                                stdout=f,stderr=subprocess.STDOUT)
                    if not valid(out/"assembly.fasta"):
                        raise ValueError("Unicycler completed without non-empty assembly.fasta")
                    result = run_env(a.read_env, ["seqkit","stats","-a","-T",out/"assembly.fasta"],capture_output=True,text=True)
                    (case/"unicycler_assembly_stats.tsv").write_text(result.stdout)
                    status = "assembled"
            except Exception as exc:
                message = str(exc)
                failures.append(isolate)
            report.writerow([isolate,status,source,*map(str,pair),count,
                             str(out/"assembly.fasta") if valid(out/"assembly.fasta") else "",message])
            handle.flush()
            print(f"{isolate}: {status} {message}",flush=True)
    print("Batch report:", summary,flush=True)
    if failures:
        print("Failed or missing input:", ", ".join(failures),flush=True)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
