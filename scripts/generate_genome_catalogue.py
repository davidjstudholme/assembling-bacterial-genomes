#!/usr/bin/env python3
"""Generate public-facing genome catalogue from tracked evidence tables."""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))

def accessions(value, pattern):
    return set(re.findall(pattern, value or ""))

def links(values, kind):
    def one(a):
        ncbi = f"https://www.ncbi.nlm.nih.gov/{kind}/{a}"
        return f"[{a}]({ncbi}) ([ENA](https://www.ebi.ac.uk/ena/browser/view/{a}))"
    return "; ".join(one(a) for a in sorted(values)) or "—"

def cell(value):
    return value.replace("|", "\\|").replace("\n", " ")

def main():
    rec = read("isolate_reconciliation.tsv")
    sub = {r["isolate_key"]: r for r in read("assembly_submission_summary.tsv")}
    meta = {r["genbank_accession"]: r for r in read("ncbi_assemblies.tsv")}
    samples = defaultdict(list)
    for r in read("isolate_biosamples.tsv"):
        samples[r["isolate_key"]].append(r)
    reviewed = defaultdict(list)
    for r in read("reviewed_taxonomy.tsv"):
        reviewed[r["isolate_key"]].append(r["reviewed_name"])
    pubs = defaultdict(list)
    for r in read("isolate_publications.tsv"):
        pubs[r["isolate_key"]].append(f'[{r["relationship"]}](https://doi.org/{r["doi"]})')
    topics = {r["bioproject_accession"]: r["topic"] for r in read("bioproject_topics.tsv")}
    related = defaultdict(list)
    for r in read("related_repositories.tsv"):
        if r["related_local_bioproject"]:
            related[r["related_local_bioproject"]].append(r["repository_url"])
    read_evidence = defaultdict(list)
    for r in read("companion_read_runs.tsv"):
        read_evidence[r["isolate_key"]].append(r)
    rows, taxa, projects = [], Counter(), defaultdict(set)
    for r in rec:
        key = r["isolate_key"]
        s = sub[key]
        if s["research_exclusion_reason"] or s["analysis_recommendation_status"] == "research_excluded":
            continue
        aa = accessions(s["public_accessions"], r"GC[AF]_\d+\.\d+")
        records = [meta[a] for a in aa if a in meta]
        bs = samples[key]
        names = sorted({m["organism_name"] for m in records if m["organism_name"]} |
                       {m["organism"] for m in bs if m["organism"]})
        pp = accessions(r["bioprojects"] + ";" + s["biosample_bioprojects"], r"PRJ[A-Z]+\d+")
        bb = accessions(s["biosample_accessions"], r"SAM[A-Z]+\d+")
        for m in records:
            pp |= accessions(m["reported_bioproject"], r"PRJ[A-Z]+\d+")
            bb |= accessions(m["biosample"], r"SAM[A-Z]+\d+")
        for m in bs:
            pp |= accessions(m["bioproject_accession"], r"PRJ[A-Z]+\d+")
            bb |= accessions(m["biosample_accession"], r"SAM[A-Z]+\d+")
        label = names[0] if len(names) == 1 else "Multiple recorded labels" if names else "No organism label in linked metadata"
        taxa[label] += 1
        for project in pp:
            projects[project].add(key)
        rows.append((label, key, names, pp, bb, aa, s))
    out = ["# Sequenced isolates and public records", "",
           "Generated from tracked catalogue evidence (not a live database query). One row per reconciled isolate; research exclusions are omitted. Recorded labels are not independently validated taxonomy. Public assembly candidates are not necessarily identical to the selected local assembly. Missing links indicate missing catalogue evidence. See [related publications](PUBLICATIONS.md) and [submission evidence](assembly_submission_summary.tsv).", "",
           "## Recorded taxonomic labels", "", "| Label | Isolate groups |", "|---|---:|"]
    out += [f"| {cell(k)} | {v} |" for k,v in sorted(taxa.items(), key=lambda kv: (-kv[1],kv[0]))]
    def repo_links(urls):
        return "; ".join(f"[{u.rsplit(chr(47), 1)[-1]}]({u})" for u in sorted(set(urls))) or "—"

    def run_links(key):
        entries = []
        for r in read_evidence[key]:
            runs = []
            for field, label in (("illumina_sra", "Illumina"), ("ont_sra", "Nanopore")):
                for a in sorted(accessions(r[field], r"SRR\d+")):
                    runs.append(f"{label}: [{a}](https://www.ncbi.nlm.nih.gov/sra/{a})")
            if runs:
                entries.append("; ".join(runs) + f" ([source]({r['evidence_url']}))")
        return "; ".join(entries) or "—"

    out += ["", "## BioProjects", "", "Counts are distinct isolate associations per project; an isolate may occur in multiple projects.", "", "Topics are concise descriptions inferred from repository directories and saved organism metadata, not necessarily the official BioProject titles. See [topic evidence](bioproject_topics.tsv).", "", "| BioProject | Project topic | Isolates | Companion research |", "|---|---|---:|---|"]
    out += [f"| {links([k], 'bioproject')} | {cell(topics.get(k, 'Topic not recorded'))} | {len(v)} | {repo_links(related[k])} |" for k,v in sorted(projects.items())]
    out += ["", "## Isolate catalogue", "", "Companion read runs are documented in [companion_read_runs.tsv](companion_read_runs.tsv). These identify reads used in the linked studies or workflows, not necessarily the reads used for every local assembly. Blank fields mean no run documented in this source.", "", "| Isolate | Recorded organism labels | Reviewed taxonomy | BioProject | BioSample | Public assembly candidates | Analysis status | Related publications | Companion read runs |", "|---|---|---|---|---|---|---|---|---|"]
    for _,key,names,pp,bb,aa,s in sorted(rows,key=lambda x:(x[0],x[1])):
        fields = [key, "; ".join(names) or "Not recorded", "; ".join(reviewed[key]) or "Not reviewed", links(pp,"bioproject"), links(bb,"biosample"), links(aa,"datasets/genome"), s["analysis_recommendation_status"], "; ".join(pubs[key]) or "—", run_links(key)]
        out.append("| " + " | ".join(map(cell,fields)) + " |")
    (ROOT / "GENOME_CATALOGUE.md").write_text("\n".join(out)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
