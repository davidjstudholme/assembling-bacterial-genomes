#!/usr/bin/env python3
"""Recommend primary assembly candidates without discarding alternatives."""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from reconcile_strain_identifiers import read_rows, reconcile
from assembly_read_mode import read_mode
from assembly_exclusions import load_exclusions, eligible_records, run_key
from deposited_assembly_evidence import load_evidence, select_deposited

COLUMNS = ["isolate_key", "identity_status", "assembly_count", "recommendation_status",
           "preferred_run_directory", "preferred_sample_id", "preferred_fasta",
           "preferred_method", "preferred_read_mode", "reason", "review_flags",
           "short_circular_unicycler_candidates", "alternative_fastas",
           "eligible_assembly_count", "invalidated_assembly_count",
           "preferred_current_ncbi_accessions", "preferred_ncbi_evidence",
           "sequence_equivalent_alternative_fastas"]



def short_circles(path, max_bp=100000):
    """Return explicitly circular Unicycler contigs <= max_bp; not plasmid calls."""
    result = []
    header, length = None, 0
    with path.open(encoding="ascii") as handle:
        for line in handle:
            line = line.strip()
            if line.startswith(">"):
                if header and 0 < length <= max_bp and re.search(r"\bcircular\s*=\s*true\b", header, re.I):
                    result.append((header[1:].split()[0], length))
                header, length = line, 0
            else:
                length += len(line)
    if header and 0 < length <= max_bp and re.search(r"\bcircular\s*=\s*true\b", header, re.I):
        result.append((header[1:].split()[0], length))
    return result


def number(row, field):
    return int(row[field]) if row.get(field) else 0


def choose(rows):
    """Conservative triage, not a validated genome-quality ranking."""
    available = [r for r in rows if r["assembly_fasta"]]
    if not available:
        return None, "review", "no_available_fasta"
    if len(available) == 1:
        sole = available[0]
        # An incomplete Hybracter output must not become a preferred genome
        # simply because its rescue assembly is not yet catalogued.
        # Preserve the run in assembly_runs.tsv for provenance and review.
        if sole["assembly_method"] == "Hybracter" and sole["hybracter_complete"] == "False":
            return None, "review", "only_available_hybracter_incomplete"
        return sole, "provisional", "only_available_fasta"
    maximum = max(number(r, "assembly_length_bp") for r in available)
    # Relative length is a triage heuristic, not a completeness estimate.
    # A failed Hybracter assembly much shorter than an alternative is a
    # poor primary candidate; other short assemblies are not auto-excluded.
    candidates = [r for r in available if not (
        r["assembly_method"] == "Hybracter" and r["hybracter_complete"] == "False"
        and number(r, "assembly_length_bp") < 0.7 * maximum)]
    if len(candidates) == 1:
        return candidates[0], "provisional", "alternative_to_severely_truncated_hybracter"
    if not candidates:
        return None, "review", "no_clear_candidate"
    complete = [r for r in candidates if r["assembly_method"] == "Hybracter"
                and r["hybracter_complete"] == "True"]
    if len(complete) == 1:
        best = complete[0]
        alternatives = [r for r in candidates if r is not best]
        # Do not assume that a lower-coverage assembly is worse, or that
        # Hybracter is always better than a hybrid Unicycler run.
        if all(r["assembly_method"] == "Unicycler" and
               r["read_mode"] == "short_only" and
               0.9 <= number(best, "assembly_length_bp") / number(r, "assembly_length_bp") <= 1.1 and
               number(best, "n50_bp") >= 2 * number(r, "n50_bp")
               for r in alternatives):
            return best, "provisional", "hybracter_complete_and_more_contiguous_than_short_only_alternatives"
    return None, "review", "multiple_candidates_require_review"


