#!/usr/bin/env python3
"""Compare assembly, preparation, recovered submission and public FASTA versions.

Exact sequence multiset comparisons only; no inference of the cause of changes.
Does not change recommendations or the existing NCBI verification report.
"""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from reconcile_strain_identifiers import canonical, read_rows, reconcile
from verify_ncbi_sequences import read_fasta, digest, content_hash
from assembly_exclusions import load_exclusions, run_key


def compare(a, b):
    shared = a & b
    left = a - b
    right = b - a
    if not left and not right:
        status = "identical_sequence_multiset"
    elif not right:
        status = "right_exact_subset"
    elif not left:
        status = "left_exact_subset"
    elif shared:
        status = "partial_exact_match"
    else:
        status = "no_exact_contig_match"
    return status, shared, left, right


def stats(c):
    return sum(c.values()), sum(k[1] * n for k, n in c.items())


def self_test():
    a = Counter({("a", 10): 2, ("b", 20): 1})
    b = Counter({("a", 10): 1})
    assert compare(a, a)[0] == "identical_sequence_multiset"
    assert compare(a, b)[0] == "right_exact_subset"
    assert compare(b, a)[0] == "left_exact_subset"
    assert stats(compare(a, b)[2]) == (2, 30)
    assert compare(a, Counter({("a", 10): 3}))[0] == "partial_exact_match"
    assert compare(a, Counter({("c", 30): 1}))[0] == "no_exact_contig_match"
    print("Comparison self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--missing-accessions", action="store_true",
                        help="Print missing current candidate accessions, one per line")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    root = args.root.resolve()
    runs = read_rows(root / "assembly_runs.tsv",
                     ["project_directory", "sample_id", "run_directory", "assembly_fasta"])
    aliases = read_rows(root / "strain_aliases.tsv",
                        ["project_directory", "sample_id", "proposed_isolate_id", "status", "note"])
    groups = reconcile(runs, aliases)
    exclusions = load_exclusions(root, runs)
    recs = read_rows(root / "assembly_recommendations.tsv",
                     ["isolate_key", "preferred_fasta", "recommendation_status"])
    preferred = {r["isolate_key"]: r["preferred_fasta"] for r in recs}
    matches = read_rows(root / "ncbi_assembly_matches.tsv",
                        ["isolate_key", "genbank_accession", "assembly_status",
                         "assembly_fasta", "run_directory", "sample_id", "project_agreement"])
    public = defaultdict(dict)
    project_agreement = defaultdict(set)
    for m in matches:
        key, accession = m["isolate_key"], m["genbank_accession"]
        if m["assembly_status"] != "current" or key not in groups or not m["assembly_fasta"]:
            continue
        if run_key(m) in exclusions:
            raise ValueError("Stale match references excluded assembly: " + str(run_key(m)))
        if not re.fullmatch(r"GCA_\d+\.\d+", accession):
            raise ValueError("Invalid accession: " + accession)
        files = sorted((root / "ncbi_sequence_verification/ncbi_dataset/data" / accession)
                       .glob("*_genomic.fna"))
        if len(files) > 1:
            raise ValueError("Multiple public FASTAs for " + accession)
        public[key][accession] = files[0] if files else None
        project_agreement[key, accession].add(m["project_agreement"])
    missing = sorted({acc for items in public.values() for acc, p in items.items() if p is None})
    if args.missing_accessions:
        print("\n".join(missing), end="\n" if missing else "")
        return
    if missing:
        raise ValueError(f"{len(missing)} missing public FASTAs; run --missing-accessions first")

    @lru_cache(maxsize=None)
    def fingerprint(path):
        seqs = read_fasta(path)
        counts = Counter((digest(s), len(s)) for s in seqs)
        return counts, content_hash(seqs)

    portal = defaultdict(list)
    manifest = read_rows(root / "submitted-assemblies/submission_manifest.tsv",
                         ["isolate_key", "original_filename", "contig_count", "total_bp",
                          "sequence_content_sha256", "file_sha256"])
    for row in manifest:
        name = row["original_filename"]
        if Path(name).name != name or row["isolate_key"] not in groups:
            raise ValueError("Invalid submission manifest entry: " + name)
        path = root / "submitted-assemblies" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["file_sha256"]:
            raise ValueError("Submission file SHA-256 mismatch: " + name)
        c, h = fingerprint(path)
        if h != row["sequence_content_sha256"] or stats(c) != (
                int(row["contig_count"]), int(row["total_bp"])):
            raise ValueError("Submission content manifest mismatch: " + name)
        portal[row["isolate_key"]].append(path)

    prep = defaultdict(list)
    for path in sorted((root / "for-submission").glob("*.fasta")):
        if path.is_symlink() or not path.is_file():
            continue
        match = re.fullmatch(r"reformatted\.((?:NCPPB|WHRI)[_ -]?\d+[A-Za-z]?)_final\.fasta",
                             path.name, re.I)
        key = canonical(match.group(1)) if match else None
        if key in groups:
            prep[key].append(path)
        else:
            print("WARNING: unmapped preparation file: " + path.name, file=sys.stderr)

    columns = ["isolate_key", "left_source", "right_source", "left_fasta", "right_fasta",
               "left_is_preferred", "right_is_preferred", "genbank_accession",
               "candidate_project_agreement", "relationship", "left_contigs", "left_bp",
               "right_contigs", "right_bp", "shared_contigs", "shared_bp",
               "left_only_contigs", "left_only_bp", "right_only_contigs", "right_only_bp",
               "left_content_sha256", "right_content_sha256"]
    output = []
    for key in sorted(groups):
        sources = []
        for run, _ in groups[key]:
            if run_key(run) not in exclusions and run["assembly_fasta"]:
                sources.append(("assembler", root / run["assembly_fasta"], ""))
        sources += [("preparation", p, "") for p in prep[key]]
        sources += [("portal_submission", p, "") for p in portal[key]]
        sources += [("public_ncbi", p, acc) for acc, p in sorted(public[key].items())]
        for i, (lt, lp, la) in enumerate(sources):
            for rt, rp, ra in sources[i+1:]:
                if lt == rt:
                    continue
                a, ah = fingerprint(lp)
                b, bh = fingerprint(rp)
                status, shared, left, right = compare(a, b)
                lrel, rrel = lp.relative_to(root).as_posix(), rp.relative_to(root).as_posix()
                acc = ra or la
                agreement = ";".join(sorted(project_agreement[key, acc])) if acc else ""
                values = [key, lt, rt, lrel, rrel, str(lrel == preferred[key]).lower(),
                          str(rrel == preferred[key]).lower(), acc, agreement, status,
                          *stats(a), *stats(b), *stats(shared), *stats(left), *stats(right), ah, bh]
                output.append(dict(zip(columns, values)))
    dest = root / "assembly_submission_comparisons.tsv"
    temp = dest.with_suffix(".tsv.tmp")
    with temp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    temp.replace(dest)
    print(f"Wrote {len(output)} comparisons to {dest.name}")
    for pair, count in sorted(Counter((r["left_source"], r["right_source"], r["relationship"])
                                      for r in output).items()):
        print(*pair, count, sep="\t")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as exc:
        sys.exit("ERROR: " + str(exc))
