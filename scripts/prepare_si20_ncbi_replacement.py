#!/usr/bin/env python3
"""Prepare a sequence-identical SI-20 replacement FASTA, pending GenBank approval.

Preserve original submission identifier and source modifiers; change only
replicon topology/completeness/location. Does not upload or amend NCBI status.
"""
import argparse
import hashlib
from pathlib import Path
import re

EXPECTED = "f4b06b348c855ca95e3084aca3e9e95555fcd14c38600a3911915d9ae87f4e22"
FILENAME = "si-dec-2026_20_hybrid.fsa"

def load_fasta(path):
    raw = path.read_bytes()
    lines = raw.splitlines()
    if not lines or not lines[0].startswith(b">") or any(x.startswith(b">") for x in lines[1:]):
        raise ValueError(f"Expected exactly one FASTA record: {path}")
    seq = b"".join(x.strip() for x in lines[1:]).upper()
    if not re.fullmatch(rb"[ACGT]+", seq):
        raise ValueError(f"Invalid or ambiguous nucleotide sequence: {path}")
    return raw, lines[0].decode("ascii"), seq

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path, help="Approved reconstructed FASTA")
    p.add_argument("--original-submission", required=True, type=Path)
    p.add_argument("--original-assembly", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    a = p.parse_args()
    raw, _, seq = load_fasta(a.source)
    if hashlib.sha256(raw).hexdigest() != EXPECTED or len(seq) != 5128394:
        raise SystemExit("Approved FASTA checksum or length mismatch")
    _, header, old_seq = load_fasta(a.original_submission)
    _, _, original = load_fasta(a.original_assembly)
    if len(old_seq) != 5126392 or old_seq != original:
        raise SystemExit("Original submission sequence does not match original SI-20 assembly")
    strain = re.search(r"\[strain=([^\]]+)\]", header, re.I)
    org = re.search(r"\[organism=([^\]]+)\]", header, re.I)
    if not strain or strain.group(1) != "CZ-AB-23-16" or not org or not org.group(1).startswith("Xanthomonas campestris"):
        raise SystemExit("Original submission header does not contain expected organism/strain. Review before proceeding.")
    # Preserve original identifier and other metadata; replace topology modifiers.
    original_id = header.split()[0]
    new_header = re.sub(r"\s*\[(?:location|topology|completeness)=[^\]]*\]", "", header, flags=re.I)
    new_header += " [location=chromosome] [topology=circular] [completeness=complete]"
    assert new_header.split()[0] == original_id
    payload = new_header.encode("ascii") + b"\n" + b"".join(seq[i:i+80]+b"\n" for i in range(0,len(seq),80))
    a.output_dir.mkdir(parents=True, exist_ok=True)
    out = a.output_dir / FILENAME
    if out.exists():
        raise SystemExit(f"Refusing to overwrite {out}")
    with out.open("xb") as f:
        f.write(payload)
    _, _, observed = load_fasta(out)
    assert observed == seq
    print("Existing submission: SUB16738035; BioSample SAMN66383398")
    print("File:", out)
    print("Header:", new_header)
    print("Exact sequence identity:", len(observed), "bp")
    print("SHA256:", hashlib.sha256(payload).hexdigest())
    print("Pending NCBI instructions for replacement of assigned WGS draft; do not create duplicate.")

if __name__ == "__main__":
    main()
