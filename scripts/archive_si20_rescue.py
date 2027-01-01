#!/usr/bin/env python3
"""Archive approved SI-20 from the submitter's server into a clean Git worktree.

No Git push or NCBI upload is performed. Run in an expendable worktree.
"""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

KEY = "local:si-dec-2026:20"
DIR = Path("short-read-first/chromosome-rescue/SI-20")
CUR = Path("assembly_curation/SI-20")
FASTA = "SI-20_candidate_dnaA.fasta"
EXPECTED = "f4b06b348c855ca95e3084aca3e9e95555fcd14c38600a3911915d9ae87f4e22"
LIMITATIONS = ("Circularity inferred from consistent assembly graphs, overlapping ONT reads and Illumina "
               "k-mer multiplicity; no uniquely anchored full-array-spanning ONT read. "
               "17-C homopolymer is best-supported estimate with residual uncertainty.")

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root", required=True, type=Path)
    p.add_argument("--repo-root", required=True, type=Path)
    args = p.parse_args()
    src = args.source_root.resolve() / DIR
    repo = args.repo_root.resolve()
    cur = repo / CUR
    archive = repo / DIR / "archived_assemblies"
    sys.path.insert(0, str(repo / "scripts"))
    from verify_ncbi_sequences import read_fasta, content_hash

    if sha(src / FASTA) != EXPECTED:
        raise SystemExit("Approved final FASTA checksum mismatch")
    seqs = read_fasta(src / FASTA)
    if len(seqs) != 1 or len(seqs[0]) != 5128394 or set(seqs[0]) - set(b"ACGT"):
        raise SystemExit("Final FASTA sequence validation failed")
    registry = repo / "curated_assemblies.tsv"
    with registry.open(newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        columns = reader.fieldnames
        rows = list(reader)
    if any(r["isolate_key"] == KEY for r in rows):
        raise SystemExit("SI-20 already registered; review before rerun")
    if not (cur / "README.md").is_file():
        raise SystemExit("Curation provenance missing")
    if (cur / FASTA).exists() or archive.exists():
        raise SystemExit("Archive already exists; review before rerun")
    sources = {
        "chromosome.fasta": "original_hybracter.fasta.gz",
        "unicycler-short-only/assembly.fasta": "original_unicycler.fasta.gz",
        "trial_junction/junction_patch.fasta": "junction_patch.fasta.gz",
        "trial_junction/candidate_v0.fasta": "candidate_v0.fasta.gz",
        "trial_junction/candidate_v1.fasta": "candidate_v1.fasta.gz",
        "trial_junction/candidate_v2.fasta": "candidate_v2.fasta.gz",
    }
    checks = {
        "trial_junction/candidate_v0.fasta": "f326f8070ac012f701ada02283d6ff59490fd504266050f30fb25a5f11c8b386",
        "trial_junction/candidate_v1.fasta": "1bdce70b5a7bcf398f19fe07ac29af76717e2b7f64467d2dbdde6003aa9dedaa",
        "trial_junction/candidate_v2.fasta": "be7925285535832e1490c7a22b48eb59c4fe3f0667d71bdffa4464a01e3b8908",
    }
    for path in sources:
        if not (src / path).is_file():
            raise SystemExit("Missing source: " + path)
    for path, expected in checks.items():
        if sha(src / path) != expected:
            raise SystemExit("Trial FASTA checksum mismatch: " + path)
    # Verify v2 -> final exact forward rotation.
    v2 = read_fasta(src / "trial_junction/candidate_v2.fasta")
    if len(v2) != 1 or len(v2[0]) != len(seqs[0]) or (v2[0]+v2[0]).find(seqs[0]) != 2176790:
        raise SystemExit("Final rotation verification failed")

    archive.mkdir(parents=True)
    evidence = cur / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / FASTA, cur / FASTA)
    (cur / "fasta.sha256").write_text(EXPECTED + "  " + FASTA + "\n")
    with (archive / "manifest.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["Archive", "Original_path", "Uncompressed_SHA256"])
        for path, name in sources.items():
            raw = (src / path).read_bytes()
            with gzip.GzipFile(filename=str(archive / name), mode="wb", mtime=0) as g:
                g.write(raw)
            assert gzip.decompress((archive / name).read_bytes()) == raw
            w.writerow([name, str(DIR / path), hashlib.sha256(raw).hexdigest()])

    paths = [
        "graph_analysis/repeat_comparison.paf",
        "mapping/repeat_edges_vs_candidate.paf",
        "comparison/unicycler_vs_hybracter.paf",
        "trial_junction/contig7_vs_candidate.paf",
        "mapping/ont_full_repeat_spanning.tsv",
        "mapping/ont_repeat_region_alignments.tsv",
        "interval_validation/allele_comparison.tsv",
        "comparative_repeat_analysis/repeat_hits.tsv",
        "mapping/illumina_candidate_v1_flagstat.txt",
        "mapping/illumina_repeat_depth_mapq0.tsv",
        "mapping/illumina_repeat_depth_mapq30.tsv",
        "kmer_validation/markers.tsv",
        "kmer_validation/marker_read_counts.tsv",
        "kmer_validation/homopolymer_markers.tsv",
        "kmer_validation/homopolymer_marker_counts.tsv",
        "sequence_validation/all_variants.tsv",
        "sequence_validation/illumina_variant_stats.txt",
        "checkm2_comparison/output/quality_report.tsv",
    ]
    for path in paths:
        source = src / path
        if not source.is_file():
            print("WARNING: missing evidence file:", path, file=sys.stderr)
            continue
        dest = evidence / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    for log in (src / "dnaapler_v2").glob("dnaapler_*.log"):
        shutil.copyfile(log, evidence / log.name)

    entry = dict(isolate_key=KEY, curated_fasta=str(CUR / FASTA),
                 approval_status="approved", approval_date="2027-01-01",
                 contig_count="1", total_bp="5128394",
                 sequence_content_sha256=content_hash(seqs),
                 provenance_document=str(CUR / "README.md"), limitations=LIMITATIONS)
    with registry.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows + [entry])
    subprocess.run([sys.executable, str(repo/"scripts/recommend_analysis_assemblies.py"),
                    "--root", str(repo)], check=True)
    with (repo/"analysis_assembly_recommendations.tsv").open(newline="") as f:
        selected = [r for r in csv.DictReader(f, delimiter="\t") if r["isolate_key"] == KEY]
    if len(selected)!=1 or selected[0]["analysis_recommendation_status"]!="approved_curated" or selected[0]["preferred_analysis_fasta"]!=str(CUR/FASTA):
        raise SystemExit("Analysis registry validation failed")
    # Record completed archival only after the registry validates.
    for path, before, after in [
        (repo / DIR.parent / "README.md",
         "final FASTA archival and registry handover pending",
         "final FASTA archived and registered as preferred analysis assembly"),
        (repo / CUR / "README.md",
         "Archive and registry selection require verification of the actual server FASTA.",
         "Exact server FASTA checksum verified; approved archive and analysis registry updated."),
        (repo / DIR / "README.md",
         "registry selection follows verified FASTA archival",
         "registry selection verified following FASTA archival"),
        (repo / "ncbi_submission_status.tsv",
         "verified server FASTA archival and registry integration pending",
         "server FASTA checksum verified, archived and registered as preferred analysis assembly"),
    ]:
        value = path.read_text()
        if value.count(before) != 1:
            raise SystemExit("Expected unique archival checkpoint missing: " + str(path))
        path.write_text(value.replace(before, after))
    print("Approved SI-20:", entry["sequence_content_sha256"])
    print("Archive and registry staged in worktree; inspect before committing.")

if __name__ == "__main__":
    main()