def recommendations(root, groups, preferences, exclusions=None, deposited=None):
    deposited = deposited or {}
    exclusions = exclusions or {}
    overrides = {}
    for item in preferences:
        key = item["isolate_key"]
        if not key or key in overrides or key not in groups or not item["note"].strip():
            raise ValueError(f"Invalid, duplicate or stale preference: {key}")
        overrides[key] = item
    output = []
    for key, entries in sorted(groups.items()):
        all_rows = [dict(r) for r, _ in entries]
        rows = eligible_records(all_rows, exclusions)
        flags = set()
        if len(rows) != len(all_rows):
            flags.add("invalidated_historical_assembly_excluded")
        identities = sorted({s for _, s in entries})
        if "pending_review" in identities:
            flags.add("identity_pending")
        if any(not r["assembly_fasta"] for r in rows):
            flags.add("missing_final_fasta")
        lengths = [number(r, "assembly_length_bp") for r in rows]
        if lengths and min(lengths) < 0.9 * max(lengths):
            flags.add("length_disagreement_gt_10pct_of_max")
        circles = []
        for r in rows:
            r["read_mode"] = read_mode(root, r)
            if r["assembly_method"] == "Unicycler":
                if r["read_mode"] == "unknown":
                    flags.add("unicycler_read_mode_unknown")
                if r["assembly_fasta"]:
                    for contig, length in short_circles(root / r["assembly_fasta"]):
                        circles.append(f"{r['assembly_fasta']}:{contig}:{length}")
        if circles:
            flags.add("short_circular_unicycler_contigs_to_check")
        if any(r["read_mode"] == "hybrid" for r in rows):
            flags.add("unicycler_hybrid_available")
        evidence = deposited.get(key, [])
        candidate, deposit_reason, equivalents = select_deposited(rows, evidence)
        if key in overrides:
            pref = overrides[key]
            matched = [r for r in rows if r["run_directory"] == pref["run_directory"]
                       and r["sample_id"] == pref["sample_id"] and r["assembly_fasta"]]
            if len(matched) != 1:
                raise ValueError(f"Preference does not identify an available FASTA: {key}")
            best, status, reason = matched[0], "manual", pref["note"]
        elif candidate is not None:
            best, status, reason = candidate, "provisional", deposit_reason
        elif deposit_reason:
            best, status, reason = None, "review", deposit_reason
        else:
            best, status, reason = choose(rows)
        selected_evidence = [e for e in evidence if best and run_key(e) == run_key(best)]
        verified = [e for e in selected_evidence if e["evidence_type"] == "sequence_verified"]
        if verified:
            equivalents = sorted({e["assembly_fasta"] for e in evidence
                                  if e["evidence_type"] == "sequence_verified"
                                  and e["fingerprint"] == verified[0]["fingerprint"]
                                  and run_key(e) != run_key(best)})
        else:
            equivalents = []
        if equivalents:
            flags.add("sequence_equivalent_local_runs")
        if deposit_reason in {"conflicting_verified_deposits", "deposited_sequence_requires_review", "ambiguous_deposited_metadata"}:
            flags.add(deposit_reason)
        if best and best["historical_name_flag"] == "yes":
            flags.add("historical_candidate")
        if "identity_pending" in flags and status == "provisional":
            status = "review"
        output.append({
            "isolate_key": key, "identity_status": ";".join(identities),
            "assembly_count": len(all_rows), "recommendation_status": status,
            "eligible_assembly_count": len(rows),
            "invalidated_assembly_count": len(all_rows) - len(rows),
            "preferred_run_directory": best["run_directory"] if best else "",
            "preferred_sample_id": best["sample_id"] if best else "",
            "preferred_fasta": best["assembly_fasta"] if best else "",
            "preferred_method": best["assembly_method"] if best else "",
            "preferred_read_mode": best["read_mode"] if best else "",
            "reason": reason, "review_flags": ";".join(sorted(flags)),
            "preferred_current_ncbi_accessions": ";".join(sorted({e["genbank_accession"] for e in selected_evidence if e["evidence_type"] in {"sequence_verified", "metadata"}})),
            "preferred_ncbi_evidence": "sequence_verified" if verified else "metadata" if any(e["evidence_type"] == "metadata" for e in selected_evidence) else "",
            "sequence_equivalent_alternative_fastas": ";".join(equivalents),
            "short_circular_unicycler_candidates": ";".join(sorted(circles)),
            "alternative_fastas": ";".join(sorted(r["assembly_fasta"] for r in rows
                                                   if r is not best and r["assembly_fasta"])),
        })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    try:
        runs = read_rows(root / "assembly_runs.tsv", [
            "project_directory", "sample_id", "run_directory", "assembly_method",
            "assembly_fasta", "historical_name_flag", "hybracter_complete",
            "assembly_length_bp", "n50_bp", "source_log"])
        aliases = read_rows(root / "strain_aliases.tsv", [
            "project_directory", "sample_id", "proposed_isolate_id", "status", "note"])
        preferences = read_rows(root / "assembly_preferences.tsv", [
            "isolate_key", "run_directory", "sample_id", "note"])
        if len({(r["run_directory"], r["sample_id"]) for r in runs}) != len(runs):
            raise ValueError("Duplicate assembly run/sample keys")
        exclusions = load_exclusions(root, runs)
        for r in eligible_records(runs, exclusions):
            if number(r, "assembly_length_bp") <= 0:
                raise ValueError("Invalid assembly length")
            if r["assembly_fasta"] and not (root / r["assembly_fasta"]).is_file():
                raise ValueError(f"Missing catalogue FASTA: {r['assembly_fasta']}")
        groups = reconcile(runs, aliases)
        deposited = load_evidence(root, groups, exclusions)
        rows = recommendations(root, groups, preferences, exclusions, deposited)
        if not rows:
            raise ValueError("No isolate groups")
        output = root / "assembly_recommendations.tsv"
        temporary = output.with_suffix(".tsv.tmp")
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temporary.replace(output)
        counts = Counter(r["recommendation_status"] for r in rows)
        print(f"Wrote {len(rows)} recommendations: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
