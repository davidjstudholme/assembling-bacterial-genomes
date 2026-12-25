#!/usr/bin/env python3
"""Find low-depth hotspots in an indexed BAM without loading per-base depth into RAM.

Streams samtools depth -aa; writes 1-kb coverage bins and contiguous
low-depth intervals to a local output directory. Reports *filtered
alignment depth*, not necessarily absence of raw sequence evidence.
samtools depth -q is minimum BASE quality, -Q is minimum MAPQ.
"""
import argparse
import csv
from pathlib import Path
import subprocess


def write_tsv(path, fieldnames, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, delimiter="\t", fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bam", type=Path, required=True)
    p.add_argument("--out-prefix", type=Path, required=True)
    p.add_argument("--bin-size", type=int, default=1000)
    p.add_argument("--baseq", type=int, default=20)
    p.add_argument("--mapq", type=int, default=20)
    p.add_argument("--top", type=int, default=15)
    a = p.parse_args()
    if a.bin_size < 1 or a.top < 1:
        p.error("--bin-size and --top must be positive")
    a.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "samtools", "depth", "-aa", "-G", "0x900",
        "-q", str(a.baseq), "-Q", str(a.mapq), str(a.bam),
    ]
    bins, runs = [], []
    current_chrom = None
    current_bin = None
    stats = None
    open_runs = {}
    total = low = zero = 0
    depth_sum = 0
    previous_pos = None

    def finish_bin():
        if stats is not None and stats["positions"]:
            stats["mean_depth"] = round(stats.pop("depth_sum") / stats["positions"], 3)
            stats["zero_pct"] = round(100 * stats["zero_bases"] / stats["positions"], 3)
            stats["under10_pct"] = round(100 * stats["under10_bases"] / stats["positions"], 3)
            bins.append(stats)

    def finish_run(key):
        start = open_runs.pop(key, None)
        if start is not None:
            chrom, pos = start
            runs.append({
                "chrom": chrom, "start1": pos, "end1": previous_pos,
                "length_bp": previous_pos - pos + 1, "class": key,
            })

    with subprocess.Popen(command, text=True, stdout=subprocess.PIPE) as process:
        for line in process.stdout:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 3:
                raise ValueError("Unexpected samtools depth output")
            chrom, pos, depth = fields[0], int(fields[1]), int(fields[2])
            if current_chrom != chrom:
                if current_chrom is not None:
                    for k in list(open_runs):
                        finish_run(k)
                    finish_bin()
                current_chrom, current_bin, stats = chrom, None, None
                previous_pos = None
            if previous_pos is not None and pos != previous_pos + 1:
                raise ValueError("Depth stream has missing/out-of-order positions")
            bin_number = (pos - 1) // a.bin_size
            if current_bin != bin_number:
                finish_bin()
                current_bin = bin_number
                stats = dict(chrom=chrom, start1=pos, end1=pos,
                             positions=0, depth_sum=0, zero_bases=0,
                             under10_bases=0)
            stats["positions"] += 1
            stats["end1"] = pos
            stats["depth_sum"] += depth
            if depth == 0:
                stats["zero_bases"] += 1
            if depth < 10:
                stats["under10_bases"] += 1
            total += 1
            depth_sum += depth
            zero += depth == 0
            low += depth < 10
            for key, applies in (("zero", depth == 0), ("under10", depth < 10)):
                if applies and key not in open_runs:
                    open_runs[key] = (chrom, pos)
                elif not applies and key in open_runs:
                    # The previous position was the end of the run.
                    finish_run(key)
            previous_pos = pos
    if process.returncode != 0:
        raise RuntimeError(f"samtools depth exited with code {process.returncode}")
    for key in list(open_runs):
        finish_run(key)
    finish_bin()
    if total == 0:
        raise ValueError("No reference positions were emitted by samtools depth")
    paths = [
        a.out_prefix.with_name(a.out_prefix.name + "_bins.tsv"),
        a.out_prefix.with_name(a.out_prefix.name + "_runs.tsv"),
    ]
    write_tsv(paths[0], ["chrom", "start1", "end1", "positions",
                        "zero_bases", "under10_bases", "mean_depth",
                        "zero_pct", "under10_pct"], bins)
    write_tsv(paths[1], ["chrom", "start1", "end1",
                        "length_bp", "class"], runs)
    print(f"Bases={total:,}; mean={depth_sum / total:.2f}x; "
          f"zero={zero:,} ({100 * zero / total:.4f}%); "
          f"below10={low:,} ({100 * low / total:.4f}%)")
    print(f"Minimum baseQ={a.baseq}, MAPQ={a.mapq}; "
          "secondary/supplementary excluded")
    print("\nTop zero-coverage intervals:")
    for r in sorted((x for x in runs if x["class"] == "zero"),
                    key=lambda x: -x["length_bp"])[:a.top]:
        print(f'{r["chrom"]}:{r["start1"]}-{r["end1"]}\t'
              f'{r["length_bp"]:,} bp')
    print("\nTop under-10x intervals:")
    for r in sorted((x for x in runs if x["class"] == "under10"),
                    key=lambda x: -x["length_bp"])[:a.top]:
        print(f'{r["chrom"]}:{r["start1"]}-{r["end1"]}\t'
              f'{r["length_bp"]:,} bp')
    print("\nTop 1-kb bins by number of zero-depth positions:")
    for r in sorted(bins, key=lambda x: -x["zero_bases"])[:a.top]:
        print(f'{r["chrom"]}:{r["start1"]}-{r["end1"]}\t'
              f'zero={r["zero_pct"]:.1f}%\t'
              f'under10={r["under10_pct"]:.1f}%\tmean={r["mean_depth"]:.1f}x')
    print("\nOutput files:")
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
