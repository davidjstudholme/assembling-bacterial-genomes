#!/usr/bin/env python3
"""Complete December 2026 genome-info drafts using Hybracter processed-read SeqKit counts."""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PROJECTS = {"ncppb-dec-26", "si-dec-2026", "xcc-murray-dec-26"}
FIELDS = ["biosample_accession", "filename", "assembly_method", "assembly_method_version",
          "genome_coverage", "sequencing_technology"]
METRICS = ["project", "sample", "biosample", "filename", "assembly_bp",
           "ont_bp", "illumina_r1_bp", "illumina_r2_bp", "ont_coverage",
           "illumina_coverage", "combined_coverage", "reported_coverage",
           "ont_stats", "r1_stats", "r2_stats"]


def read_tsv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(path, fields, data):
    with path.open("x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def read_stats(path, suffix):
    records = read_tsv(path)
    if len(records) != 1:
        raise ValueError(f"expected one SeqKit stats row in {path}")
    r = records[0]
    if not r["file"].endswith(suffix) or r["format"] != "FASTQ" or r["type"] != "DNA":
        raise ValueError(f"unexpected read input in {path}")
    bases, reads = int(r["sum_len"]), int(r["num_seqs"])
    if bases <= 0 or reads <= 0:
        raise ValueError(f"empty reads in {path}")
    return bases, reads


def coverage(root, row):
    project, sample = row["project"], row["sample"]
    if project not in PROJECTS or not sample or any(c in sample for c in "/\\"):
        raise ValueError("unexpected project/sample identifier")
    directory = root / project / "hybracter-hybrid/processing/qc/seqkit"
    paths = [directory / f"{sample}_{tag}.txt" for tag in ("long", "r1", "r2")]
    suffixes = [f"/{sample}_filt_trim.fastq.gz", f"/{sample}_1.fastq.gz",
                f"/{sample}_2.fastq.gz"]
    (ont, _), (r1, n1), (r2, n2) = [read_stats(p, s) for p, s in zip(paths, suffixes)]
    if n1 != n2:
        raise ValueError("Illumina mate counts differ")
    bp = int(row["output_bp"])
    if bp <= 0:
        raise ValueError("non-positive prepared genome length")
    c_ont = Decimal(ont) / bp
    c_illumina = Decimal(r1+r2) / bp
    combined = c_ont+c_illumina
    reported = str(combined.quantize(Decimal("1"), rounding=ROUND_HALF_UP)) + "x"
    return dict(project=project, sample=sample, biosample=row["biosample"],
                filename=Path(row["output_path"]).name, assembly_bp=bp,
                ont_bp=ont, illumina_r1_bp=r1, illumina_r2_bp=r2,
                ont_coverage=f"{c_ont:.2f}", illumina_coverage=f"{c_illumina:.2f}",
                combined_coverage=f"{combined:.2f}", reported_coverage=reported,
                **dict(zip(("ont_stats","r1_stats","r2_stats"),
                            (str(p.relative_to(root)) for p in paths))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--prepared", type=Path, required=True)
    a = p.parse_args()
    root, prepared = a.root.resolve(), a.prepared.resolve()
    if prepared == root or root in prepared.parents:
        p.error("prepared directory must be outside repository")
    audit = read_tsv(prepared / "assembly_audit.tsv")
    records = {}
    for row in audit:
        if row["status"] != "PREPARED":
            continue
        key = row["biosample"], Path(row["output_path"]).name
        if key in records:
            raise ValueError(f"duplicate prepared audit key: {key}")
        records[key] = row
    tables, metrics, seen = {}, [], set()
    for draft in sorted(prepared.rglob("genome-info-draft.tsv")):
        data = read_tsv(draft)
        if not data or set(data[0]) != set(FIELDS):
            raise ValueError(f"unexpected draft schema: {draft}")
        output = draft.with_name("genome-info-completed.tsv")
        tables[output] = data
        if {r["filename"] for r in data} != {f.name for f in draft.parent.glob("*.fsa")}:
            raise ValueError(f"draft filenames do not match batch FASTAs: {draft}")
        for d in data:
            key = d["biosample_accession"], d["filename"]
            if key in seen or key not in records:
                raise ValueError(f"unexpected or duplicate draft row: {key}")
            seen.add(key)
            row = records[key]
            fsa = (prepared / row["output_path"]).resolve()
            if fsa != (draft.parent / d["filename"]).resolve() or prepared not in fsa.parents:
                raise ValueError(f"audit and draft path mismatch: {key}")
            if hashlib.sha256(fsa.read_bytes()).hexdigest() != row["fasta_sha256"]:
                raise ValueError(f"prepared FASTA checksum mismatch: {key}")
            if d["assembly_method"] != "Hybracter" or d["assembly_method_version"] != "0.12.0":
                raise ValueError(f"unexpected method/version: {key}")
            m = coverage(root, row)
            d["genome_coverage"] = m["reported_coverage"]
            d["sequencing_technology"] = "Illumina NovaSeq X; Oxford Nanopore"
            metrics.append(m)
    if not records or seen != set(records):
        raise ValueError("draft rows do not cover all PREPARED audit rows")
    provenance = prepared / "genome-coverage-provenance.tsv"
    for dest in [*tables, provenance]:
        if dest.exists():
            raise FileExistsError(f"refusing to overwrite {dest}")
    # Do not write any outputs until all inputs have passed.
    for dest, data in tables.items():
        write_tsv(dest, FIELDS, data)
        print(f"{dest}: {len(data)} genomes")
    write_tsv(provenance, METRICS, metrics)
    print(f"Completed {len(metrics)} genomes; evidence: {provenance}")


if __name__ == "__main__":
    main()
