#!/usr/bin/env python3
"""Screen existing Unicycler candidate contigs against the complete Hybracter assembly.

Read-only comparison of assemblies; writes only audit PAF/TSV files.
Requires minimap2 on PATH; Python standard library only.
Default: 46 complete-Hybracter samples, excluding the two rescue isolates.
PAF coverage is a *screen*, not proof of genuinely novel DNA or plasmid status.
"""
import argparse
import csv
import os
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

def read_tsv(path):
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def intervals_covered(intervals):
    if not intervals:
        return 0
    spans = sorted(intervals)
    start, end = spans[0]
    total = 0
    for s, e in spans[1:]:
        if s <= end:
            end = max(end, e)
        else:
            total += end - start
            start, end = s, e
    return total + end - start

def parse_paf(path):
    intervals = defaultdict(list)
    best_mapq = defaultdict(int)
    alignment_counts = Counter()
    with path.open() as fh:
        for number, line in enumerate(fh, 1):
            f = line.rstrip("\n").split("\t")
            if len(f) < 12:
                raise ValueError(f"Invalid PAF row {path}:{number}")
            name = f[0]
            qlen, start, end, mapq = int(f[1]), int(f[2]), int(f[3]), int(f[11])
            if not 0 <= start <= end <= qlen:
                raise ValueError(f"Invalid query coordinates {path}:{number}")
            intervals[name].append((start, end))
            alignment_counts[name] += 1
            best_mapq[name] = max(best_mapq[name], mapq)
    return intervals, best_mapq, alignment_counts

