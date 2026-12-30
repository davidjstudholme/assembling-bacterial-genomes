# Handover for pathovar taxonomy review

[Roadmap](ROADMAP.md) · [Review table](pathovar_review.tsv) · [Catalogue maintenance](CONTRIBUTING.md)

## NCBI submission checkpoint (30 December 2026)

See [correspondence-derived status and actions](docs/ncbi-submission-checkpoint-2026-12-30.md) and [submission tracker](ncbi_submission_status.tsv). Prioritise the NCPPB 2228 chromosome query (reply by **27 January 2027**), NCPPB 481 replicon metadata and the 577/885 plasmid-history query. The 481 Fix request is awaiting response. Resolve the cross-project NCBI account-access blocker for 557 before attempting correction or resubmission. Monitor 840 and 2368 for public release on/after 2 January 2027, then reconcile exact accessions and sequence versions. No new species assignments or assembly preferences are implied.

## Resume here

Start with **NCPPB 1063**. Badel et al. explicitly link the *ricini* pathotype to ICMP 5747. Record the versioned assembly from their PRJNA814626 separately from the repository’s PRJNA1129907 assembly. Determine whether the two holdings agree before extending the published interpretation to the remaining eight records. Next reconcile 1827 and 1061, then the *cassiae* cohort.

As of 13 December 2026 the review table is a literature screen. No new species placement was computed and no reviewed names were entered. The [recorded labels](GENOME_CATALOGUE.md) remain the provenance layer. The [reviewed registry](reviewed_taxonomy.tsv) is the decision layer.

## Reading and extending the table

One row represents one reconciled isolate. The initial selection is the isolate section of the catalogue, filtered to recorded labels containing ` pv. `, plus NCPPB_1061. It excludes project summaries. Blank GCA or alias fields mean missing from this snapshot or review. Check newer deposits before inferring absence.

- `pathotype_match` and `historical_reference` flag matches by collection number. Confirm the collection history before equating DNA stocks. References from Bull are historical starting points.
- `check_other_isolate`, `different_strain`, `species_context` and `transfer_context` refer to group-level literature. They do not establish that a paper analysed this isolate.
- `missing_label`, `same_epithet_check` and `database_usage` flag specific ambiguities explained in the roadmap.
- This manually maintained TSV is separate from the catalogue generator. On refresh compare isolate keys, labels and GCA versions, preserving earlier evidence when labels change. Search blank and species-only records against collection aliases and paper tables as a second pass.

## Source key

| Key | Publication and evidence to extract |
|---|---|
| Badel2026 | [Badel et al.](https://doi.org/10.1007/s40858-026-00789-6), introduction, Table 1 and data availability. Pathotype aliases, type-strain comparisons and proposed *ricini* combination. |
| Constantin2016 | [Constantin et al.](https://doi.org/10.1111/ppa.12461), *X. citri* pv. *rhynchosiae* combination and pathotype listing. |
| Bull2010 | [Bull et al., J. Plant Pathology 92, 551–592](https://www.isppweb.org/SMC_Files/Bull%20et%20al.%202010%20JPP%20List.pdf), *Xanthomonas* entries. Follow combinations and synonyms in both directions. |
| Harrison2023 | [Harrison et al.](https://doi.org/10.3390/taxonomy3010003), strain tables, genome accessions and discussion. Distinguish comparators from transferred pathovars. |
| Studholme2020 | [Studholme et al.](https://doi.org/10.1094/PHYTO-03-19-0098-LE), *musacearum* transfer and *vasculorum* description. |
| Harrison2014 | [Harrison & Studholme](https://doi.org/10.1111/1574-6968.12607), type D strain B386, NCPPB 900. |
| Young2010 | [Young et al.](https://doi.org/10.1111/j.1365-3059.2009.02210.x), species description for *X. dyei*. Verify later pathovar usage separately. |
| Aritua2015 | [Aritua et al.](https://doi.org/10.1093/femsle/fnu055), original Nyagatare designation. See [later evidence](BEAN_XANTHOMONADS.md) for the current database label. |

## Recording a decision

1. Reconcile the strain against [aliases](strain_aliases.tsv), BioSample, collection records and the publication. Record pathotype status separately from species type status. Distinguish a spelling correction from a change of species.
2. Check [analysis recommendations](analysis_assembly_recommendations.tsv), [assembly exclusions](assembly_exclusions.tsv) and [research exclusions](research_exclusions.tsv). Record the actual versioned accession or local file hash. Repeated assemblies of a strain are one biological observation.
3. Search the historical combination, current epithet and alternative strain numbers. Record the paper’s exact proposed name, DOI, table or section and date. Assess species evidence against authenticated type strains. For published ANI, record method and aligned fraction where available. For dDDH include formula and confidence interval. Flag conflicts with phylogeny or collection records. A species match alone cannot assign a pathovar.
4. For an explicit strain-to-paper link, use [isolate_publications.tsv](isolate_publications.tsv) with the actual relationship. For an accepted assignment use the existing fields in [reviewed_taxonomy.tsv](reviewed_taxonomy.tsv) — isolate key, reviewed name, evidence and review date. For an unresolved case leave the reviewed name unset and document the competing interpretations and missing evidence here.
5. Follow [CONTRIBUTING.md](CONTRIBUTING.md). After registry edits run `python3 scripts/generate_genome_catalogue.py` from the repository root and inspect the diff. Check that recorded labels remain intact, proposed names have a traceable source and unrelated isolates have not changed. External archive amendments are a separate decision.
