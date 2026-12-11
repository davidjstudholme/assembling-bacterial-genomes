#!/usr/bin/env python3
"""Build a conservative isolate reconciliation report from assembly_runs.tsv."""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


def canonical(sample):
    match = re.fullmatch(r"NCPPB[_ -]?(\d+)", sample, re.I)
    if match:
        return "NCPPB_" + match.group(1)
    match = re.fullmatch(r"WHRI[_ -]?(\d+[A-Z]?)", sample, re.I)
    if match:
        return "WHRI_" + match.group(1).upper()
    return None


def read_rows(path, required):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing required columns")
        rows = list(reader)
        if any(None in row or any(value is None for value in row.values()) for row in rows):
            raise ValueError(f"{path}: malformed row")
        return rows


def reconcile(runs, aliases):
    lookup = {}
    for alias in aliases:
        key = (alias["project_directory"], alias["sample_id"])
        if not all(key) or key in lookup:
            raise ValueError(f"Empty or duplicate alias key: {key}")
        status = alias["status"]
        target = alias["proposed_isolate_id"]
        if status not in {"pending", "approved", "retain"}:
            raise ValueError(f"{key}: invalid status {status}")
        if status == "approved" and (not target or canonical(target) != target):
            raise ValueError(f"{key}: approved target must be a canonical NCPPB or WHRI identifier")
        if status == "approved" and not alias["note"].strip():
            raise ValueError(f"{key}: approved mapping requires evidence in note")
        lookup[key] = alias

    groups = defaultdict(list)
    for run in runs:
        project, sample = run["project_directory"], run["sample_id"]
        if not project or not sample:
            raise ValueError("Empty project or sample identifier")
        alias = lookup.get((project, sample))
        standard = canonical(sample)
        if alias and alias["status"] == "approved":
            isolate = alias["proposed_isolate_id"]
            status = "approved_alias"
        elif alias and alias["status"] == "retain":
            isolate = f"local:{project}:{sample}"
            status = "retained_local"
        elif alias:
            isolate = f"local:{project}:{sample}"
            status = "pending_review"
        elif standard:
            isolate = standard
            status = "collection_identifier"
        else:
            isolate = f"local:{project}:{sample}"
            status = "pending_review"
        groups[isolate].append((run, status))
    return groups


def report(groups):
    rows = []
    for isolate, entries in sorted(groups.items()):
        runs = [run for run, status in entries]
        rows.append({
            "isolate_key": isolate,
            "identity_status": ";".join(sorted({status for run, status in entries})),
            "sample_ids": ";".join(sorted({run["sample_id"] for run in runs})),
            "project_directories": ";".join(sorted({run["project_directory"] for run in runs})),
            "bioprojects": ";".join(sorted({run["bioproject"] for run in runs if run["bioproject"]})),
            "assembly_count": len(runs),
            "assembly_methods": ";".join(sorted({run["assembly_method"] for run in runs})),
            "fasta_count": sum(bool(run["assembly_fasta"]) for run in runs),
            "historical_count": sum(run["historical_name_flag"] == "yes" for run in runs),
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", [
            "project_directory", "sample_id", "bioproject", "assembly_method",
            "assembly_fasta", "historical_name_flag", "run_directory"])
        aliases = read_rows(root / "strain_aliases.tsv", [
            "project_directory", "sample_id", "proposed_isolate_id", "status", "note"])
        keys = {(r["run_directory"], r["sample_id"]) for r in runs}
        if len(keys) != len(runs):
            raise ValueError("Duplicate run/sample keys in assembly catalogue")
        groups = reconcile(runs, aliases)
        rows = report(groups)
        if not rows:
            raise ValueError("No assembly records")
        output = root / "isolate_reconciliation.tsv"
        temporary = output.with_suffix(".tsv.tmp")
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temporary.replace(output)
        known = {(r["project_directory"], r["sample_id"]) for r in runs}
        for alias in aliases:
            if (alias["project_directory"], alias["sample_id"]) not in known:
                print(f"WARNING: alias not in current catalogue: {alias['project_directory']}/{alias['sample_id']}", file=sys.stderr)
        pending = sum("pending_review" in row["identity_status"].split(";") for row in rows)
        print(f"Wrote {len(rows)} provisional isolate groups from {len(runs)} assembly records; {pending} groups pending review")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
