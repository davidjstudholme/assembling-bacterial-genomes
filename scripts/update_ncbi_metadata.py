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
]


def flatten(report, projects):
    info = report.get("assemblyInfo") or {}
    stats = report.get("assemblyStats") or {}
    organism = report.get("organism") or {}
    sample = info.get("biosample") or {}
    infra = organism.get("infraspecificNames") or {}
    attributes = {}
    for attr in sample.get("attributes") or []:
        name = str(attr.get("name", "")).lower()
        value = attr.get("value")
        if name and value:
            attributes.setdefault(name, set()).add(str(value))
    paired = info.get("pairedAssembly") or {}
    return dict(zip(COLUMNS, [
        report["accession"], paired.get("accession", ""),
        ";".join(sorted(projects)), info.get("bioprojectAccession", ""),
        sample.get("accession", ""), organism.get("organismName", ""),
        organism.get("taxId", ""), infra.get("strain", ""),
        ";".join(sorted(attributes.get("strain", set()))),
        ";".join(sorted(attributes.get("isolate", set()))),
        info.get("assemblyName", ""), info.get("assemblyLevel", ""),
        info.get("assemblyStatus", ""), info.get("assemblyMethod", ""),
        info.get("sequencingTech", ""), info.get("submitter", ""),
        info.get("submissionDate", ""), info.get("releaseDate", ""),
        stats.get("totalSequenceLength", ""), stats.get("totalUngappedLength", ""),
        stats.get("numberOfContigs", ""), stats.get("numberOfScaffolds", ""),
        stats.get("contigN50", ""), stats.get("scaffoldN50", ""),
        stats.get("genomeCoverage", ""),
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--datasets", default="datasets")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", ["bioproject"])
        projects = sorted({row["bioproject"] for row in runs if row["bioproject"]})
        if not projects or any(not re.fullmatch(r"PRJ(?:NA|EB|DB)\d+", p) for p in projects):
            raise ValueError("Missing or malformed BioProject accessions")
        version = subprocess.run([args.datasets, "version"], capture_output=True,
                                 text=True, check=True, timeout=60).stdout.strip()
        # Stage all results before publishing any new output. A failed query
        # must not be mistaken for a project with zero public genomes.
        project_reports = {}
        with tempfile.TemporaryDirectory(prefix=".ncbi-metadata-", dir=root) as tmp:
            stage = Path(tmp)
            for project in projects:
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
            destination = root / "ncbi_metadata"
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
