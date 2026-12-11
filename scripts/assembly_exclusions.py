"""Explicit run-level invalidation; exclusions never imply reassigned identity."""
import csv


def run_key(row):
    return row["run_directory"], row["sample_id"]


def load_exclusions(root, records):
    known = {run_key(row) for row in records}
    exclusions = {}
    fields = {"run_directory", "sample_id", "exclusion_reason", "evidence", "date"}
    with (root / "assembly_exclusions.tsv").open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not fields.issubset(reader.fieldnames or []):
            raise ValueError("Missing exclusion table columns")
        for row in reader:
            if None in row or any(not row.get(f, "").strip() for f in fields):
                raise ValueError("Malformed or incomplete exclusion record")
            key = run_key(row)
            if key not in known or key in exclusions:
                raise ValueError(f"Unknown or duplicate exclusion key: {key}")
            exclusions[key] = row
    return exclusions


def annotate(records, exclusions):
    for row in records:
        exclusion = exclusions.get(run_key(row))
        row["assembly_status"] = "invalidated" if exclusion else "not_invalidated"
        row["exclusion_reason"] = exclusion["exclusion_reason"] if exclusion else ""


def eligible_records(records, exclusions):
    return [row for row in records if run_key(row) not in exclusions]
