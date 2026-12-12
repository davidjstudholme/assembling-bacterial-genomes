#!/usr/bin/env python3
"""Compare stored circular replicons in the five Xvm assembly pairs."""
import argparse
import csv
import sys
from pathlib import Path

CLUSTERS = {2005: ("001",), 2251: ("001",), 4379: ("001", "007"),
            4381: ("001",), 4395: ("001", "002")}

def fasta(path):
    records = []
    for line in path.read_text().splitlines():
        if line.startswith(">"):
            records.append((line[1:].split()[0], []))
        elif line.strip():
            if not records:
                raise ValueError(f"Sequence before header: {path}")
            records[-1][1].append(line.strip().upper())
    if not records:
        raise ValueError(f"Empty FASTA: {path}")
    result = [(name, "".join(parts)) for name, parts in records]
    if any(not seq or set(seq) - set("ACGTN") for _, seq in result):
        raise ValueError(f"Empty or unsupported sequence: {path}")
    return result

def equal_circular(a, b):
    if len(a) != len(b):
        return False
    reverse = b.translate(str.maketrans("ACGTN", "TGCAN"))[::-1]
    return b in a+a or reverse in a+a

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hybracter-root", type=Path, required=True)
    p.add_argument("--trycycler-root", type=Path, required=True)
    args = p.parse_args()
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(["isolate_key", "trycycler_cluster", "hybracter_record",
                "length_bp", "exact_circular_or_reverse_complement_match"])
    for isolate, clusters in CLUSTERS.items():
        key = f"NCPPB_{isolate}"
        h = fasta(args.hybracter_root / "PRJNA1280879-musacearum/hybracter-hybrid/FINAL_OUTPUT/complete" / f"{key}_final.fasta")
        used = set()
        for cluster in clusters:
            t = fasta(args.trycycler_root / "06_polishing" / f"{key}_{cluster}.polypolish.pypolca.fasta")
            if len(t) != 1:
                raise ValueError(f"Expected one record: {key} {cluster}")
            seq = t[0][1]
            matches = [(i, name) for i, (name, other) in enumerate(h)
                       if equal_circular(other, seq)]
            if len(matches) != 1 or matches[0][0] in used:
                raise ValueError(f"No unique exact match: {key} {cluster}")
            i, name = matches[0]
            used.add(i)
            w.writerow([key, cluster, name, len(seq), "true"])
        if len(used) != len(h):
            raise ValueError(f"Unmatched Hybracter replicon: {key}")

if __name__ == "__main__":
    main()
