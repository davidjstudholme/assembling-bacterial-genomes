#!/usr/bin/env python3
"""Summarise Hybracter polishing comparison reports, using only Python stdlib.
Run: python3 scripts/summarise_hybracter_polishing.py ncppb-dec-26 si-dec-2026
By default creates polishing-analysis/ with stage_counts.tsv, intervals.tsv,
windows.tsv, README.md. Reports missing data explicitly, never as zero.
Counts are Hybracter difference-block counts, not verified SNP/indel edits.
"""
import argparse
import csv
import re
from pathlib import Path
from collections import Counter

STAGES = [
    ("medaka_1", "medaka_round_1_vs_pre_polish.txt", "pre_polish", "ONT"),
    ("medaka_2", "medaka_round_2_vs_medaka_round_1.txt", "medaka_round_1", "ONT"),
    ("polypolish", "polypolish_vs_medaka_round_2.txt", "medaka_round_2", "Illumina"),
    ("pypolca", "pypolca_vs_polypolish.txt", "polypolish", "Illumina"),
]
HEADER = re.compile(r"^\s*(\d+)\s+differences?\s*$", re.I)
SEQ = re.compile(r"^\s*(\S+):(\S+)\s+(\d+)-(\d+):\s+[A-Za-z*-]+")


def save(path, columns, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("projects", nargs="+", type=Path)
    ap.add_argument("--output", type=Path, default=Path("polishing-analysis"))
    ap.add_argument("--window-bp", type=int, default=10000)
    args = ap.parse_args()
    if args.window_bp < 1:
        ap.error("--window-bp must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    rows, regions, absent = [], [], []
    for project in args.projects:
        root = project / "hybracter-hybrid" / "supplementary_results" / "comparisons"
        if not root.is_dir():
            absent.append(str(root))
            continue
        for sample in sorted(root.iterdir()):
            if not sample.is_dir():
                continue
            for stage, filename, before, tech in STAGES:
                file = sample / filename
                result = dict(project=project.name, sample=sample.name, stage=stage,
                              technology=tech, reported_difference_blocks="",
                              context_regions="", status="missing_file")
                if file.is_file():
                    text = file.read_text(errors="replace").splitlines()
                    m = HEADER.match(text[0]) if text else None
                    result["status"] = "parsed" if m else "unparsed_header"
                    if m:
                        result["reported_difference_blocks"] = int(m.group(1))
                    n = 0
                    for line in text[1:]:
                        mm = SEQ.match(line)
                        if mm and mm.group(1) == before:
                            _, contig, start, end = mm.groups()
                            start, end = int(start), int(end)
                            middle = (start + end) // 2
                            regions.append(dict(project=project.name, sample=sample.name,
                                                stage=stage, contig=contig, start=start,
                                                end=end, midpoint=middle,
                                                window_start=(middle // args.window_bp) * args.window_bp))
                            n += 1
                    result["context_regions"] = n
                    if m and int(m.group(1)) > 0 and n == 0:
                        result["status"] = "review_region_format"
                rows.append(result)
    save(args.output / "stage_counts.tsv",
         ["project", "sample", "stage", "technology", "reported_difference_blocks",
          "context_regions", "status"], rows)
    save(args.output / "intervals.tsv",
         ["project", "sample", "stage", "contig", "start", "end", "midpoint",
          "window_start"], regions)
    counts = Counter((r["project"], r["sample"], r["stage"], r["contig"],
                      r["window_start"]) for r in regions)
    bins = [dict(project=k[0], sample=k[1], stage=k[2], contig=k[3],
                 window_start=k[4], window_end=k[4]+args.window_bp,
                 context_regions=v) for k, v in sorted(counts.items())]
    save(args.output / "windows.tsv",
         ["project", "sample", "stage", "contig", "window_start", "window_end",
          "context_regions"], bins)
    lines = ["# Polishing comparison summary", "",
             "Reported difference blocks are NOT individual error corrections.",
             "Missing data are not zeros; stage sums are NOT net edits.", ""]
    for project in args.projects:
        group = [r for r in rows if r["project"] == project.name]
        lines += ["## " + project.name, "",
                  "| Stage | Parsed samples | Blocks | Missing or unparsed |",
                  "|---|---:|---:|---:|"]
        for stage, _, _, _ in STAGES:
            r = [x for x in group if x["stage"] == stage]
            ok = [x for x in r if x["status"] == "parsed"]
            lines.append("| {} | {} | {} | {} |".format(
                stage, len(ok), sum(x["reported_difference_blocks"] for x in ok),
                len(r) - len(ok)))
        lines.append("")
    if absent:
        lines += ["## Missing comparison directories", ""]
        lines += ["- " + x for x in absent]
    (args.output / "README.md").write_text("\n".join(lines) + "\n")
    print("Saved {} stages and {} regions to {}".format(len(rows), len(regions), args.output))
    if not rows:
        raise SystemExit("No usable comparison directories; run on host containing Hybracter full outputs.")


if __name__ == "__main__":
    main()
