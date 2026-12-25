#!/usr/bin/env python3
"""Count substitution/indel differences in minimap2 PAF cs:Z alignments.

The query is the *omitted* Medaka2 prefix; the target is the retained,
rotated gap10 candidate. In minimap2 cs notation, '+' means bases in
the query but not target and '-' means bases in the target but not query.
A minus-strand alignment reports query in its aligned orientation.
Counts describe aligned segments only, NOT sequence outside alignments.
"""
import argparse
from collections import Counter
from pathlib import Path
import re

TOKENS = re.compile(
    r":\d+|\*[acgtn][acgtn]|[+-][acgtn]+|=[acgtn]+|~[acgtn]{2}\d+[acgtn]{2}",
    flags=re.IGNORECASE,
)


def count_cs(cs):
    counts = Counter()
    pos = 0
    for m in TOKENS.finditer(cs):
        if m.start() != pos:
            raise ValueError(f"Unexpected cs syntax at offset {pos}: {cs[pos:pos+30]}")
        token = m.group()
        op = token[0]
        if op == "*":
            counts["snps"] += 1
        elif op == "+":
            counts["query_inserted_bp"] += len(token) - 1
            counts["query_insertion_events"] += 1
        elif op == "-":
            counts["target_inserted_bp"] += len(token) - 1
            counts["target_insertion_events"] += 1
        elif op == "~":
            counts["splice_events"] += 1
        pos = m.end()
    if pos != len(cs):
        raise ValueError(f"Unexpected cs syntax at offset {pos}: {cs[pos:pos+30]}")
    return counts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paf", type=Path, help="PAF produced with minimap2 --cs=short")
    a = ap.parse_args()
    overall = Counter()
    n = 0
    print("query_start0\tquery_end0\tstrand\tsnps\tquery_inserted_bp"
          "\ttarget_inserted_bp\tquery_ins_events\ttarget_ins_events")
    with a.paf.open() as fh:
        for line in fh:
            if not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 13:
                raise ValueError("PAF line lacks optional cs tag")
            tags = [x[5:] for x in fields[12:] if x.startswith("cs:Z:")]
            if len(tags) != 1:
                raise ValueError("Expected one cs:Z tag per PAF alignment")
            c = count_cs(tags[0])
            overall.update(c)
            n += 1
            print(f'{fields[2]}\t{fields[3]}\t{fields[4]}\t'
                  f'{c["snps"]}\t{c["query_inserted_bp"]}\t'
                  f'{c["target_inserted_bp"]}\t'
                  f'{c["query_insertion_events"]}\t'
                  f'{c["target_insertion_events"]}')
    if n == 0:
        raise ValueError("No alignments in PAF")
    print(f"TOTAL ({n} alignments): "
          f'{overall["snps"]} SNPs, '
          f'{overall["query_inserted_bp"]} query-specific inserted bp '
          f'in {overall["query_insertion_events"]} events, '
          f'{overall["target_inserted_bp"]} target-specific inserted bp '
          f'in {overall["target_insertion_events"]} events')
    print("The remaining unaligned query segments are not counted.")


if __name__ == "__main__":
    main()
