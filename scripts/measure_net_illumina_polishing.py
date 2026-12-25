#!/usr/bin/env python3
"""Measure net sequence differences from Medaka round 2 to final Pypolca.

Uses minimap2 PAF with cs tags. Counts SNPs, insertion/deletion events and
bases ONLY when a sample has exactly one full-length, forward-strand alignment
of a single pre-polishing contig to a single post-polishing contig.

More complex assembly relationships are explicitly marked review, not zero.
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
from pathlib import Path

CS_TOKEN = re.compile(
    r":[0-9]+|\*[a-z][a-z]|\+[a-z]+|-[a-z]+|"
    r"~[a-z]{2}[0-9]+[a-z]{2}|=[a-z]+", re.I
)
FIELDS = [
    "project", "sample", "status", "pre_bp", "post_bp", "alignment_count",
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


def measure(pre, post, threads):
    if count_fasta_records(pre) != 1 or count_fasta_records(post) != 1:
        raise ValueError("multiple_contigs_requires_individual_matching")
    p = subprocess.run(
        ["minimap2", "-x", "asm5", "-c", "--cs=short",
         "--secondary=no", "-t", str(threads), str(pre), str(post)],
        check=True, capture_output=True, text=True
    )
    records = [line.split("\t") for line in p.stdout.splitlines() if line]
    if len(records) != 1:
        raise ValueError(f"expected_one_alignment_got_{len(records)}")
    f = records[0]
    qlen, qs, qe = map(int, f[1:4])
    tlen, ts, te = map(int, f[6:9])
    if f[4] != "+" or (qs, qe, ts, te) != (0, qlen, 0, tlen):
        raise ValueError("not_a_full_length_forward_alignment")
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
    if int(f[9]) != m + snps:  # PAF nmatch can differ from cs in ambiguous bases
        raise ValueError("PAF_match_count_disagrees_with_cs")
    changes = snps + insbp + delbp
    return {
        "pre_bp": tlen, "post_bp": qlen, "alignment_count": len(records),
        "substitutions": snps, "insertions": ins, "inserted_bases": insbp,
        "deletions": dels, "deleted_bases": delbp,
        "net_variant_events": snps + ins + dels,
        "changed_bases": changes, "net_length_change_bp": qlen - tlen,
        "changed_bases_per_mb": f"{changes * 1_000_000 / tlen:.2f}"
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
