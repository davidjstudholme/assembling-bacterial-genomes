#!/usr/bin/env python3
"""Retrieve public GenBank assembly reports for BioProjects in the run catalogue."""
import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from reconcile_strain_identifiers import read_rows

COLUMNS = [
    "genbank_accession", "paired_accession", "queried_bioprojects",
    "reported_bioproject", "biosample", "organism_name", "taxid",
    "organism_strain", "biosample_strain", "biosample_isolate",
    "assembly_name", "assembly_level", "assembly_status", "assembly_method",
    "sequencing_technology", "submitter", "submission_date", "release_date",
    "total_sequence_length", "total_ungapped_length", "number_of_contigs",
    "number_of_scaffolds", "contig_n50", "scaffold_n50", "genome_coverage",
    "current_accession", "checkm_completeness", "checkm_contamination",
    "checkm_version", "checkm_marker_set", "checkm_marker_set_rank",
]


def normalize_keys(value):
    """Normalize camelCase keys while preserving values and snake_case keys."""
    if isinstance(value, list):
        return [normalize_keys(item) for item in value]
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key).lower()
            normalized = normalize_keys(item)
            if name in result and result[name] != normalized:
                raise ValueError(f"Conflicting JSON keys for {name}")
            result[name] = normalized
        return result
    return value


def flatten(report, projects):
    report = normalize_keys(report)
    info = report.get("assembly_info") or {}
    stats = report.get("assembly_stats") or {}
    organism = report.get("organism") or {}
    sample = info.get("biosample") or {}
    infra = organism.get("infraspecific_names") or {}
    attributes = {}
    for attr in sample.get("attributes") or []:
        name = str(attr.get("name", "")).lower()
        value = attr.get("value")
        if name and value:
            attributes.setdefault(name, set()).add(str(value))
    paired = info.get("paired_assembly") or {}
    checkm = report.get("checkm_info") or {}
    return dict(zip(COLUMNS, [
        report["accession"], report.get("paired_accession") or paired.get("accession", ""),
        ";".join(sorted(projects)), info.get("bioproject_accession", ""),
        sample.get("accession", ""), organism.get("organism_name", ""),
        organism.get("tax_id", ""), infra.get("strain", ""),
        ";".join(sorted(attributes.get("strain", set()))),
        ";".join(sorted(attributes.get("isolate", set()))),
        info.get("assembly_name", ""), info.get("assembly_level", ""),
        info.get("assembly_status") or info.get("status", ""), info.get("assembly_method", ""),
        info.get("sequencing_tech", ""), info.get("submitter", ""),
        info.get("submission_date", ""), info.get("release_date", ""),
        stats.get("total_sequence_length", ""), stats.get("total_ungapped_length", ""),
        stats.get("number_of_contigs", ""), stats.get("number_of_scaffolds", ""),
        stats.get("contig_n50", ""), stats.get("scaffold_n50", ""),
        stats.get("genome_coverage", ""),
        report.get("current_accession", ""), checkm.get("completeness", ""),
        checkm.get("contamination", ""), checkm.get("checkm_version", ""),
        checkm.get("checkm_marker_set", ""), checkm.get("checkm_marker_set_rank", ""),
    ]))


def parse_reports(raw):
    reports = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        report = json.loads(line)
        if not isinstance(report, dict) or not re.fullmatch(
            r"GCA_\d+\.\d+", str(report.get("accession", ""))
        ):
            raise ValueError("Unexpected record: expected a versioned GenBank assembly report")
        reports.append(report)
    return reports


def combine(project_reports):
    entries = {}
    for project, reports in sorted(project_reports.items()):
        for report in reports:
            accession = report["accession"]
            if accession not in entries:
                entries[accession] = (report, {project})
            else:
                previous, projects = entries[accession]
                if flatten(previous, []) != flatten(report, []):
                    raise ValueError(f"Conflicting metadata for {accession}; retry retrieval")
                projects.add(project)
    return [flatten(report, projects) for _, (report, projects) in sorted(entries.items())]


