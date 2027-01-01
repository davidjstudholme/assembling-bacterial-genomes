#!/usr/bin/env python3
"""Prepare an NCBI correction FASTA for NCPPB 481 (SUB16687085).

Retain the existing portal plasmid name; use 'unnamed' only if it is
actually unnamed. Changes deflines only, never sequence bases.
"""
import argparse
import hashlib
import re
from pathlib import Path

EXPECTED = "4aa63370f820802df2c6c18a9c14d24b9d9035748314e9ade2d69966d3ac22f6"
LENGTHS = {"chromosome00001": 4951664, "plasmid00001": 21101}
ORGANISM = "Xanthomonas axonopodis pv. biophyti"

def parse(raw):
    records = {}
    for record in raw.split(b">")[1:]:
        header, *lines = record.splitlines()
        identifier = header.split()[0].decode("ascii")
        if identifier in records:
            raise ValueError("Duplicate sequence ID")
        seq = b"".join(lines)
        if not re.fullmatch(b"[ACGT]+", seq):
            raise ValueError("Invalid bases")
        records[identifier] = seq
    return records

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).with_name("NCPPB_481_candidate_dnaA.fasta"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--plasmid-name", required=True, help="Existing NCBI name, or unnamed if confirmed")
    args = parser.parse_args()
    if not re.fullmatch(r"[^\[\]\r\n]+", args.plasmid_name) or not args.plasmid_name.strip():
        parser.error("Invalid plasmid name")
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("Source checksum mismatch")
    seqs = parse(raw)
    if {k: len(v) for k, v in seqs.items()} != LENGTHS:
        raise SystemExit("Source replicons or lengths mismatch")
    organism = f"[organism={ORGANISM}] [strain=NCPPB 481]"
    common = "[topology=circular] [completeness=complete]"
    headers = {
        "chromosome00001": f"{organism} [location=chromosome] {common}",
        "plasmid00001": f"{organism} [location=plasmid] [plasmid-name={args.plasmid_name}] {common}",
    }
    parts = []
    for key, seq in seqs.items():
        parts.append(f">{key} {headers[key]}\n".encode("ascii"))
        parts += [seq[i:i+80] + b"\n" for i in range(0, len(seq), 80)]
    result = b"".join(parts)
    if parse(result) != seqs:
        raise SystemExit("Sequence verification failed")
    with args.output.open("xb") as handle:
        handle.write(result)
    print("Verified unchanged sequence bases:", LENGTHS)
    print("SHA256:", hashlib.sha256(result).hexdigest(), args.output)

if __name__ == "__main__":
    main()
