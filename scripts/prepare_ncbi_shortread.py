#!/usr/bin/env python3
"""Prepare the four Dec-2026 Illumina-only rescue assemblies, NOT submit them.

Run from repository root after CheckM2, GTDB-Tk ani_rep and SeqKit read stats:
  python3 scripts/prepare_ncbi_shortread.py --qc ~/ncbi-dec26-shortread-qc \
      --out ~/ncbi-dec26-shortread-prepared

All output lives outside the repository. NCPPB 1106 is labelled identity-review
until compared with the already sequenced equivalent strain ICMP 2844.
The archives are candidates for manual review and foreign-contamination screening,
not proof of NCBI acceptance.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import tarfile
import tempfile

# Explicit allowlist, verified against December 22/23 BioSample registrations.
SAMPLES = {
    "NCPPB_1106": ("ncppb-dec-26", "PRJNA1437286", "SAMN66395161",
                   "Pseudomonas syringae pv. tomato", "NCPPB 1106",
                   "identity-review", "s__Aquipseudomonas avellanae"),
    "HA14_1": ("xcc-murray-dec-26", "PRJNA1582795", "SAMN66375277",
               "Xanthomonas campestris pv. campestris", "HA14 (1)",
               "immediate", "s__Xanthomonas campestris"),
    "HA14_2": ("xcc-murray-dec-26", "PRJNA1582795", "SAMN66375278",
               "Xanthomonas campestris pv. campestris", "HA14 (2)",
               "immediate", "s__Xanthomonas campestris"),
    "LPO1_4": ("xcc-murray-dec-26", "PRJNA1582795", "SAMN66375279",
               "Xanthomonas campestris pv. campestris", "LP01 (4)",
               "immediate", "s__Xanthomonas campestris"),
}
MIN_LENGTH = 201  # Conservative reading of NCBI WGS guidance: >200 nt.
INFO = ["biosample_accession", "filename", "assembly_method",
        "assembly_method_version", "genome_coverage", "sequencing_technology"]
COMP = str.maketrans("ACGT", "TGCA")


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def unique_index(items, field):
    result = {}
    for item in items:
        key = item[field]
        if key in result:
            raise ValueError(f"Duplicate {field}: {key}")
        result[key] = item
    return result


def table(path, fields, data):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def fasta(path):
    header = None
    seq = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(seq).upper()
                header = line[1:].strip()
                seq = []
            else:
                if header is None:
                    raise ValueError(f"Sequence before first header: {path}")
                seq.append(line)
        if header is not None:
            yield header, "".join(seq).upper()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def prepare(root, qc, dest):
    plan = unique_index(
        [r for r in rows(root / "short-read-first/assembly_plan.tsv")
         if r["sample"] in SAMPLES], "sample")
    checkm = unique_index(rows(qc / "checkm2/quality_report.tsv"), "Name")
    ani = unique_index(rows(qc / "gtdbtk-ani/gtdbtk.ani_closest.tsv"), "user_genome")
    reads = unique_index(rows(qc / "input-read-stats.tsv"), "file")
    audit, contigs, batches = [], [], {}
    archives = dest / "archives"
    archives.mkdir()

    for sample, (project, bp, bs, organism, strain, release, taxonomy) in SAMPLES.items():
        src = root / project / "unicycler-short-reads" / sample / "assembly.fasta"
        require(src.read_bytes() == (qc / "input" / f"{sample}.fna").read_bytes(),
                f"{sample}: source assembly differs from QC input")
        p, c, a = plan[sample], checkm[sample], ani[sample]
        require(p["project"] == project and p["r1_status"] == p["r2_status"] == "found",
                f"{sample}: incorrect plan mapping")
        require(float(c["Completeness"]) >= 95 and float(c["Contamination"]) <= 5,
                f"{sample}: CheckM2 outside review thresholds")
        require(a["reference_taxonomy"].split(";")[-1] == taxonomy and
                a["satisfies_gtdb_circumscription_criteria"].lower() == "true",
                f"{sample}: unexpected GTDB result")
        r1, r2 = reads[p["r1_path"]], reads[p["r2_path"]]
        require(r1["format"] == r2["format"] == "FASTQ" and
                r1["num_seqs"] == r2["num_seqs"] and int(r1["num_seqs"]) > 0,
                f"{sample}: invalid paired read statistics")
        require(Path(p["r1_path"]).name == p["r1_filename"] and
                Path(p["r2_path"]).name == p["r2_filename"],
                f"{sample}: inconsistent read filenames")
        read_bp = int(r1["sum_len"]) + int(r2["sum_len"])

        records = list(fasta(src))
        raw_bp = sum(len(s) for _, s in records)
        require(raw_bp == int(c["Genome_Size"]) and len(records) == int(c["Total_Contigs"]),
                f"{sample}: assembly statistics differ from CheckM2")
        seen_ids, seen_sequences, kept = set(), set(), []
        for header, sequence in records:
            require(bool(header) and bool(sequence), f"{sample}: empty FASTA record")
            orig_id = header.split()[0]
            require(orig_id not in seen_ids, f"{sample}: duplicate original SeqID")
            seen_ids.add(orig_id)
            require(set(sequence) <= set("ACGT"), f"{sample}: ambiguous or invalid bases")
            digest = hashlib.sha256(sequence.encode()).hexdigest()
            new_id = ""
            if len(sequence) >= MIN_LENGTH:
                canonical = min(sequence, sequence.translate(COMP)[::-1])
                require(canonical not in seen_sequences,
                        f"{sample}: exact/reverse-complement duplicate retained contig")
                seen_sequences.add(canonical)
                new_id = f"contig{len(kept)+1:05d}"
                kept.append((new_id, sequence))
            contigs.append(dict(sample=sample, original_header=header,
                                seqid=new_id, length_bp=len(sequence), sha256=digest,
                                action="retained" if new_id else "omit_length_le_200"))

        new_bp = sum(len(s) for _, s in kept)
        require(new_bp > 0 and new_bp >= 0.99 * raw_bp,
                f"{sample}: length filter removes more than 1% of assembly")
        batch = f"{project}_{bp}_WGS_{release}"
        folder = dest / batch
        folder.mkdir(exist_ok=True)
        filename = f"{project}_{sample}_shortread.fsa"
        path = folder / filename
        with path.open("w") as f:
            for seqid, sequence in kept:
                f.write(f">{seqid} [organism={organism}] [strain={strain}]\n")
                f.write("\n".join(sequence[i:i+80] for i in range(0, len(sequence), 80)) + "\n")
        reread = [(h.split()[0], s) for h, s in fasta(path)]
        require(reread == kept, f"{sample}: output sequence verification failed")

        cov = read_bp / new_bp
        info = dict(biosample_accession=bs, filename=filename,
                    assembly_method="Unicycler", assembly_method_version="0.5.1",
                    genome_coverage=f"{round(cov)}x",
                    sequencing_technology="Illumina NovaSeq X")
        batches.setdefault(batch, []).append(info)
        audit.append(dict(sample=sample, bioproject=bp, biosample=bs,
                          review_status=release, raw_contigs=len(records), raw_bp=raw_bp,
                          retained_contigs=len(kept), retained_bp=new_bp,
                          omitted_contigs=len(records)-len(kept), omitted_bp=raw_bp-new_bp,
                          input_read_bp=read_bp, nominal_coverage_x=f"{cov:.2f}",
                          completeness=c["Completeness"], contamination=c["Contamination"],
                          gtdb_taxonomy=taxonomy, ani=a["skani_ani"], af=a["skani_af"],
                          output_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))

    table(dest / "assembly_audit.tsv", list(audit[0]), audit)
    table(dest / "contig_audit.tsv", list(contigs[0]), contigs)
    for batch, info in batches.items():
        folder = dest / batch
        table(folder / "genome-info-completed.tsv", INFO, info)
        shutil.copyfile(folder / "genome-info-completed.tsv",
                        archives / f"{batch}_genome-info.tsv")
        archive = archives / f"{batch}.tar.gz"
        names = [r["filename"] for r in info]
        with tarfile.open(archive, "w:gz") as t:
            for name in names:
                t.add(folder / name, arcname=name)
        with tarfile.open(archive, "r:gz") as t:
            require(t.getnames() == names, f"{batch}: archive membership mismatch")
            for member in t.getmembers():
                require(t.extractfile(member).read() == (folder / member.name).read_bytes(),
                        f"{batch}: archive bytes differ")
    return audit


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--qc", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    root, qc, out = Path.cwd().resolve(), args.qc.resolve(), args.out.resolve()
    require(out != root and root not in out.parents, "Choose output outside repository")
    require(not out.exists(), "Output directory already exists; choose a fresh path")
    out.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".shortread-", dir=out.parent))
    try:
        audit = prepare(root, qc, staging)
        staging.rename(out)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    for r in audit:
        print(f"{r['sample']}: retained {r['retained_contigs']} contigs, "
              f"{r['retained_bp']} bp; omitted {r['omitted_contigs']} contigs, "
              f"{r['omitted_bp']} bp; {r['nominal_coverage_x']}x; {r['review_status']}")
    print(f"Review: {out/'assembly_audit.tsv'}")
    print(f"Candidate uploads: {out/'archives'}")
    print("NCPPB 1106: review identity against ICMP 2844 before upload.")
    print("All: verify contamination screening and existing submissions before upload.")


if __name__ == "__main__":
    main()
