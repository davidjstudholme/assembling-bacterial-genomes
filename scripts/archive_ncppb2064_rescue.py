#!/usr/bin/env python3
"""Archive investigator-approved NCPPB 2064 in a disposable Git worktree.
No upload or git push. Registry selection requires the verified FASTA.
"""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

KEY = "NCPPB_2064"
DIR = Path("short-read-first/chromosome-rescue/NCPPB_2064")
CUR = Path("assembly_curation/NCPPB_2064")
ORIGINAL = Path("PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-misc2/FINAL_OUTPUT/complete/NCPPB_2064_lablab_final.fasta")
FASTA = "NCPPB_2064_candidate_dnaA.fasta"
EXPECTED = "4b47e149d51a36d2e085fc720b9ca056e5b057948e0f19d6cd8f16ff3d7d68a0"
V4 = "72149a37920078ee9efad33dd15896884634f07b9f214b774a1e16edf2e31490"
LIMITS = ("No single ONT read spans entire tandem array and both unique outer flanks; "
          "structure inferred from anchored junction reads and dosage evidence. Plasmid indels "
          "supported by local haplotypes but not distant unique anchors.")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root", required=True, type=Path)
    p.add_argument("--repo-root", required=True, type=Path)
    a = p.parse_args()
    source, repo = a.source_root.resolve(), a.repo_root.resolve()
    if source == repo:
        raise SystemExit("Use a separate disposable worktree")
    src, cur = source / DIR, repo / CUR
    archive = repo / DIR / "archived_assemblies"
    sys.path.insert(0,str(repo / "scripts"))
    from verify_ncbi_sequences import read_fasta, content_hash, reverse_complement

    final = src / FASTA
    v4 = src / "trial_junction/candidate_v4.fasta"
    if sha(final) != EXPECTED or sha(v4) != V4:
        raise SystemExit("Approved sequence file checksum mismatch")
    seqs, before = read_fasta(final), read_fasta(v4)
    if list(map(len,seqs)) != [5293503,77757,27985] or any(set(s)-set(b"ACGT") for s in seqs):
        raise SystemExit("Replicon sequence validation failed")
    rc = reverse_complement(before[0])
    if (rc+rc).find(seqs[0]) != 3829606 or before[1:] != seqs[1:]:
        raise SystemExit("Rotation/plasmid validation failed")

    registry = repo / "curated_assemblies.tsv"
    with registry.open(newline="") as f:
        reader = csv.DictReader(f,delimiter="\t")
        columns, rows = reader.fieldnames, list(reader)
    if any(r["isolate_key"]==KEY for r in rows) or (cur/FASTA).exists() or archive.exists():
        raise SystemExit("Existing archive or registry entry; review before rerun")
    if not (cur/"README.md").is_file():
        raise SystemExit("Missing curation provenance")
    sources = {ORIGINAL:"original_hybracter.fasta.gz",
               DIR/"unicycler-short-only/assembly.fasta":"original_unicycler.fasta.gz"}
    for i in range(5):
        sources[DIR/f"trial_junction/candidate_v{i}.fasta"]=f"candidate_v{i}.fasta.gz"
    sources[DIR/"trial_junction/original_rotated.fasta"]="original_rotated.fasta.gz"
    for path in sources:
        if not (source/path).is_file():
            raise SystemExit("Missing assembly: "+str(path))
    required = ["final_validation/ont_flagstat.txt","final_validation/illumina_flagstat.txt",
                "final_validation/ont_coverage.tsv","final_validation/illumina_coverage.tsv",
                "final_validation/ont_variants.tsv","final_validation/illumina_variants.tsv",
                "checkm2_comparison/output/quality_report.tsv"]
    for path in required:
        if not (src/path).is_file():
            raise SystemExit("Missing final evidence: "+path)

    archive.mkdir(parents=True)
    evidence = cur/"evidence"
    evidence.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(final,cur/FASTA)
    (cur/"fasta.sha256").write_text(EXPECTED+"  "+FASTA+"\n")
    with (archive/"manifest.tsv").open("w",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(["Archive","Original_path","Uncompressed_SHA256"])
        for path,name in sources.items():
            raw=(source/path).read_bytes()
            (archive/name).write_bytes(gzip.compress(raw,mtime=0))
            if gzip.decompress((archive/name).read_bytes())!=raw:
                raise SystemExit("Archive verification failed")
            w.writerow([name,str(path),hashlib.sha256(raw).hexdigest()])
    patterns = [
        "terminal_comparison/*.paf","comparison/unicycler_vs_hybracter.paf",
        "mapping/junction_breakpoints.tsv","mapping/both_termini_read_ids.txt",
        "trial_junction/*depth*tsv","trial_junction/*comparison.tsv",
        "trial_junction/*spanning*.tsv","trial_junction/boundary_split_alignments.tsv",
        "repeat_structure/*.tsv","repeat_structure/boundary_comparison.paf",
        "kmer_validation/*.tsv","sequence_validation/*.tsv",
        "sequence_validation/*contexts.paf","dnaapler_v4/dnaapler_*.log",
        "unicycler-short-only/unicycler.log",
    ]
    paths={src/x for x in required}
    for pattern in patterns:
        paths.update(p for p in src.glob(pattern) if p.is_file() and p.stat().st_size<=20_000_000)
    for path in sorted(paths):
        dest=evidence/path.relative_to(src)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,dest)
    entry=dict(isolate_key=KEY,curated_fasta=str(CUR/FASTA),approval_status="approved",
               approval_date="2027-01-02",contig_count="3",total_bp="5399245",
               sequence_content_sha256=content_hash(seqs),
               provenance_document=str(CUR/"README.md"),limitations=LIMITS)
    with registry.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=columns,delimiter="\t",lineterminator="\n")
        w.writeheader()
        w.writerows(rows+[entry])
    subprocess.run([sys.executable,str(repo/"scripts/recommend_analysis_assemblies.py"),"--root",str(repo)],check=True)
    with (repo/"analysis_assembly_recommendations.tsv").open(newline="") as f:
        selected=[r for r in csv.DictReader(f,delimiter="\t") if r["isolate_key"]==KEY]
    if len(selected)!=1 or selected[0]["analysis_recommendation_status"]!="approved_curated" or selected[0]["preferred_analysis_fasta"]!=str(CUR/FASTA):
        raise SystemExit("Approved analysis registry validation failed")
    for path in [cur/"README.md",repo/DIR.parent/"README.md",repo/DIR.parent/"RESCUE_QUEUE.md",repo/"ncbi_submission_status.tsv"]:
        s=path.read_text()
        s=s.replace("archival and registry integration pending verified server transfer","FASTA archived and approved analysis registry verified")
        s=s.replace("archive/registry pending verified server transfer","FASTA archived and approved analysis registry verified")
        path.write_text(s)
    print("Approved NCPPB 2064 content SHA256:",entry["sequence_content_sha256"])
    print("Archive verified; inspect and stage in worktree before committing.")

if __name__=="__main__":
    main()
