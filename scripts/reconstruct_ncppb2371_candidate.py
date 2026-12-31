#!/usr/bin/env python3
"""Build a provisional NCPPB_2371 configuration-A assembly, never an NCBI-ready file.

Original Flye contig_2 + observed 10-bp join + contig_3 + observed
11-bp join; retain final Hybracter plasmid00002 provisionally.
Do not overwrite inputs or an existing output directory.
"""
import argparse
import hashlib
import json
from pathlib import Path


def read_fasta(path):
    records = {}
    name = None
    with path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                name = line[1:].split()[0]
                if name in records:
                    raise ValueError(f"Duplicate FASTA ID: {name}")
                records[name] = []
            elif name is None:
                raise ValueError(f"Missing FASTA header: {path}")
            else:
                records[name].append(line.upper())
    return {name: "".join(parts) for name, parts in records.items()}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_fasta(path, records):
    with path.open("x") as handle:
        for name, seq in records:
            handle.write(f">{name}\n")
            for i in range(0, len(seq), 80):
                handle.write(seq[i:i+80] + "\n")


def check(seq, name, expected):
    if len(seq) != expected:
        raise ValueError(f"{name}: expected {expected} bp, found {len(seq)}")
    bad = set(seq) - set("ACGTN")
    if bad:
        raise ValueError(f"{name}: unexpected bases {bad}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--flye", type=Path, required=True)
    p.add_argument("--hybracter", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    args = p.parse_args()

    flye = read_fasta(args.flye)
    hybrid = read_fasta(args.hybracter)
    c2 = flye["contig_2"]
    c3 = flye["contig_3"]
    plasmid = hybrid["plasmid00002"]
    check(c2, "Flye contig_2", 4828826)
    check(c3, "Flye contig_3", 424575)
    check(plasmid, "Hybracter plasmid00002", 51767)

    left = "GAACCCCGTG"
    right = "ACACGGGGTTC"
    chromosome = c2 + left + c3 + right
    check(chromosome, "provisional chromosome A", 5253422)

    # Cut near midpoint of dnaA-dnaN intergenic region on original c2.
    # This is a mapping rotation only; final dnaA orientation is pending.
    cut = 2572023
    rotated = chromosome[cut:] + chromosome[:cut]
    # Both proposed joins now lie away from the FASTA linearization boundary.
    left_start = len(c2)
    right_start = len(c2) + len(left) + len(c3)

    args.out_dir.mkdir(parents=True, exist_ok=False)
    a = args.out_dir / "candidate_A_unrotated.fasta"
    b = args.out_dir / "candidate_A_for_mapping.fasta"
    write_fasta(a, [("chromosome_candidate_A", chromosome),
                    ("plasmid00002_candidate", plasmid)])
    write_fasta(b, [("chromosome_candidate_A", rotated),
                    ("plasmid00002_candidate", plasmid)])
    manifest = {
        "status": "PROVISIONAL; not ready for NCBI submission",
        "operation": "manual configuration-A reconstruction, no polishing",
        "flye": {"path": str(args.flye), "sha256": sha256(args.flye)},
        "hybracter": {"path": str(args.hybracter),
                      "sha256": sha256(args.hybracter)},
        "chromosome_components": [
            ["contig_2", 1, len(c2), "+"],
            ["left_join_consensus", left],
            ["contig_3", 1, len(c3), "+"],
            ["right_join_consensus", right]
        ],
        "chromosome_bp": len(chromosome),
        "plasmid_note": "Final Hybracter plasmid00002 retained unchanged, pending independent validation.",
        "plasmid_bp": len(plasmid),
        "total_bp": len(chromosome) + len(plasmid),
        "chromosome_N": chromosome.count("N"),
        "plasmid_N": plasmid.count("N"),
        "mapping_rotation_cut_after_original_c2_base": cut,
        "join_intervals_unrotated_0based_half_open": {
            "left": [left_start, left_start + len(left)],
            "right": [right_start, right_start + len(right)]
        },
        "join_intervals_rotated_0based_half_open": {
            "left": [left_start-cut, left_start+len(left)-cut],
            "right": [right_start-cut, right_start+len(right)-cut]
        },
        "files": {x.name: sha256(x) for x in (a, b)}
    }
    with (args.out_dir / "manifest.json").open("x") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
