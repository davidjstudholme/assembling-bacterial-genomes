#!/usr/bin/env python3
"""Extract validated Medaka2 -> Pypolca nucleotide changes from a single PAF.

Initial quality-assessment workflow for NCPPB 2436. Does NOT assess
whether the changes are correct. PAF must contain one forward,
end-to-end alignment with a cs:Z: tag (minimap2 --cs=short).
Coordinates are zero-based, half-open on the MEDAKA2 reference.
Insertions have start=end and lie between reference bases.

Example from repository root:
  python3 scripts/extract_polishing_variants.py \
    --paf short-read-first/local-reports/NCPPB_2436/medaka2_vs_pypolca.paf \
    --pre ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta \
    --post ncppb-dec-26/hybracter-hybrid/processing/complete/pypolca/NCPPB_2436/NCPPB_2436_corrected.fasta \
    --out-prefix short-read-first/local-reports/NCPPB_2436/illumina_net

Outputs .variants.tsv and .windows.bed (25-bp flanks by default).
Do NOT commit sequence-bearing outputs until reviewed.
"""
import argparse
import csv
import re
from pathlib import Path

CS = re.compile(r":[0-9]+|\*[a-z][a-z]|\+[a-z]+|-[a-z]+|=[a-z]+", re.I)


def read_single_fasta(path):
    name = None
    parts = []
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if name is not None:
                    raise ValueError(f"Expected one FASTA record in {path}")
                name = line[1:].split()[0]
            else:
                if name is None:
                    raise ValueError(f"Sequence before FASTA header in {path}")
                parts.append(line.strip().upper())
    if name is None:
        raise ValueError(f"No FASTA records in {path}")
    return name, "".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--paf", type=Path, required=True)
    ap.add_argument("--pre", type=Path, required=True)
    ap.add_argument("--post", type=Path, required=True)
    ap.add_argument("--out-prefix", type=Path, required=True)
    ap.add_argument("--flank", type=int, default=25)
    args = ap.parse_args()
    if args.flank < 1:
        ap.error("--flank must be >= 1")

    refname, ref = read_single_fasta(args.pre)
    qryname, qry = read_single_fasta(args.post)
    records = [x.split("\t") for x in args.paf.read_text().splitlines() if x]
    if len(records) != 1:
        raise ValueError(f"Expected exactly one alignment; got {len(records)}")
    f = records[0]
    if len(f) < 13 or f[4] != "+":
        raise ValueError("Expected forward-strand PAF with cs tag")
    qlen, qs, qe = map(int, f[1:4])
    tlen, ts, te = map(int, f[6:9])
    if f[0] != qryname or f[5] != refname:
        raise ValueError("FASTA and PAF contig identifiers disagree")
    if (qlen, qs, qe, tlen, ts, te) != (len(qry), 0, len(qry), len(ref), 0, len(ref)):
        raise ValueError("Not a complete end-to-end alignment")
    tags = [x[5:] for x in f[12:] if x.startswith("cs:Z:")]
    if len(tags) != 1:
        raise ValueError("Missing or ambiguous cs tag")
    tokens = CS.findall(tags[0])
    if "".join(tokens).lower() != tags[0].lower():
        raise ValueError("Unexpected cs operation")

    rpos = qpos = 0
    events = []
    for token in tokens:
        op = token[0]
        if op in (":", "="):
            n = int(token[1:]) if op == ":" else len(token) - 1
            if ref[rpos:rpos + n] != qry[qpos:qpos + n]:
                raise ValueError(f"cs-match mismatch at reference offset {rpos}")
            rpos += n
            qpos += n
            continue
        if op == "*":
            old, new = token[1].upper(), token[2].upper()
            if ref[rpos:rpos + 1] != old or qry[qpos:qpos + 1] != new:
                raise ValueError(f"Substitution FASTA mismatch at offset {rpos}")
            events.append((refname, rpos, rpos + 1, qpos, "substitution", old, new))
            rpos += 1
            qpos += 1
        elif op == "+":
            new = token[1:].upper()
            if qry[qpos:qpos + len(new)] != new:
                raise ValueError(f"Insertion FASTA mismatch at offset {qpos}")
            events.append((refname, rpos, rpos, qpos, "insertion", "", new))
            qpos += len(new)
        elif op == "-":
            old = token[1:].upper()
            if ref[rpos:rpos + len(old)] != old:
                raise ValueError(f"Deletion FASTA mismatch at offset {rpos}")
            events.append((refname, rpos, rpos + len(old), qpos, "deletion", old, ""))
            rpos += len(old)
        else:
            raise ValueError(f"Unsupported operation {op}")
    if (rpos, qpos) != (len(ref), len(qry)):
        raise ValueError("Operations do not consume the full reference and query")
    nsnp = sum(x[4] == "substitution" for x in events)
    nins = sum(x[4] == "insertion" for x in events)
    ndel = sum(x[4] == "deletion" for x in events)
    insbp = sum(len(x[6]) for x in events if x[4] == "insertion")
    delbp = sum(len(x[5]) for x in events if x[4] == "deletion")
    assert insbp - delbp == len(qry) - len(ref)

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    tsv = Path(str(args.out_prefix) + ".variants.tsv")
    with tsv.open("w", newline="") as handle:
        w = csv.writer(handle, delimiter="\t", lineterminator="\n")
        w.writerow(["event_id", "medaka_contig", "medaka_start0", "medaka_end0",
                    "pypolca_start0", "type", "medaka_allele", "pypolca_allele"])
        for n, event in enumerate(events, 1):
            w.writerow([n, *event])

    intervals = []
    for _, start, end, _, _, _, _ in events:
        # Include both sides of insertion or deletion boundary.
        left = max(0, start - args.flank)
        right = min(len(ref), max(start + 1, end) + args.flank)
        intervals.append((left, right))
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    bed = Path(str(args.out_prefix) + ".windows.bed")
    with bed.open("w") as handle:
        for start, end in merged:
            handle.write(f"{refname}\t{start}\t{end}\n")

    print(f"Reference (Medaka2): {refname} {len(ref):,} bp")
    print(f"Query (Pypolca):    {qryname} {len(qry):,} bp")
    print(f"Substitutions: {nsnp}; insertions: {nins} ({insbp} bp); "
          f"deletions: {ndel} ({delbp} bp)")
    print(f"Variant events: {len(events)}; changed bases: {nsnp + insbp + delbp}")
    print(f"Reference intervals: {len(merged)} (±{args.flank} bp)")
    print(f"Wrote {tsv}")
    print(f"Wrote {bed}")


if __name__ == "__main__":
    main()
