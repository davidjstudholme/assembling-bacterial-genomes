#!/usr/bin/env python3
"""Tabulate adjacent reference-position allele pairs on repeat-anchored ONT reads.

For NCPPB 2436, inspect two adjacent bases (reference T,G vs putative C,A)
at the 3 recurrent motifs in the right 13.7-kb inverted repeat. Only
primary ONT alignments with MAPQ>=20 reaching >=1kb outside either repeat
boundary are included. Base calls are obtained from aligned CIGAR positions;
deletions are reported, not silently translated to substitutions.
SAM SEQ is already reference-oriented, including reverse-strand alignments.
Input BAM/reference are NEVER changed.
"""
import argparse
from collections import Counter, defaultdict
import subprocess
from audit_ncppb2436_ont_flank_anchored_snp import (
    read_site_from_cigar, ref_end,
)

SITES = (2729087, 2731816, 2732254)
ARM_START, ARM_END = 2728450, 2742187


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bam", required=True)
    ap.add_argument("--ref-name", default="NCPPB_2436_gap10_rerotated_2500001")
    ap.add_argument("--baseq", type=int, default=10)
    ap.add_argument("--mapq", type=int, default=20)
    ap.add_argument("--flank", type=int, default=1000)
    ap.add_argument("--out", required=True, help="New TSV output, will not overwrite")
    args = ap.parse_args()

    from pathlib import Path
    path = Path(args.out)
    if path.exists():
        raise SystemExit(f"Output already exists: {path}; refusing overwrite")
    path.parent.mkdir(parents=True, exist_ok=True)
    stats = defaultdict(Counter)
    rows = []
    for site in SITES:
        interval = f"{args.ref_name}:{site}-{site+1}"
        cmd = ["samtools", "view", "-F", "0x900", "-q", str(args.mapq),
               args.bam, interval]
        run = subprocess.run(cmd, text=True, capture_output=True, check=True)
        seen = set()
        for line in run.stdout.splitlines():
            f = line.split("\t")
            name, flag, start, mq, cig = f[0], int(f[1]), int(f[3]), int(f[4]), f[5]
            if name in seen:
                continue
            left, right = start, ref_end(start, cig)
            anchors = []
            if left <= ARM_START - args.flank:
                anchors.append("L")
            if right >= ARM_END + args.flank:
                anchors.append("R")
            if not anchors:
                stats[site]["not_anchored"] += 1
                continue
            seen.add(name)
            seq, quals = f[9], f[10]
            # 4bp motif: first T at site-1; second T at site;
            # G at site+1; A at site+2.
            calls = [read_site_from_cigar(start, cig, seq, quals, p)
                     for p in (site-1, site, site+1, site+2)]
            pattern = "".join(b if len(b)==1 else "?" for b,q in calls)
            # For distinguishing TTGA from TCAA, require both variable sites
            # to pass base-quality filters, and no gaps at either site.
            s1, q1 = calls[1]
            s2, q2 = calls[2]
            key = (s1+s2 if s1 in "ACGT" and s2 in "ACGT"
                   and q1 >= args.baseq and q2 >= args.baseq else "uncallable")
            group = "".join(anchors)
            stats[site]["anchored"] += 1
            stats[site][f"{group}:{key}"] += 1
            stats[site][f"all:{key}"] += 1
            rows.append((site, name, group, left, right, mq, flag,
                         pattern, q1, q2, key))
    with path.open("x") as out:
        out.write("site\tread_name\tflank_anchors\taln_start\taln_end\tMAPQ\tFLAG\t"
                  "four_bases\tBQ_second_T\tBQ_following_G\t"
                  "high_quality_variable_pair\n")
        for row in rows:
            out.write("\t".join(map(str, row))+"\n")
    for site in SITES:
        print(f"=== {site} (reference TTGA, alternative TCAA) ===")
        for key, value in sorted(stats[site].items()):
            print(f"  {key}: {value}")
    print(f"Per-read TSV: {path}")
    print("Interpretation: TG=reference-variable-bases; CA=alternative. "
          "MAPQ/arm-spanning alignment alone does not rule out systematic "
          "context-dependent ONT basecalling errors or paralogous mapping.")


if __name__ == "__main__":
    main()
