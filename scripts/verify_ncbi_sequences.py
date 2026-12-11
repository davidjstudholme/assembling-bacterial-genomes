#!/usr/bin/env python3
"""Verify local/deposited FASTA equivalence for exact metadata candidates."""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from reconcile_strain_identifiers import read_rows
from assembly_exclusions import load_exclusions, run_key

COLUMNS = ["genbank_accession", "isolate_key", "run_directory", "sample_id",
           "assembly_fasta", "deposited_fasta", "verification_status",
           "local_contigs", "deposited_contigs", "local_bp", "deposited_bp",
           "local_content_sha256", "deposited_content_sha256"]
DNA = re.compile(rb"[ACGTRYSWKMBDHVN]+")
COMPLEMENT = bytes.maketrans(b"ACGTRYSWKMBDHVN", b"TGCAYRSWMKVHDBN")


def read_fasta(path):
    sequences = []
    parts = None
    with path.open("rb") as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith(b">"):
                if parts is not None:
                    if not parts:
                        raise ValueError(f"{path}: empty contig")
                    sequences.append(b"".join(parts))
                if not line[1:].strip():
                    raise ValueError(f"{path}: empty header")
                parts = []
            else:
                line = line.upper()
                if parts is None or not DNA.fullmatch(line):
                    raise ValueError(f"{path}: invalid DNA FASTA")
                parts.append(line)
    if not parts:
        raise ValueError(f"{path}: empty final contig or no sequences")
    sequences.append(b"".join(parts))
    return sequences


def reverse_complement(seq):
    return seq.translate(COMPLEMENT)[::-1]


def digest(seq):
    return hashlib.sha256(seq).hexdigest()


def content_hash(sequences):
    # Header/order-independent, but retains orientation and start coordinates.
    return digest("\n".join(sorted(digest(s) for s in sequences)).encode("ascii"))


def equivalent_rotation(a, b):
    return len(a) == len(b) and (b in a + a or reverse_complement(b) in a + a)


def rotation_match(a, b):
    # Exact equivalence modulo rotation is an equivalence relation.
    # Greedy matching therefore preserves multiplicity, including duplicates.
    remaining = list(b)
    for seq in a:
        for i, other in enumerate(remaining):
            if equivalent_rotation(seq, other):
                remaining.pop(i)
                break
        else:
            return False
    return not remaining


def classify(a, b):
    if Counter(a) == Counter(b):
        return "identical_sequence_multiset"
    if Counter(min(s, reverse_complement(s)) for s in a) == Counter(
            min(s, reverse_complement(s)) for s in b):
        return "equivalent_reverse_complement"
    if sorted(map(len, a)) != sorted(map(len, b)):
        return "different_contig_lengths"
    if rotation_match(a, b):
        # FASTA alone does not establish circularity. Do not claim
        # biological equivalence of linear sequences after rotation.
        return "rotation_equivalent_circularity_unverified"
    return "different_sequence_content"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", ["run_directory", "sample_id", "assembly_fasta"])
        exclusions = load_exclusions(root, runs)
        lookup = {run_key(r): r for r in runs}
        matches = read_rows(root / "ncbi_assembly_matches.tsv", [
            "genbank_accession", "isolate_key", "run_directory", "sample_id",
            "assembly_fasta", "assembly_status", "match_status", "method_agreement",
            "length_difference_bp", "contig_count_difference", "n50_difference_bp"])
        output = []
        for row in matches:
            if not (row["assembly_status"] == "current"
                    and row["match_status"] in {"unique_exact_metadata", "ambiguous_exact_metadata"}
                    and row["method_agreement"] == "yes"
                    and all(row[f] == "0" for f in ("length_difference_bp",
                            "contig_count_difference", "n50_difference_bp"))):
                continue
            key = run_key(row)
            if key in exclusions:
                raise ValueError(f"Stale match refers to invalidated run: {key}")
            if key not in lookup or lookup[key]["assembly_fasta"] != row["assembly_fasta"]:
                raise ValueError(f"Stale match: {key}")
            accession = row["genbank_accession"]
            if not re.fullmatch(r"GCA_\d+\.\d+", accession):
                raise ValueError(f"Invalid accession: {accession}")
            directory = root / "ncbi_sequence_verification/ncbi_dataset/data" / accession
            files = sorted(directory.glob("*_genomic.fna"))
            if len(files) != 1:
                raise ValueError(f"{accession}: expected exactly one downloaded genomic FASTA")
            local = root / row["assembly_fasta"]
            a, b = read_fasta(local), read_fasta(files[0])
            status = classify(a, b)
            output.append(dict(
                genbank_accession=accession, isolate_key=row["isolate_key"],
                run_directory=row["run_directory"], sample_id=row["sample_id"],
                assembly_fasta=row["assembly_fasta"],
                deposited_fasta=files[0].relative_to(root).as_posix(),
                verification_status=status, local_contigs=len(a), deposited_contigs=len(b),
                local_bp=sum(map(len, a)), deposited_bp=sum(map(len, b)),
                local_content_sha256=content_hash(a), deposited_content_sha256=content_hash(b)))
            print(f"{accession}\t{row['isolate_key']}\t{status}", flush=True)
        if not output:
            raise ValueError("No eligible exact metadata candidates")
        path = root / "ncbi_sequence_verification.tsv"
        temp = path.with_suffix(".tsv.tmp")
        with temp.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(output)
        temp.replace(path)
        print(f"Wrote {len(output)} comparisons for {len({r['genbank_accession'] for r in output})} accessions")
        for status, count in sorted(Counter(r["verification_status"] for r in output).items()):
            print(f"{status}\t{count}")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
