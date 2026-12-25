#!/usr/bin/env python3
"""Measure net sequence differences from Medaka round 2 to final Pypolca.

Uses exact sequence matching for unchanged, same-named contigs first, then
minimap2 PAF with cs tags for the remaining contigs. Counts SNPs and indels
only when all remaining contigs match uniquely and in full length; permits
contig reordering and reverse complements.

Split/partial alignments, circular rotations, duplicated/extra contigs and
other complex relationships are explicitly marked review, not zero.
This deliberately conservative first-pass analysis does not measure the
accuracy of the edits, or stage-specific edits and reversions.

Run from repository root (genome-alignment environment):
  python3 scripts/measure_net_illumina_polishing.py --sample NCPPB_2436
  python3 scripts/measure_net_illumina_polishing.py

Output is intentionally written to the ignored local-reports directory.
"""
import argparse
import csv
import re
import subprocess
import tempfile
from pathlib import Path

CS_TOKEN = re.compile(
    r":[0-9]+|\*[a-z][a-z]|\+[a-z]+|-[a-z]+|"
    r"~[a-z]{2}[0-9]+[a-z]{2}|=[a-z]+", re.I
)
FIELDS = [
    "project", "sample", "status", "pre_bp", "post_bp", "pre_contigs", "post_contigs", "exact_unchanged_contigs", "alignment_count",
    "substitutions", "insertions", "inserted_bases", "deletions",
    "deleted_bases", "net_variant_events", "changed_bases",
    "net_length_change_bp", "changed_bases_per_mb", "note"
]


def count_fasta_records(path):
    n = 0
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                n += 1
    return n


def read_fasta(path):
    """Return a unique-name FASTA dictionary (contigs are small enough to retain)."""
    records = {}
    name = None
    seq = []
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if name is not None:
                    records[name] = "".join(seq).upper()
                name = line[1:].split()[0]
                if not name or name in records:
                    raise ValueError("duplicate_or_empty_fasta_record_name")
                seq = []
            elif name is None:
                if line.strip():
                    raise ValueError("sequence_before_header")
            else:
                seq.append(line.strip())
    if name is not None:
        records[name] = "".join(seq).upper()
    if not records:
        raise ValueError("empty_fasta")
    return records


def write_fasta(records, path):
    with path.open("w") as file:
        for name, seq in records.items():
            file.write(f">{name}\n{seq}\n")


