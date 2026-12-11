"""Current deposited-sequence evidence for provisional assembly selection."""
from collections import defaultdict
from assembly_exclusions import run_key
from reconcile_strain_identifiers import read_rows
from verify_ncbi_sequences import read_fasta, content_hash


def load_evidence(root, groups, exclusions):
    metadata = read_rows(root / "ncbi_assemblies.tsv", ["genbank_accession", "assembly_status"])
    current = {r["genbank_accession"] for r in metadata if r["assembly_status"] == "current"}
    matches = read_rows(root / "ncbi_assembly_matches.tsv", [
        "genbank_accession", "isolate_key", "run_directory", "sample_id", "assembly_fasta",
        "assembly_status", "match_status", "project_agreement", "method_agreement",
        "length_difference_bp", "contig_count_difference", "n50_difference_bp"])
    verification = read_rows(root / "ncbi_sequence_verification.tsv", [
        "genbank_accession", "isolate_key", "run_directory", "sample_id", "assembly_fasta",
        "verification_status", "local_content_sha256", "deposited_content_sha256"])
    lookup = {(key, *run_key(r)): r for key, entries in groups.items() for r, _ in entries}
    evidence = defaultdict(list)
    for m in matches:
        if (m["genbank_accession"] not in current or m["assembly_status"] != "current"
                or m["match_status"] not in {"unique_exact_metadata", "ambiguous_exact_metadata"}
                or m["method_agreement"] != "yes" or m["project_agreement"] != "yes"
                or any(m[f] != "0" for f in ("length_difference_bp", "contig_count_difference", "n50_difference_bp"))
                or run_key(m) in exclusions):
            continue
        key = (m["isolate_key"], *run_key(m))
        if key not in lookup or lookup[key]["assembly_fasta"] != m["assembly_fasta"]:
            raise ValueError(f"Stale metadata match: {key}")
        evidence[m["isolate_key"]].append(dict(m, evidence_type="metadata", fingerprint=""))
    index = {(m["genbank_accession"], m["isolate_key"], *run_key(m)): m
             for entries in evidence.values() for m in entries}
    hashes = {}
    for v in verification:
        if v["genbank_accession"] not in current or run_key(v) in exclusions:
            continue
        key = (v["genbank_accession"], v["isolate_key"], *run_key(v))
        m = index.get(key)
        if m is None:
            continue
        if v["assembly_fasta"] != m["assembly_fasta"]:
            raise ValueError(f"Stale verification path: {key}")
        path = v["assembly_fasta"]
        if path not in hashes:
            hashes[path] = content_hash(read_fasta(root / path))
        if hashes[path] != v["local_content_sha256"]:
            raise ValueError(f"Local sequence changed since verification: {path}")
        # Only full identical multisets can establish duplicate representatives
        # by the orientation-sensitive fingerprints in the existing report.
        if (v["verification_status"] == "identical_sequence_multiset"
                and v["local_content_sha256"] == v["deposited_content_sha256"]):
            m.update(evidence_type="sequence_verified", fingerprint=hashes[path])
        else:
            m.update(evidence_type="verification_requires_review")
    return evidence


def select_deposited(rows, evidence):
    available = {run_key(r): r for r in rows if r["assembly_fasta"]}
    entries = [e for e in evidence if run_key(e) in available]
    verified = [e for e in entries if e["evidence_type"] == "sequence_verified"]
    if verified:
        if len({e["fingerprint"] for e in verified}) != 1:
            return None, "conflicting_verified_deposits", []
        keys = sorted({run_key(e) for e in verified})
        chosen = min(keys, key=lambda k: (available[k]["historical_name_flag"] == "yes", k))
        return available[chosen], "sequence_verified_current_deposit", [
            available[k]["assembly_fasta"] for k in keys if k != chosen]
    if any(e["evidence_type"] == "verification_requires_review" for e in entries):
        return None, "deposited_sequence_requires_review", []
    keys = {run_key(e) for e in entries}
    if len(keys) == 1 and all(e["match_status"] == "unique_exact_metadata" for e in entries):
        return available[next(iter(keys))], "unique_exact_current_deposit_metadata", []
    if entries:
        return None, "ambiguous_deposited_metadata", []
    return None, "", []
