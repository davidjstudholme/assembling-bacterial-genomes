#!/usr/bin/env python3
"""Count Illumina base evidence at EVERY known Medaka2->Pypolca SNP.

Uses samtools mpileup for the SAME Medaka2-coordinate BAM and avoids the
variant-only VCF's ascertainment bias. A site with no bcftools call is
NOT assumed to favour Medaka2. Counts pass samtools -q/-Q filters and
its default overlap handling and BAQ settings.

Usage:
 python3 scripts/pileup_polishing_snps.py \
   --events short-read-first/local-reports/NCPPB_2436/illumina_net.variants.tsv \
   --reference ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta \
   --bam short-read-first/local-reports/NCPPB_2436/illumina_vs_medaka2.bam \
   --out short-read-first/local-reports/NCPPB_2436/illumina_net.snp_read_support.tsv
"""
import argparse
import collections
import csv
import subprocess
import tempfile
from pathlib import Path

BASES = set("ACGT")


def count_pileup_bases(ref, pileup):
    """Decode SAMtools mpileup bases, skipping indel payloads and markers."""
    counts = collections.Counter()
    i = 0
    while i < len(pileup):
        c = pileup[i]
        if c == "^":
            if i + 1 >= len(pileup):
                raise ValueError("Truncated read-start marker")
            i += 2
        elif c == "$":
            i += 1
        elif c in "+-":
            i += 1
            j = i
            while j < len(pileup) and pileup[j].isdigit():
                j += 1
            if j == i:
                raise ValueError("Indel marker has no length")
            n = int(pileup[i:j])
            if j + n > len(pileup):
                raise ValueError("Truncated indel payload")
            i = j + n
        elif c in ".,":
            counts[ref] += 1
            i += 1
        elif c.upper() in BASES:
            counts[c.upper()] += 1
            i += 1
        elif c in "*#<>":
            counts["non_base_placeholder"] += 1
            i += 1
        elif c in "Nn":
            counts["ambiguous_N"] += 1
            i += 1
        else:
            raise ValueError(f"Unrecognised pileup symbol {c!r}")
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--bam", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--min-mapq", type=int, default=20)
    p.add_argument("--min-baseq", type=int, default=20)
    p.add_argument("--max-depth", type=int, default=10000)
    p.add_argument("--no-baq", action="store_true",
                   help="Disable BAQ adjustment for sensitivity analysis.")
    args = p.parse_args()
    with args.events.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    snps = [r for r in rows if r["type"] == "substitution"]
    if not snps:
        raise ValueError("No substitutions in event table")
    sites = {}
    for r in snps:
        k = (r["medaka_contig"], int(r["medaka_start0"]) + 1)
        if k in sites:
            raise ValueError(f"Duplicate substitution position: {k}")
        if len(r["medaka_allele"]) != 1 or len(r["pypolca_allele"]) != 1:
            raise ValueError(f"Not a single-base substitution: {r}")
        sites[k] = r

    with tempfile.TemporaryDirectory(prefix="snp_pileup_") as tmp:
        bed = Path(tmp) / "sites.bed"
        with bed.open("w") as handle:
            for (chrom, pos), _ in sorted(sites.items()):
                handle.write(f"{chrom}\t{pos - 1}\t{pos}\n")
        cmd = [
            "samtools", "mpileup", "-aa", "-f", str(args.reference),
            "-l", str(bed), "-q", str(args.min_mapq),
            "-Q", str(args.min_baseq), "-d", str(args.max_depth),
            "--ff", "UNMAP,SECONDARY,QCFAIL,DUP,SUPPLEMENTARY"
        ]
        if args.no_baq:
            cmd.append("-B")
        cmd.append(str(args.bam))
        run = subprocess.run(cmd, capture_output=True, text=True, check=True)

    evidence = {}
    for line in run.stdout.splitlines():
        f = line.split("\t")
        if len(f) < 6:
            raise ValueError(f"Unexpected mpileup format: {line!r}")
        chrom, pos, reference_base, mp_depth, pileup = f[:5]
        k = (chrom, int(pos))
        if k not in sites:
            continue
        if k in evidence:
            raise ValueError(f"Duplicate pileup record for {k}")
        original = sites[k]["medaka_allele"].upper()
        if original != reference_base.upper():
            raise ValueError(f"Reference differs from event allele at {k}")
        evidence[k] = (int(mp_depth), count_pileup_bases(original, pileup))

    result = []
    classes = collections.Counter()
    for k, event in sorted(sites.items()):
        counts_depth = evidence.get(k, (0, collections.Counter()))
        depth, counts = counts_depth
        original = event["medaka_allele"].upper()
        corrected = event["pypolca_allele"].upper()
        n_original, n_corrected = counts[original], counts[corrected]
        other = sum(counts[b] for b in BASES - {original, corrected})
        total = n_original + n_corrected + other
        if total < 10:
            classification = "insufficient_depth_lt10"
        elif n_corrected / total >= 0.9:
            classification = "polished_allele_ge90pct"
        elif n_original / total >= 0.9:
            classification = "medaka_allele_ge90pct"
        else:
            classification = "mixed_or_other_support"
        classes[classification] += 1
        result.append({
            "event_id": event["event_id"],
            "contig": k[0], "pos1": k[1],
            "medaka_allele": original, "pypolca_allele": corrected,
            "mpileup_reported_depth": depth,
            "usable_acgt_depth": total, "medaka_reads": n_original,
            "pypolca_reads": n_corrected, "other_base_reads": other,
            "non_base_placeholders": counts["non_base_placeholder"],
            "ambiguous_N": counts["ambiguous_N"],
            "pypolca_fraction_of_acgt":
                f"{n_corrected / total:.4f}" if total else "",
            "classification": classification
        })
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=list(result[0]),
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(result)
    print(f"Known substitutions: {len(snps)}")
    print(f"Pileup lines retrieved: {len(evidence)}")
    for name in ("polished_allele_ge90pct", "medaka_allele_ge90pct",
                 "mixed_or_other_support", "insufficient_depth_lt10"):
        print(f"  {name}: {classes[name]}")
    print("Classification based on filtered A/C/G/T observations; "
          "does not prove correctness.")
    print(f"Output: {args.out}")


if __name__ == "__main__":
    main()