def measure(pre, post, threads):
    pre_records = read_fasta(pre)
    post_records = read_fasta(post)
    pre_contigs = len(pre_records)
    post_contigs = len(post_records)
    total_pre_bp = sum(map(len, pre_records.values()))
    total_post_bp = sum(map(len, post_records.values()))

    # Identical named contigs have zero net edits, even when repeats cause
    # minimap2 to report another genomic location instead of their own.
    # Remove these ONLY after exact sequence verification.
    identical = {
        name for name in pre_records.keys() & post_records.keys()
        if pre_records[name] == post_records[name]
    }
    remaining_pre = {k: v for k, v in pre_records.items() if k not in identical}
    remaining_post = {k: v for k, v in post_records.items() if k not in identical}

    if len(remaining_pre) != len(remaining_post):
        raise ValueError(
            f"unmatched_contig_counts_after_exact_matching_"
            f"pre_{len(remaining_pre)}_post_{len(remaining_post)}"
        )
    if not remaining_pre:
        records = []
    else:
        with tempfile.TemporaryDirectory(prefix="net_polishing_") as tmp:
            ref = Path(tmp) / "medaka2.fasta"
            qry = Path(tmp) / "pypolca.fasta"
            write_fasta(remaining_pre, ref)
            write_fasta(remaining_post, qry)
            p = subprocess.run(
                ["minimap2", "-x", "asm5", "-c", "--cs=short",
                 "--secondary=no", "-t", str(threads), str(ref), str(qry)],
                check=True, capture_output=True, text=True
            )
        records = [line.split("\t") for line in p.stdout.splitlines() if line]

    if len(records) != len(remaining_pre):
        raise ValueError(
            f"expected_one_to_one_remaining_contigs_"
            f"pre_{len(remaining_pre)}_post_{len(remaining_post)}"
            f"_alignments_{len(records)}"
        )

    totals = dict(
        substitutions=0, insertions=0, inserted_bases=0,
        deletions=0, deleted_bases=0
    )
    seen_queries = set()
    seen_targets = set()
    ref_bp = query_bp = 0
    for f in records:
        if len(f) < 12:
            raise ValueError("invalid_paf_record")
        qname, tname = f[0], f[5]
        if qname in seen_queries or tname in seen_targets:
            raise ValueError("duplicate_contig_mapping")
        seen_queries.add(qname)
        seen_targets.add(tname)
        qlen, qs, qe = map(int, f[1:4])
        tlen, ts, te = map(int, f[6:9])
        if f[4] not in ("+", "-"):
            raise ValueError("invalid_strand")
        if (qs, qe, ts, te) != (0, qlen, 0, tlen):
            raise ValueError("partial_or_split_alignment_requires_review")
        if "tp:A:S" in f[12:]:
            raise ValueError("secondary_alignment_requires_review")
        cs = [s[5:] for s in f[12:] if s.startswith("cs:Z:")]
        if len(cs) != 1:
            raise ValueError("missing_or_duplicate_cs_tag")
        tokens = CS_TOKEN.findall(cs[0])
        if "".join(tokens).lower() != cs[0].lower():
            raise ValueError("unrecognized_cs_operation")

        m = snps = ins = insbp = dels = delbp = 0
        for tok in tokens:
            op = tok[0]
            if op == ":":
                m += int(tok[1:])
            elif op == "=":
                m += len(tok) - 1
            elif op == "*":
                snps += 1
            elif op == "+":
                ins += 1
                insbp += len(tok) - 1
            elif op == "-":
                dels += 1
                delbp += len(tok) - 1
            else:
                raise ValueError("cs_intron_not_supported_for_assembly")
        if m + snps + delbp != tlen or m + snps + insbp != qlen:
            raise ValueError("cs_lengths_do_not_match_PAF")
        if int(f[9]) != m:
            raise ValueError("PAF_matching_bases_disagree_with_cs")

        ref_bp += tlen
        query_bp += qlen
        totals["substitutions"] += snps
        totals["insertions"] += ins
        totals["inserted_bases"] += insbp
        totals["deletions"] += dels
        totals["deleted_bases"] += delbp

    if set(remaining_post) != seen_queries or set(remaining_pre) != seen_targets:
        raise ValueError("incomplete_one_to_one_contig_matching")
    exact_bp = sum(len(pre_records[name]) for name in identical)
    if ref_bp + exact_bp != total_pre_bp or query_bp + exact_bp != total_post_bp:
        raise ValueError("total_contig_coverage_inconsistent")
    snps = totals["substitutions"]
    ins = totals["insertions"]
    insbp = totals["inserted_bases"]
    dels = totals["deletions"]
    delbp = totals["deleted_bases"]
    if total_post_bp - total_pre_bp != insbp - delbp:
        raise ValueError("net_length_change_inconsistent")
    changes = snps + insbp + delbp
    return {
        "pre_bp": total_pre_bp, "post_bp": total_post_bp,
        "pre_contigs": pre_contigs, "post_contigs": post_contigs,
        "exact_unchanged_contigs": len(identical),
        "alignment_count": len(records), **totals,
        "net_variant_events": snps + ins + dels,
        "changed_bases": changes,
        "net_length_change_bp": total_post_bp - total_pre_bp,
        "changed_bases_per_mb": f"{changes * 1_000_000 / total_pre_bp:.2f}"
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="ncppb-dec-26")
    parser.add_argument("--sample", help="Single sample; otherwise all complete Pypolca directories")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument(
        "--out", type=Path,
        default=Path("short-read-first/local-reports/net_illumina_polishing.tsv")
    )
    args = parser.parse_args()
    base = Path(args.project) / "hybracter-hybrid/processing/complete"
    pp = base / "pypolca"
    if not pp.is_dir():
        parser.error(f"Missing directory: {pp}")
    samples = [args.sample] if args.sample else sorted(
        p.name for p in pp.iterdir() if p.is_dir()
    )
    rows = []
    for sample in samples:
        pre = base / "medaka_rd_2" / sample / "consensus.fasta"
        post = pp / sample / f"{sample}_corrected.fasta"
        row = {"project": args.project, "sample": sample}
        if not pre.is_file() or not post.is_file():
            row.update(status="missing", note="missing_medaka2_or_pypolca_fasta")
        else:
            try:
                row.update(measure(pre, post, args.threads), status="full_alignment", note="")
            except (ValueError, subprocess.CalledProcessError) as exc:
                row.update(status="review", note=str(exc).replace("\t", " "))
        rows.append(row)
        print(f"{sample}: {row['status']} "
              f"changed_bases={row.get('changed_bases', 'NA')} "
              f"({row.get('note', '')})")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as file:
        w = csv.DictWriter(file, fieldnames=FIELDS, delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
