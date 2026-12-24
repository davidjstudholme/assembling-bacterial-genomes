#!/usr/bin/env python3
"""Prepare the seven Slovenian Dec-2026 Illumina-only rescue assemblies, NOT submit them.

Run from the repository root after the recorded raw and filtered QC runs and
SeqKit input read stats. Output is staged atomically outside the repository.
The archive is a submission candidate pending foreign-contamination screening
and verification of prior submissions and release date.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import tarfile
import tempfile

# BioSample mappings from ncbi_biosample_registrations_2026-12-22.tsv;
# facility read labels cross-checked against slovenian-rescue-run.log.
PROJECT = "si-dec-2026"
BIOPROJECT = "PRJNA1582809"
RELEASE = "2027-12-23"
ORGANISM = "Xanthomonas campestris pv. campestris"
TAXONOMY = "s__Xanthomonas campestris"
SAMPLES = {
    "3": ("SAMN66383383", "21-1120-1", "S602"),
    "5": ("SAMN66383385", "22-0901-1", "S603"),
    "6": ("SAMN66383386", "CZ01/20-1", "S604"),
    "8": ("SAMN66383387", "CZ03/20-1", "S605"),
    "30": ("SAMN66383408", "M03/19-1", "S626"),
    "31": ("SAMN66383409", "KIS-72-3/21", "S627"),
    "32": ("SAMN66383410", "M04/19-1", "S628"),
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


def prepare(root, read_stats, reads_dir, dest):
    qc = root / "short-read-first"
    biosamples = unique_index(
        [r for r in rows(root / "ncbi_biosample_registrations_2026-12-22.tsv")
         if r["bioproject_accession"] == BIOPROJECT], "sample_name")
    checkm = unique_index(rows(qc / "slovenian-checkm2-validated/quality_report.tsv"), "Name")
    filtered_checkm = unique_index(rows(qc / "slovenian-filtered-checkm2/quality_report.tsv"), "Name")
    ani = unique_index(rows(qc / "slovenian-gtdbtk/gtdbtk.ani_closest.tsv"), "user_genome")
    reads = unique_index(rows(read_stats), "file")
    audit, contigs, batches = [], [], {}
    archives = dest / "archives"
    archives.mkdir()

    for sample, (bs, strain, library) in SAMPLES.items():
        project, bp, organism, release, taxonomy = PROJECT, BIOPROJECT, ORGANISM, RELEASE, TAXONOMY
        sid = f"S{sample}"
        src = root / project / "unicycler-short-reads" / sample / "assembly.fasta"
        filtered = qc / "slovenian-filtered" / f"{sid}.fasta"
        b = biosamples[f"SI-{sample}"]
        require(b["biosample_accession"] == bs and b["isolate_or_strain"] == strain
                and b["organism"] == organism
                and b["local_sample_candidate"] == sample,
                f"{sample}: BioSample mapping mismatch")
        c, fc, a = checkm[sid], filtered_checkm[sid], ani[sid]
        for report in (c, fc):
            require(float(report["Completeness"]) >= 95
                    and float(report["Contamination"]) <= 5,
                    f"{sample}: CheckM2 outside review thresholds")
        require(a["reference_taxonomy"].split(";")[-1] == taxonomy and
                a["satisfies_gtdb_circumscription_criteria"].lower() == "true",
                f"{sample}: unexpected GTDB result")
        rpaths = [reads_dir / f"12388_Sl_{sample}_{library}_R{i}_001.fastq.gz"
                  for i in (1, 2)]
        require(all(p.is_file() for p in rpaths), f"{sample}: missing input FASTQ")
        r1, r2 = (reads[str(p)] for p in rpaths)
        require(r1["format"] == r2["format"] == "FASTQ" and
                r1["num_seqs"] == r2["num_seqs"] and int(r1["num_seqs"]) > 0,
                f"{sample}: invalid paired read statistics")
        read_bp = int(r1["sum_len"]) + int(r2["sum_len"])
        require(read_bp > 0, f"{sample}: empty read data")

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
        expected_filtered = [(h, seq) for h, seq in records if len(seq) >= 200]
        require(list(fasta(filtered)) == expected_filtered,
                f"{sample}: filtered FASTA differs from raw length-filtered source")
        require(new_bp == int(fc["Genome_Size"]) and len(kept) == int(fc["Total_Contigs"]),
                f"{sample}: submitted contig counts or length differ from filtered CheckM2")
        require([seq for _, seq in expected_filtered] == [seq for _, seq in kept],
                f"{sample}: a 200 bp contig would make final output differ from QC; review")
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
                          release_date=release, review_status="pending_FCS_and_submission_review", raw_contigs=len(records), raw_bp=raw_bp,
                          retained_contigs=len(kept), retained_bp=new_bp,
                          omitted_contigs=len(records)-len(kept), omitted_bp=raw_bp-new_bp,
                          input_read_bp=read_bp, nominal_coverage_x=f"{cov:.2f}",
                          completeness=fc["Completeness"], contamination=fc["Contamination"],
                          raw_completeness=c["Completeness"], raw_contamination=c["Contamination"],
                          read1=str(rpaths[0]), read2=str(rpaths[1]),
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
    p.add_argument("--read-stats", type=Path, required=True)
    p.add_argument("--reads-dir", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    root, out = Path.cwd().resolve(), args.out.resolve()
    require(out != root and root not in out.parents, "Choose output outside repository")
    require(not out.exists(), "Output directory already exists; choose a fresh path")
    out.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".shortread-", dir=out.parent))
    try:
        audit = prepare(root, args.read_stats.resolve(), args.reads_dir.resolve(), staging)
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
    print("SI-20 is excluded from this seven-isolate batch pending separate review.")
    print("All: verify contamination screening and existing submissions before upload.")


if __name__ == "__main__":
    main()