def validate_rows(rows):
    if not rows:
        raise ValueError("No assembly metadata rows")
    # Required evidence that the nested schema was actually parsed.
    for field in ("organism_name", "assembly_level", "total_sequence_length"):
        if not any(row.get(field) not in ("", None) for row in rows):
            raise ValueError(f"All values missing for {field}; inspect JSON schema")
    for field in ("organism_name", "assembly_method", "submitter", "biosample",
                  "total_sequence_length", "number_of_contigs", "contig_n50"):
        count = sum(row.get(field) not in ("", None) for row in rows)
        print(f"  {field}: {count}/{len(rows)} populated")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--datasets", default="datasets")
    parser.add_argument("--from-cache", action="store_true",
                        help="Rebuild TSV from existing JSONL and manifest, without network access")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", ["bioproject"])
        projects = sorted({row["bioproject"] for row in runs if row["bioproject"]})
        if not projects or any(not re.fullmatch(r"PRJ(?:NA|EB|DB)\d+", p) for p in projects):
            raise ValueError("Missing or malformed BioProject accessions")
        destination = root / "ncbi_metadata"
        if args.from_cache:
            manifest = json.loads((destination / "retrieval_manifest.json").read_text(encoding="utf-8"))
            if (manifest.get("assembly_source") != "GenBank" or manifest.get("assembly_version") != "all"
                    or set(manifest.get("project_counts", {})) != set(projects)):
                raise ValueError("Cached manifest does not match current query scope")
            version = manifest["datasets_version"]
        else:
            version = subprocess.run([args.datasets, "version"], capture_output=True,
                                     text=True, check=True, timeout=60).stdout.strip()
        # Stage all results before publishing any new output. A failed query
        # must not be mistaken for a project with zero public genomes.
        project_reports = {}
        with tempfile.TemporaryDirectory(prefix=".ncbi-metadata-", dir=root) as tmp:
            stage = Path(tmp)
            for project in projects:
                if args.from_cache:
                    reports = parse_reports((destination / (project + ".jsonl")).read_text(encoding="utf-8"))
                    if not reports or len(reports) != manifest["project_counts"][project]:
                        raise ValueError(f"{project}: cached report count differs from manifest")
                    project_reports[project] = reports
                    continue
                print(f"Retrieving {project}", flush=True)
                command = [args.datasets, "summary", "genome", "accession", project,
                           "--assembly-source", "GenBank", "--assembly-version", "all",
                           "--as-json-lines"]
                result = subprocess.run(command, capture_output=True, text=True,
                                        check=True, timeout=600)
                if result.stderr.strip():
                    print(result.stderr.strip(), file=sys.stderr)
                reports = parse_reports(result.stdout)
                if not reports:
                    raise ValueError(f"{project}: empty report; verify availability before continuing")
                project_reports[project] = reports
                (stage / (project + ".jsonl")).write_text(result.stdout, encoding="utf-8")
                print(f"  {len(reports)} assembly report records", flush=True)
            rows = combine(project_reports)
            if args.from_cache and len(rows) != manifest["unique_assembly_accessions"]:
                raise ValueError("Cached unique accession count differs from manifest")
            validate_rows(rows)
            with (stage / "ncbi_assemblies.tsv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            manifest = {"datasets_version": version, "assembly_source": "GenBank",
                        "assembly_version": "all",
                        "project_counts": {p: len(v) for p, v in sorted(project_reports.items())},
                        "unique_assembly_accessions": len(rows)}
            (stage / "retrieval_manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            if not args.from_cache:
                destination.mkdir(exist_ok=True)
                for project in projects:
                    (stage / (project + ".jsonl")).replace(destination / (project + ".jsonl"))
                (stage / "retrieval_manifest.json").replace(destination / "retrieval_manifest.json")
            (stage / "ncbi_assemblies.tsv").replace(root / "ncbi_assemblies.tsv")
        print(f"Wrote {len(rows)} unique GenBank assembly accessions from {len(projects)} BioProjects")
        print("Assembly levels:", dict(Counter(row["assembly_level"] for row in rows)))
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: NCBI Datasets command failed: {exc.stderr or exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.TimeoutExpired, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
