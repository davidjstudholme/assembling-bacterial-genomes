#!/usr/bin/env python3
"""Compare deposited assembly metadata with eligible local assembly runs."""
import argparse
import csv
import sys
import re
from collections import Counter
from pathlib import Path

from reconcile_strain_identifiers import canonical, read_rows, reconcile
from assembly_exclusions import load_exclusions, eligible_records

COLUMNS = [
    "genbank_accession", "assembly_status", "biosample", "isolate_key",
    "match_status", "candidate_count", "exact_count", "run_directory",
    "sample_id", "assembly_fasta", "local_bioproject", "reported_bioproject",
    "project_agreement", "local_method", "ncbi_method", "length_difference_bp",
    "contig_count_difference", "n50_difference_bp", "method_agreement",
]


def difference(local, remote):
    if not local or not remote:
        return ""
    return int(local) - int(remote)


def compare(runs, aliases, deposited, exclusions):
    groups = reconcile(eligible_records(runs, exclusions), aliases)
    output = []
    for record in sorted(deposited, key=lambda r: r["genbank_accession"]):
        ids = {canonical(record.get(field, "").strip())
               for field in ("organism_strain", "biosample_strain", "biosample_isolate")}
        ids.discard(None)
        key = next(iter(ids)) if len(ids) == 1 else ""
        candidates = [r for r, _ in groups.get(key, []) if r["assembly_fasta"]]
        rows = []
        for run in candidates:
            diffs = [
                difference(run[local], record[remote])
                for local, remote in (
                    ("assembly_length_bp", "total_sequence_length"),
                    ("contig_count", "number_of_contigs"),
                    ("n50_bp", "contig_n50"),
                )
            ]
            method = bool(re.match(re.escape(run["assembly_method"]) + r"(?:\s|$)",
                                   record["assembly_method"], re.I))
            project = ("yes" if run["bioproject"] == record["reported_bioproject"]
                       else "no") if run["bioproject"] and record["reported_bioproject"] else "unknown"
            rows.append(dict(run_directory=run["run_directory"], sample_id=run["sample_id"],
                             assembly_fasta=run["assembly_fasta"], local_bioproject=run["bioproject"],
                             project_agreement=project, local_method=run["assembly_method"],
                             length_difference_bp=diffs[0], contig_count_difference=diffs[1],
                             n50_difference_bp=diffs[2], method_agreement="yes" if method else "no"))
        exact = [r for r in rows if r["method_agreement"] == "yes"
                 and all(r[f] == 0 for f in ("length_difference_bp",
                                            "contig_count_difference", "n50_difference_bp"))]
        status = ("conflicting_strain_identifiers" if len(ids) > 1 else
                  "unrecognised_strain_identifier" if not key else
                  "no_local_candidate" if not rows else
                  "unique_exact_metadata" if len(exact) == 1 else
                  "ambiguous_exact_metadata" if exact else "no_exact_metadata")
        # Keep every candidate comparison, even those not matching exactly.
        for row in rows or [{}]:
            output.append(dict(genbank_accession=record["genbank_accession"],
                               assembly_status=record["assembly_status"],
                               biosample=record["biosample"], isolate_key=key,
                               match_status=status, candidate_count=len(rows),
                               exact_count=len(exact), reported_bioproject=record["reported_bioproject"],
                               ncbi_method=record["assembly_method"], **row))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", [
            "project_directory", "sample_id", "run_directory", "assembly_fasta",
            "bioproject", "assembly_method", "assembly_length_bp", "contig_count", "n50_bp"])
        aliases = read_rows(root / "strain_aliases.tsv", [
            "project_directory", "sample_id", "proposed_isolate_id", "status", "note"])
        deposited = read_rows(root / "ncbi_assemblies.tsv", [
            "genbank_accession", "assembly_status", "biosample", "organism_strain",
            "biosample_strain", "biosample_isolate", "reported_bioproject",
            "assembly_method", "total_sequence_length", "number_of_contigs", "contig_n50"])
        if not deposited or len({r["genbank_accession"] for r in deposited}) != len(deposited):
            raise ValueError("Empty or duplicate accession inventory")
        rows = compare(runs, aliases, deposited, load_exclusions(root, runs))
        path = root / "ncbi_assembly_matches.tsv"
        temp = path.with_suffix(".tsv.tmp")
        with temp.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temp.replace(path)
        counts = Counter((status, match) for status, match in
                         {r["genbank_accession"]: (r["assembly_status"], r["match_status"])
                          for r in rows}.values())
        print(f"Wrote {len(rows)} comparison records for {len(deposited)} accessions")
        for (status, match), count in sorted(counts.items()):
            print(f"{status}\t{match}\t{count}")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