def write_tsv(path, fields, rows):
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".partial")
    if tmp.exists():
        raise FileExistsError(f"Partial output exists, inspect manually: {tmp}")
    try:
        with tmp.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, delimiter="\t", fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        tmp.rename(path)
    finally:
        if tmp.exists():
            tmp.unlink()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan", type=Path, default=Path("short-read-first/plasmid_survey_all46_results.tsv"))
    p.add_argument("--candidates", type=Path, default=Path("short-read-first/plasmid_survey_all46_inventory_candidates.tsv"))
    p.add_argument("--output", type=Path, default=Path("short-read-first/plasmid_survey_all46_hybracter_comparison.tsv"))
    p.add_argument("--paf-dir", type=Path, default=Path("short-read-first/plasmid_survey_hybracter_paf"))
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--min-length", type=int, default=1000)
    p.add_argument("--min-uncovered", type=int, default=500)
    p.add_argument("--max-covered-fraction", type=float, default=0.90)
    p.add_argument("--include-rescues", action="store_true")
    p.add_argument("--preview-only", action="store_true", help="Check inputs and planned actions; do not run minimap2 or write files.")
    a = p.parse_args()
    if a.threads < 1 or a.min_length < 1 or a.min_uncovered < 1:
        p.error("Threads and size thresholds must be positive")
    if not 0 <= a.max_covered_fraction <= 1:
        p.error("--max-covered-fraction must be in [0, 1]")
    if not a.preview_only and shutil.which("minimap2") is None:
        p.error("minimap2 not found: activate trycycler_env")
    plan = read_tsv(a.plan)
    candidates = read_tsv(a.candidates)
    chosen = [r for r in plan if a.include_rescues or r["hybracter_status"] == "complete_hybracter"]
    candidate_index = defaultdict(list)
    for r in candidates:
        candidate_index[(r["project"], r["sample"])].append(r)
    if not chosen:
        p.error("No samples selected")
    if a.output.exists() and not a.preview_only:
        p.error(f"Output exists: {a.output}; choose a new --output to preserve reproducibility")
    results = []
    summaries = Counter()
    failures = []
    for entry in chosen:
        project, sample = entry["project"], entry["sample"]
        query = Path(entry["assembly_output"])
        target = Path(project) / "hybracter-hybrid" / "FINAL_OUTPUT" / "complete" / (sample + "_final.fasta")
        group = candidate_index.get((project, sample), [])
        dest = a.paf_dir / project / (sample + "_vs_hybracter.paf")
        if not query.is_file() or not target.is_file() or not group:
            failures.append(f"{project}/{sample}: query={query.is_file()} target={target.is_file()} candidates={len(group)}")
            continue
        if a.preview_only:
            print(f"CHECK {project}/{sample} candidate_records={len(group)} query={query} target={target} PAF={'reuse' if dest.is_file() else 'generate'}")
            continue
        if not dest.is_file():
            dest.parent.mkdir(parents=True, exist_ok=True)
            partial = dest.with_name(dest.name + ".partial")
            if partial.exists():
                failures.append(f"{project}/{sample}: partial PAF already exists: {partial}")
                continue
            cmd = ["minimap2", "-x", "asm5", "--secondary=no", "-t", str(a.threads), str(target), str(query)]
            print("ALIGN", project, sample, flush=True)
            try:
                with partial.open("w") as out:
                    subprocess.run(cmd, stdout=out, check=True)
                os.replace(partial, dest)
            except (OSError, subprocess.CalledProcessError) as exc:
                failures.append(f"{project}/{sample}: minimap2 failed: {exc}")
                if partial.exists():
                    partial.unlink()
                continue
        try:
            spans, qualities, counts = parse_paf(dest)
        except (OSError, ValueError) as exc:
            failures.append(f"{project}/{sample}: PAF parse failed: {exc}")
            continue
        for c in group:
            contig = c["contig"]
            length = int(c["length_bp"])
            covered = min(length, intervals_covered(spans.get(contig, [])))
            uncovered = length - covered
            frac = covered / length if length else 0
            circular = str(c["circular"]).lower() == "true"
            shortlist = length >= a.min_length and uncovered >= a.min_uncovered and frac <= a.max_covered_fraction
            if shortlist:
                status = "screen_unrepresented_circle" if circular else "screen_unrepresented_noncircular"
            elif circular:
                status = "circular_with_hybracter_match_or_short"
            else:
                status = "not_shortlisted"
            results.append(dict(
                project=project, sample=sample,
                cohort="primary_46" if entry["hybracter_status"] == "complete_hybracter" else "rescue_or_review",
                contig=contig,length_bp=length,circular=str(circular),
                relative_depth=c["relative_depth"],sequence_sha256=c["sha256"],
                covered_hybracter_bp=covered,uncovered_hybracter_bp=uncovered,
                covered_fraction=f"{frac:.6f}",hybracter_alignments=counts[contig],
                best_mapq=qualities[contig] if counts[contig] else "",
                flag=status,original_fasta=c["fasta"],paf=str(dest)))
            summaries[status] += 1
    if a.preview_only:
        print("Samples selected:", len(chosen), "Input problems:",len(failures))
        for problem in failures:
            print("ERROR", problem, file=sys.stderr)
        return 1 if failures else 0
    fields = ["project","sample","cohort","contig","length_bp","circular",
              "relative_depth","sequence_sha256","covered_hybracter_bp","uncovered_hybracter_bp",
              "covered_fraction","hybracter_alignments","best_mapq","flag","original_fasta","paf"]
    if failures:
        print("ERROR: one or more samples failed; refusing to produce deceptively complete summary:",file=sys.stderr)
        for problem in failures:
            print(problem,file=sys.stderr)
        print("Per-sample PAFs already completed are retained; fix issues and rerun.",file=sys.stderr)
        return 1
    write_tsv(a.output, fields, results)
    print("Samples compared:",len(chosen))
    print("Candidate contigs evaluated:",len(results))
    print("Flag counts:",dict(summaries))
    shortlist = [r for r in results if r["flag"].startswith("screen_unrepresented")]
    shortlist.sort(key=lambda r:(r["circular"] == "True",int(r["uncovered_hybracter_bp"]),float(r["relative_depth"].rstrip("x") or 0)),reverse=True)
    print("Screen candidates:",len(shortlist),"in",len(set((r["project"],r["sample"]) for r in shortlist)),"isolates")
    for r in shortlist[:25]:
        print("SCREEN",r["project"],r["sample"],r["contig"],
              "length",r["length_bp"],"uncovered",r["uncovered_hybracter_bp"],
              "covered_fraction",r["covered_fraction"],"depth",r["relative_depth"],"circular",r["circular"])
    print("Results:",a.output)
    print("CAUTION: PAF uncovered sequence can reflect assembly fragmentation, divergence or repeats; a flagged contig is NOT a validated plasmid.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
