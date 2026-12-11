#!/usr/bin/env python3
"""Summarise committed assembly and submission evidence, without changing recommendations.

One row per isolate in assembly_recommendations.tsv. Public accessions and portal
observations are snapshots, not live searches. A sequence match does not prove
sample identity or establish why sequence differences arose.
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from reconcile_strain_identifiers import read_rows
from recommend_analysis_assemblies import load_research_exclusions

EXACT = "identical_sequence_multiset"
SUBSET = "right_exact_subset"

COLUMNS = [
    "isolate_key", "identity_status", "recommendation_status", "preferred_fasta",
    "public_accessions", "public_candidate_project_agreements",
    "public_sequence_relationships", "exact_preferred_public_accessions",
    "subset_preferred_public_accessions", "other_public_accessions",
    "alternative_exact_or_subset_matches", "submission_ids", "portal_status",
    "portal_observation_dates", "portal_genome_accessions", "portal_notes",
    "recovered_submission_fasta", "submitted_sequence_relationship",
    "submission_public_relationships", "assessment_category", "suggested_next_action",
    "reported_submission_status", "submission_evidence_confidence",
    "scheduled_release_dates", "portal_access_status", "known_assembly_record_issues",
    "biosample_accessions", "biosample_bioprojects", "biosample_evidence",
    "sra_associations", "genbank_wgs_accessions", "refseq_wgs_accessions",
    "wgs_evidence_notes", "submission_deferral", "improvement_priority",
    "identity_issue_notes", "analysis_recommendation_status", "preferred_analysis_fasta",
    "research_exclusion_reason",
]


def join(items):
    return ";".join(sorted({item for item in items if item}))


def group(rows):
    result = defaultdict(list)
    for row in rows:
        result[row["isolate_key"]].append(row)
    return result


def assess(preferred, public, exact, subset, evidence):
    if not preferred:
        return ("preference_unresolved",
                "Review assembly preference and any curated assembly evidence")
    if exact:
        return ("preferred_exact", "Retain matching deposit; review other accessions if applicable")
    if subset:
        return ("preferred_subset",
                "Retain compatible deposit unless excluded sequences warrant review")
    if public and evidence:
        return ("public_discrepancy_submission_evidence",
                "Check submission version and release status before further alignment or resubmission")
    if public:
        return ("public_discrepancy_review",
                "Check submission history and candidate identity; align unresolved preferred/public pairs")
    if evidence:
        return ("submission_evidence_no_public",
                "Check existing submission and assigned accession release status; avoid duplicate submission")
    return ("no_public_or_submission_evidence",
            "Check portal and broader public metadata before considering a new submission")


def apply_registry_decisions(category, action, *, excluded="", deferral=None,
                             improvement=None, wgs=False, public=False,
                             portal_evidence=False, biosamples=False,
                             analysis_status=""):
    # Explicit restrictions override all positive deposit evidence.
    if excluded:
        return "research_excluded", "Do not use or submit pending ABS clearance: " + excluded
    if deferral:
        decision = deferral["decision"]
        if decision == "existing_corrective_deposit":
            return "existing_corrective_deposit", deferral["next_action"]
        return decision, deferral["next_action"]
    if improvement and improvement["genome_submission_decision"] == "deferred_pending_improvement":
        return "deferred_pending_improvement", improvement["proposed_improvement"] + "; check submission history before submission"
    if wgs and category not in {"preferred_exact", "preferred_subset", "submission_blocked", "suspected_submission"}:
        if not public:
            return "existing_wgs_deposit", "Existing WGS deposit; verify Assembly accession and sequence relationship; avoid duplicate submission"
        action += "; WGS deposit independently documented"
    if analysis_status == "approved_curated":
        action += "; use approved curated assembly for analysis; compare submission evidence separately"
    if category == "no_public_or_submission_evidence" and biosamples and not wgs and not portal_evidence:
        return "candidate_pending_submission_checks", "Verify BioSample identity, SRA association, assembly QC and outstanding submission history before submission"
    return category, action


def summarise(root):
    recs = read_rows(root / "assembly_recommendations.tsv",
                     ["isolate_key", "identity_status", "recommendation_status", "preferred_fasta"])
    matches = group(read_rows(root / "ncbi_assembly_matches.tsv",
                             ["isolate_key", "genbank_accession", "assembly_status",
                              "assembly_fasta", "project_agreement"]))
    comparisons = group(read_rows(root / "assembly_submission_comparisons.tsv",
                                 ["isolate_key", "left_source", "right_source", "left_fasta",
                                  "right_fasta", "genbank_accession", "relationship",
                                  "left_is_preferred", "right_is_preferred"]))
    portal = group(read_rows(root / "ncbi_submission_status.tsv",
                            ["isolate_key", "submission_id", "portal_status", "date_observed",
                             "portal_genome_acc", "note", "submission_status", "evidence_confidence",
                             "scheduled_release_date", "portal_access_status"]))
    issues = group(read_rows(root / "ncbi_record_issues.tsv",
                             ["isolate_key", "assembly_accession", "resolution_status"]))
    recovered = group(read_rows(root / "submitted-assemblies/submission_manifest.tsv",
                               ["isolate_key", "original_filename"]))
    biosamples = group(read_rows(root / "isolate_biosamples.tsv", [
        "isolate_key", "biosample_accession", "bioproject_accession", "organism",
        "sra_association", "nucleotide_link_search", "note"]))
    wgs = group(read_rows(root / "ncbi_wgs_evidence.tsv", [
        "isolate_key", "biosample_accession", "genbank_wgs_master",
        "refseq_wgs_master", "note"]))
    deferrals = group(read_rows(root / "submission_deferrals.tsv", [
        "isolate_key", "decision", "reason", "next_action"]))
    improvements = group(read_rows(root / "assembly_improvement_priorities.tsv", [
        "isolate_key", "improvement_priority", "proposed_improvement",
        "genome_submission_decision", "reason"]))
    identity = group(read_rows(root / "isolate_identity_issues.tsv", [
        "isolate_key", "issue_type", "note", "recommended_action"]))
    analyses = group(read_rows(root / "analysis_assembly_recommendations.tsv", [
        "isolate_key", "preferred_assembler_fasta", "analysis_recommendation_status",
        "preferred_analysis_fasta"]))
    restrictions = load_research_exclusions(root)
    keys = [r["isolate_key"] for r in recs]
    if not keys or len(keys) != len(set(keys)) or not all(keys):
        raise ValueError("Empty or duplicate isolate keys in recommendations")
    for name, data in [("submission status", portal), ("recovered submissions", recovered),
                       ("sequence comparisons", comparisons)]:
        extra = set(data) - set(keys)
        if extra:
            print(f"WARNING: {name} outside recommendations: {join(extra)}", file=sys.stderr)

    if set(analyses) != set(keys) or any(len(v) != 1 for v in analyses.values()):
        raise ValueError("Analysis recommendations do not match assembler isolate keys")
    for name, registry in [("deferrals", deferrals), ("improvements", improvements)]:
        if any(len(v) != 1 for v in registry.values()):
            raise ValueError("Duplicate isolate in " + name)
    for name, registry in [("BioSamples", biosamples), ("WGS", wgs),
                           ("deferrals", deferrals), ("improvements", improvements),
                           ("identity issues", identity)]:
        extra = set(registry) - set(keys)
        if extra:
            print(f"WARNING: {name} outside recommendations: {join(extra)}", file=sys.stderr)
    output = []
    for r in sorted(recs, key=lambda x: x["isolate_key"]):
        key, pref = r["isolate_key"], r["preferred_fasta"]
        public_rows = [m for m in matches[key] if m["assembly_status"] == "current"]
        public = {m["genbank_accession"] for m in public_rows if m["genbank_accession"]}
        cp = comparisons[key]
        p, s = portal[key], recovered[key]
        for x in cp:
            # Compare paths rather than blindly trusting flags from an older report.
            for side in ("left", "right"):
                expected = str(bool(pref) and x[f"{side}_fasta"] == pref).lower()
                if x[f"{side}_is_preferred"] != expected:
                    raise ValueError(f"{key}: stale comparison preference flags; regenerate comparisons")
            if x["genbank_accession"] and x["genbank_accession"] not in public:
                raise ValueError(f"{key}: comparison references non-current or missing accession")

        preferred_public = [x for x in cp if pref and x["left_source"] == "assembler"
                            and x["left_fasta"] == pref and x["right_source"] == "public_ncbi"]
        exact = {x["genbank_accession"] for x in preferred_public if x["relationship"] == EXACT}
        subset = {x["genbank_accession"] for x in preferred_public if x["relationship"] == SUBSET}
        relations = defaultdict(set)
        for x in preferred_public:
            relations[x["genbank_accession"]].add(x["relationship"])
        project = defaultdict(set)
        for m in public_rows:
            project[m["genbank_accession"]].add(m["project_agreement"] or "not_recorded")
        alternatives = [x for x in cp if x["left_source"] == "assembler"
                        and x["right_source"] == "public_ncbi" and x["left_fasta"] != pref
                        and x["relationship"] in {EXACT, SUBSET}]
        submitted = [x for x in cp if pref and x["left_source"] == "assembler"
                     and x["left_fasta"] == pref and x["right_source"] == "portal_submission"]
        submission_public = [x for x in cp if x["left_source"] == "portal_submission"
                             and x["right_source"] == "public_ncbi"]
        category, action = assess(pref, public, exact, subset, bool(p or s))
        statuses = {x["submission_status"] for x in p}
        if "error_requires_correction" in statuses:
            if category == "submission_evidence_no_public":
                category = "submission_blocked"
            action += "; resolve submission errors and portal access with NCBI before resubmission"
        elif p and not s and all(x["evidence_confidence"] == "suspected" for x in p):
            if category == "submission_evidence_no_public":
                category = "suspected_submission"
            action = "Confirm suspected submission with NCBI before considering resubmission"
        unresolved_issues = [x for x in issues[key] if x["resolution_status"] != "resolved"]
        if unresolved_issues:
            action += "; check restoration of affected assembly versions and ENA before alignment"
        if (exact or subset) and public - exact - subset:
            action += "; other public accession relationships remain unresolved"
        if any(x["project_agreement"] == "no" for x in public_rows):
            action += "; check BioProject disagreement"
        if key == "NCPPB_2368" and not pref and (
                root / "assembly_curation/NCPPB_2368/README.md").is_file():
            action += "; sequence-verified curated submission documented in assembly_curation/NCPPB_2368/README.md"
        a = analyses[key][0]
        if a["preferred_assembler_fasta"] != pref:
            raise ValueError(f"{key}: stale analysis recommendations")
        excluded = restrictions.get(key, "")
        if excluded and (a["preferred_analysis_fasta"] or a["analysis_recommendation_status"] != "research_excluded"):
            raise ValueError(f"{key}: stale research exclusion in analysis recommendations")
        b, w = biosamples[key], wgs[key]
        d = deferrals[key][0] if deferrals[key] else None
        i = improvements[key][0] if improvements[key] else None
        category, action = apply_registry_decisions(
            category, action, excluded=excluded, deferral=d, improvement=i,
            wgs=any(x["genbank_wgs_master"] for x in w), public=bool(public),
            portal_evidence=bool(p or s), biosamples=bool(b),
            analysis_status=a["analysis_recommendation_status"])
        if identity[key] and not excluded:
            action += "; consult recorded isolate identity issues"
        output.append(dict(zip(COLUMNS, [
            key, r["identity_status"], r["recommendation_status"], pref,
            join(public),
            join(f"{acc}={','.join(sorted(project[acc]))}" for acc in public),
            join(f"{acc}={','.join(sorted(relations[acc])) if relations[acc] else ('not_compared' if pref else 'no_preferred_assembly')}" for acc in public),
            join(exact), join(subset), join(public - exact - subset),
            join(f"{x['genbank_accession']}={x['relationship']}:{x['left_fasta']}" for x in alternatives),
            join(x["submission_id"] for x in p),
            join(f"{x['submission_id']}={x['portal_status']}" for x in p if x["submission_id"] and x["portal_status"]),
            join(f"{x['submission_id'] or 'unidentified_submission'}={x['date_observed']}" for x in p),
            join(x["portal_genome_acc"] for x in p),
            join(x["note"] for x in p),
            join("submitted-assemblies/" + x["original_filename"] for x in s),
            join(f"{x['right_fasta']}={x['relationship']}" for x in submitted)
            or ("no_preferred_assembly" if s and not pref else "not_compared" if s else ""),
            join(f"{x['genbank_accession']}:{x['left_fasta']}={x['relationship']}" for x in submission_public),
            category, action,
            join(x["submission_status"] for x in p),
            join(x["evidence_confidence"] for x in p),
            join(x["scheduled_release_date"] for x in p),
            join(x["portal_access_status"] for x in p),
            join(f"{x['assembly_accession']}={x['resolution_status']}" for x in issues[key]),
            join(x["biosample_accession"] for x in b),
            join(x["bioproject_accession"] for x in b),
            join(f"{x['biosample_accession']}={x['organism']}:{x['nucleotide_link_search']}:{x['note']}" for x in b),
            join(f"{x['biosample_accession']}={x['sra_association']}" for x in b),
            join(x["genbank_wgs_master"] for x in w),
            join(x["refseq_wgs_master"] for x in w),
            join(x["note"] for x in w),
            d["decision"] if d else "",
            i["improvement_priority"] if i else "",
            join(f"{x['issue_type']}:{x['note']}" for x in identity[key]),
            a["analysis_recommendation_status"], a["preferred_analysis_fasta"], excluded,
        ])))
    return output


def self_test():
    cases = [
        ("", {"A"}, set(), set(), True, "preference_unresolved"),
        ("p", {"A"}, {"A"}, set(), True, "preferred_exact"),
        ("p", {"A"}, set(), {"A"}, False, "preferred_subset"),
        ("p", {"A"}, set(), set(), True, "public_discrepancy_submission_evidence"),
        ("p", {"A"}, set(), set(), False, "public_discrepancy_review"),
        ("p", set(), set(), set(), True, "submission_evidence_no_public"),
        ("p", set(), set(), set(), False, "no_public_or_submission_evidence"),
    ]
    for *args, expected in cases:
        assert assess(*args)[0] == expected
    assert apply_registry_decisions("preferred_exact", "", excluded="ABS")[0] == "research_excluded"
    assert apply_registry_decisions("no_public_or_submission_evidence", "", biosamples=True)[0] == "candidate_pending_submission_checks"
    assert apply_registry_decisions("no_public_or_submission_evidence", "", biosamples=True, wgs=True)[0] == "existing_wgs_deposit"
    assert apply_registry_decisions("preferred_subset", "", wgs=True)[0] == "preferred_subset"
    assert apply_registry_decisions("no_public_or_submission_evidence", "", deferral={"decision": "deferred_pending_qc", "next_action": "QC"})[0] == "deferred_pending_qc"
    assert apply_registry_decisions("no_public_or_submission_evidence", "", improvement={"genome_submission_decision": "deferred_pending_improvement", "proposed_improvement": "long reads"})[0] == "deferred_pending_improvement"
    print("Assessment self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    root = args.root.resolve()
    rows = summarise(root)
    path = root / "assembly_submission_summary.tsv"
    tmp = path.with_suffix(".tsv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)
    print(f"Wrote {len(rows)} isolate records to {path.name}")
    for category, n in sorted(Counter(r["assessment_category"] for r in rows).items()):
        print(f"{category}\t{n}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit("ERROR: " + str(exc))
