# Assembling bacterial genomes

This repository brings together bacterial genome assemblies generated across multiple sequencing projects, primarily involving plant-pathogenic bacteria, with a particular emphasis on *Xanthomonas*.

It contains genome sequences, assembly outputs, software logs, provenance information and scripts for cataloguing assemblies, reconciling strain identifiers, comparing alternative assemblies and establishing relationships with publicly deposited genome sequences.

[Exeter 12388](exeter-12388/README.md) links X0146 and P0272 QC and identifies seven samples absent from the long-read reports.

[Materials and Methods guide](SEQUENCING_METHODS.md) compares eight Exeter projects, including [project 10225](exeter-10225/README.md) and its three QC reports.

[Exeter 11203 and 11497](exeter-11203-11497/README.md) documents library wells, sequencing QC and the separate 4350 datasets.

## Start here

[Exeter projects 12037 and 12297](exeter-12037-12297/README.md) provide Illumina and Nanopore QC for 58 catalogue numbers, with caveats for the four replaced assemblies.

[Exeter project 11319 sequencing QC](exeter-11319/README.md) links facility reports to 76 catalogue strain numbers and the separate NCPPB 3005 case.

| File | Purpose |
|---|---|
| [Pathovar roadmap](ROADMAP.md) | Published transfers, historical references and unresolved strain assignments |
| [Taxonomy handover](HANDOVER.md) | [Review table](pathovar_review.tsv), literature sources and how to record decisions |
| [Related research repositories](RELATED_REPOSITORIES.md) | Companion analyses, published genome resources and alternative assembly workflows |
| [Trycycler–Hybracter comparison](PRJNA1280879-musacearum/trycycler_comparison/README.md) | Exact circular sequence comparison for five banana wilt pathogen isolates |
| [Assembly histories](ASSEMBLY_HISTORIES.md) | Selected historical-to-modern assembly comparisons |
| [Bean-associated xanthomonads](BEAN_XANTHOMONADS.md) | Nyagatare (NCPPB 4594), evidence from Brazil and four historical lablab isolates |
| [NCPPB 900 (B386)](NCPPB_900.md) | Harrison and Studholme’s sugarcane isolate, historical draft and verified comparisons between assembly runs |
| [NCPPB 1131 and 1132](NCPPB_1131_1132.md) | Samoan banana isolates, 2011 drafts, alternative Hybracter runs and questions for reanalysis |
| [Published genome reconciliation](PUBLISHED_GENOMES.md) | Historical genome accessions and current catalogue associations |
| [Related publications](PUBLICATIONS.md) | Earlier genome descriptions, taxonomic studies and comparative genomics |
| [Genome catalogue](GENOME_CATALOGUE.md) | Browse sequenced isolates, recorded taxa and public database links |
| [analysis_assembly_recommendations.tsv](analysis_assembly_recommendations.tsv) | Preferred local sequences for downstream analysis, including approved curated assemblies |
| [assembly_submission_summary.tsv](assembly_submission_summary.tsv) | Consolidated evidence of deposits, pending submissions, deferrals and outstanding checks |
| [assembly_runs.tsv](assembly_runs.tsv) | Inventory of original assembly runs, including historical and invalidated records |
| [RESEARCH_EXCLUSIONS.md](RESEARCH_EXCLUSIONS.md) | Precautionary research exclusions on access and benefit-sharing grounds |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Instructions for maintaining the catalogue |

## Current status

[Chromosome rescue documentation and vector illustrations](short-read-first/chromosome-rescue/README.md) — evidence-based schematics for NCPPB 2228 and provisional NCPPB 481 junction analysis.

Catalogue snapshot: 11 December 2026. These counts describe a curated working inventory, not a formally validated reference genome collection.

| Metric | Count |
|---|---:|
| Assembly records | 238 |
| Reconciled isolate groups | 176 |
| Invalidated assembly records | 5 |
| Preferred assembler outputs (8 manual; 157 provisional) | 165 |
| Approved curated analysis assemblies | 1 |
| Isolate groups with selected analysis sequences | 166 |
| Isolate groups awaiting analysis assembly selection | 10 |
| Preferred assembler outputs identical to a public deposit | 65 |
| Preferred assembler outputs with a public exact-subset deposit | 21 |
| NCBI assembly accessions examined | 596 |
| Isolate identifiers awaiting reconciliation review | 0 |

## Finding a genome assembly

Use [analysis_assembly_recommendations.tsv](analysis_assembly_recommendations.tsv) for analysis sequence selection. The report selects an approved curated assembly where available, otherwise a preferred assembler output. Research exclusions override both. A selected sequence is not necessarily complete, contamination-free or appropriate for every biological analysis.

The underlying [assembly_recommendations.tsv](assembly_recommendations.tsv) records assembler preferences, alternatives and review flags. Its statuses are `manual`, `provisional` and `review`. The downstream analysis report distinguishes `approved_curated`, `assembler_preference`, `review` and `research_excluded`.

To identify the selected analysis assembly for NCPPB 4446:

```bash
awk -F '\t' '$1 == "NCPPB_4446" {print $6}' analysis_assembly_recommendations.tsv
```

To list selected analysis FASTA paths:

```bash
awk -F '\t' 'NR > 1 && ($5 == "assembler_preference" ||
    $5 == "approved_curated") && $6 != "" {print $6}' \
    analysis_assembly_recommendations.tsv
```

Paths are relative to the repository root. Review quality, provenance and the accompanying flags before using any selected sequence. The curated NCPPB 2368 assembly and its limitations are documented in [assembly_curation/NCPPB_2368/README.md](assembly_curation/NCPPB_2368/README.md).

## Genome submission assessment
**1 January 2027 GenBank release:** NCBI confirmed SUB16088707 released, listing WGS masters JCHRNZ000000000 (NCPPB 1059), JCHRNY000000000 (NCPPB 1337) and JCHUHI000000000 (NCPPB 151). This closes the release-confirmation item for NCPPB 151. Nucleotide records are release-confirmed by correspondence; current GCA/Datasets propagation still requires independent checking. See [release checkpoint](docs/ncbi-release-2027-01-01-SUB16088707.md), [submission status](ncbi_submission_status.tsv) and [dated release inventory](ncbi_release_2026-12-13.tsv).

**1 January 2027 NCPPB 2228 chromosome rescue:** Approved curated assembly prepared locally: 5,032,161 bp in three replicons, with a dnaA-oriented chromosome and two unchanged plasmids. See the [curation documentation](assembly_curation/NCPPB_2228/README.md). NCBI Fix submission access and replacement upload remain outstanding for SUB16687078.

**31 December 2026 GenBank follow-up — NCPPB 2228:** For SUB16687078 (SAMN42280121), the submitter confirmed that the chromosome contig is not demonstrably contiguous around a circle and may be incomplete because assembly failed to circularise. NCBI has been asked to reopen Fix submission so the assembly can be corrected. NCBI's deadline is 27 January 2027; no corrected sequence, accession assignment or release is confirmed. See [the correspondence checkpoint](docs/ncbi-correspondence-2026-12-31-NCPPB-2228.md) and [submission tracker](ncbi_submission_status.tsv).

**31 December 2026 GenBank follow-up:** The submitter clarified the missing-plasmid queries for NCPPB 577 (SUB16687087; new submission contains the missing circular plasmid) and NCPPB 885 (SUB16687095; contains the missing circular plasmid but also three sequences that are not circular and complete). NCBI has been asked to reopen Fix submission for NCPPB 885 so those three sequences can be removed or corrected. Neither replacement is confirmed released or accessioned; retain the older public assemblies pending corrected public records and sequence comparison. See [the 31 December correspondence checkpoint](docs/ncbi-correspondence-2026-12-31-NCPPB-577-885.md), [dated evidence](ncbi_correspondence_2026-12-31_NCPPB_577_885.tsv) and [submission tracker](ncbi_submission_status.tsv).


**28 December 2026 public metadata observation:** The monitoring report retrieved an indexed NCBI BioProject snapshot (approximately 26 December) for PRJNA1437458 reporting 28 assemblies, 29 WGS masters, 53 BioSamples and 106 SRA experiments. Ten strain-level GCA mappings are recorded in [the dated public assembly observations](ncbi_public_assembly_observations_2026-12-28.tsv), cross-checked against the 13 December correspondence inventory. These are report-derived observations, not a fresh direct retrieval during this repository update. NCPPB 151 remains unresolved; the extra WGS master cannot yet be attributed to it. Individual SRA associations, remaining GCA mappings and local-to-public sequence equivalence remain unverified. No new Vibrio count was established. The five coastal Pseudomonas/Ectopseudomonas mappings are documented in the [related deposits inventory](https://github.com/davidjstudholme/vibrio/blob/main/RELATED_PSEUDOMONAS_DEPOSITS.md).

**30 December 2026 submission checkpoint:** WGS accessions assigned and PGAP automated validation passed for NCPPB 840 and 2368 (scheduled release 2 January 2027; final review pending). Outstanding NCBI queries require action for 2228 (27 January deadline), 481, 577/885 and portal access for 557. See [checkpoint and action list](docs/ncbi-submission-checkpoint-2026-12-30.md) and [assignment evidence](ncbi_accession_assignments_2026-12-28.tsv).

**27 December 2026 release update:** NCBI confirms release of four WGS genomes under [PRJNA742925](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA742925), superseding the [21 December accession and PGAP validation evidence](ncbi_accession_assignments_2026-12-21.tsv). See [release evidence](ncbi_release_2026-12-27.tsv), the [submission tracker](ncbi_submission_status.tsv) and [WGS evidence registry](ncbi_wgs_evidence.tsv).

| Isolate | BioSample | WGS master | Assembly accession reported |
|---|---|---|---|
| NCPPB 2832 | SAMN42278575 | JCIGBU000000000 | GCA_062139415.1 |
| NCPPB 570 | SAMN42488058 | JCIGBV000000000 | GCA_062139417.1 |
| NCPPB 993 | SAMN42278571 | JCIGBW000000000 | Not yet supplied |
| NCPPB 2058 | SAMN42278565 | JCIGBX000000000 | Not yet supplied |

The later generic automated-validation acknowledgment for SUB16681704 does not reverse the specific release notice for 993 and 2058; NCPPB 4347 in the same batch is not listed as released. Public database propagation can take more than a week; wait until at least 3 January 2027 before reporting missing cross-database records. Retrieve all four versioned public assemblies when indexed and compare sequences against local assemblies before establishing equivalence. No taxonomy or assembly preferences were changed. The consolidated submission summary remains a historical 176-isolate snapshot. The analysis recommendation table was regenerated on 1 January 2027 for 234 isolates, including 209 selected analysis sequences and two approved curated assemblies. The submission summary must be regenerated separately after its prerequisites are reconciled.

**13 December 2026 release update:** GenBank correspondence confirms release of 21 Xanthomonas genomes under PRJNA1437458. See [accession-level release evidence](ncbi_release_2026-12-13.tsv). Public GCA identifiers, database propagation and exact sequence equivalence to local assemblies remain to be verified; the catalogue snapshot counts below have not been regenerated.

The [consolidated submission summary](assembly_submission_summary.tsv) combines saved public assembly metadata, exact contig comparisons, BioSample records, WGS accessions, submission correspondence and explicit decisions. It distinguishes evidence of an existing deposit from proof of sequence equivalence. BioSample registration alone is not evidence of genome submission.

Three provisional candidates for new submissions remain in this snapshot:

| Isolate | BioSample | BioProject |
|---|---|---|
| NCPPB 1629 | SAMN42283062 | PRJNA1131443 |
| NCPPB 942 | SAMN57360824 | PRJNA485808 |
| WHRI 8524 | SAMN57360829 | PRJNA485808 |

These require verification of sample identity, raw read associations, assembly quality, permissions and outstanding submission history before submission. Historical submission errors are recorded for six isolates across three batches; current correction status must be checked before any replacement upload. Nine fragmented *X. fragariae* assemblies are prioritised for long-read sequencing. Other deferrals and unresolved assembly comparisons remain documented. The absence of a public record must not be interpreted as permission to create a duplicate submission.

## Research ethics and access and benefit-sharing

Seven WHRI isolates are subject to precautionary research exclusion pending resolution of access and benefit-sharing (ABS) concerns, including concerns relating to the Nagoya Protocol. See [RESEARCH_EXCLUSIONS.md](RESEARCH_EXCLUSIONS.md) and [research_exclusions.tsv](research_exclusions.tsv). They are not among the 176 current isolate groups. The analysis selection and submission summary scripts enforce the registered exclusions for reconciled isolate keys. This does not establish the ABS status of other isolates or prevent arbitrary use of files outside these reports. Check the applicable permissions and benefit-sharing arrangements independently.

## Catalogue and supporting tables

[Slovenian Xcc short-read rescue handover](short-read-first/SLOVENIAN_RESCUE.md): all 30 Slovenian genomes submitted: 22 hybrid genomes queued under SUB16735262, seven Illumina-only WGS drafts under SUB16737994 and single-contig hybrid draft SI-20 under SUB16738035 all received WGS accessions and passed initial and PGAP automated release validation on 24 December 2026 (processing/manual review pending). GenBank explicitly confirmed at 21:32:51 UTC on 24 December that SI-20's release date was changed to 1 January 2028 as requested, superseding the 29 December 2026 setting reported in the PGAP email. The seven-genome and SI-20 embargoes are confirmed until 1 January 2028 or earlier if accession/sequence becomes public. Newly assigned accessions withheld from public GitHub pending release. See [24 December accession assignment evidence](ncbi_accession_assignments_2026-12-24.tsv). See [24 December GenBank acknowledgment inventory](ncbi_genome_acknowledgments_2026-12-24.tsv) and [submission tracker](ncbi_submission_status.tsv).

### Assembly inventory and selection

| File | Description |
|---|---|
| [isolate_reconciliation.tsv](isolate_reconciliation.tsv) | Reconciled isolate groups |
| [strain_aliases.tsv](strain_aliases.tsv) | Reviewed strain identifier mappings |
| [assembly_recommendations.tsv](assembly_recommendations.tsv) | Preferred assembler outputs and outstanding review cases |
| [assembly_preferences.tsv](assembly_preferences.tsv) | Explicit manual assembly preferences |
| [curated_assemblies.tsv](curated_assemblies.tsv) | Approved or candidate curated sequences and provenance |
| [assembly_exclusions.tsv](assembly_exclusions.tsv) | Invalidated assembly records |
| [assembly_run_notes.tsv](assembly_run_notes.tsv) | Run-level provenance and technical issues |
| [isolate_identity_issues.tsv](isolate_identity_issues.tsv) | Historical sample identity concerns and corrective sequencing |
| [assembly_improvement_priorities.tsv](assembly_improvement_priorities.tsv) | Priorities for improved sequencing and assembly |


### December 2026 BioSample registrations

The [22 December BioSample registration inventory](ncbi_biosample_registrations_2026-12-22.tsv) records 51 BioSamples from three NCBI acknowledgments and two new BioProject acknowledgments: PRJNA1582795 (4 Murray Xcc samples), PRJNA1582809 (30 Slovenian Xcc samples), and PRJNA1437458 (17 NCPPB strains). It includes the submitted identifiers and candidate local sequencing-label crosswalk. The submitter confirmed on 22 December that the two Murray spelling discrepancies (S27/527 and LP01/LPO1) were transcription errors in the labels supplied for sequencing. The NCBI names S27 (2) and LP01 (4) are correct; retain original facility labels and local assembly identifiers for provenance. A further BioProject acknowledgment for SUB16731987 confirms the already recorded PRJNA1582795 (not a new project or independent evidence of public release). These registrations are not evidence of SRA or assembly deposition; public visibility and sequence associations have not been independently verified. Keep new NCPPB 2182 registration SAMN66384706 distinct from the historical candidate SAMN42488057 (PRJNA742925); do not assign the new BioSample to an older assembly without verifying read provenance. The [23 December BioSample registration inventory](ncbi_biosample_registrations_2026-12-23.tsv) records the remaining eight NCPPB strains (Pseudomonas) under PRJNA1437286, SUB16733183. All 25 NCPPB labels in Exeter project 12388 now have documented BioSample registrations, 17 Xanthomonas plus eight Pseudomonas. Across the two dated inventories, 59 bacterial samples have registered BioSamples. Public visibility, SRA and genome release remain unverified. The [23 December SRA acknowledgments](ncbi_sra_acknowledgments_2026-12-23.tsv) confirm processed submissions for Murray Xcc and 17 NCPPB Xanthomonas strains (scheduled release 23 December 2026), and Slovenian Xcc (scheduled release 1 January 2028). The NCPPB Xanthomonas acknowledgment lists 34 distinct run objects; platform and BioSample-level mappings are unverified. A later acknowledgment at 22:10 UTC confirms PRJNA1437286, SUB16733183 (8 NCPPB Pseudomonas strains), processed with 16 run objects and scheduled release on 23 December 2026. All 59 bacterial samples are now covered by SRA processing acknowledgments. Public release and individual SRR mappings are not independently confirmed. The [23 December genome submission acknowledgment inventory](ncbi_genome_acknowledgments_2026-12-23.tsv) records NCPPB 4353 (Xanthomonas theicola), SUB16735238, received at 13:50 UTC for GenBank review. Its filename matches the registration for SAMN66384716 under PRJNA1437458; the acknowledgment itself does not specify either accession. No GenBank accession or release confirmation is provided. The same genome receipt inventory records SUB16735906, the short-read assembly of NCPPB 1106 (Pseudomonas syringae pv. tomato), received at 21:10 UTC on 23 December; filename matched to SAMN66395161, PRJNA1437286. GenBank review and accession assignment remain pending. The consolidated submission summary above remains a historical assembly-catalogue snapshot.

### Public deposits and submission evidence

| File | Description |
|---|---|
| [ncbi_assemblies.tsv](ncbi_assemblies.tsv) | Saved public assembly metadata |
| [ncbi_assembly_matches.tsv](ncbi_assembly_matches.tsv) | Local-to-public assembly metadata comparisons |
| [ncbi_sequence_verification.tsv](ncbi_sequence_verification.tsv) | Sequence verification of exact metadata candidates |
| [assembly_submission_comparisons.tsv](assembly_submission_comparisons.tsv) | Exact contig comparisons across assembly, preparation, submission and public sequence files |
| [isolate_biosamples.tsv](isolate_biosamples.tsv) | BioSample and BioProject associations |
| [ncbi_wgs_evidence.tsv](ncbi_wgs_evidence.tsv) | Independently documented WGS deposits |
| [ncbi_submission_status.tsv](ncbi_submission_status.tsv) | Recorded submission evidence and historical status |
| [ncbi_record_issues.tsv](ncbi_record_issues.tsv) | Known assembly record availability issues |
| [submission_deferrals.tsv](submission_deferrals.tsv) | Explicit decisions to defer submission |
| [submitted-assemblies/submission_manifest.tsv](submitted-assemblies/submission_manifest.tsv) | Recovered submission FASTAs and fingerprints |

## Assembly methods

The repository contains assemblies generated using several approaches, including:

- Short-read assembly using Unicycler and SPAdes.
- Hybrid assembly using Unicycler.
- Long-read and hybrid assembly using Hybracter.

Alternative assemblies of the same isolate are retained where available, providing a record of assembly development and enabling comparisons between assembly strategies.

Software versions, assembly parameters and other workflow details are recorded in project-specific output files and logs where available.

### Disk-space management

- [Hybracter ALE SAM cleanup utility](scripts/README_cleanup_hybracter_ale_sams.md):
  safely identify and remove redundant alignment files
  from completed or interrupted Hybracter runs.

## Relationship to NCBI deposits

Many of the genome sequences represented in this repository have been deposited in GenBank.

Public assembly metadata are retrieved from NCBI and compared with local assembly records using strain identifiers, assembly methods and assembly statistics. Where appropriate, candidate matches are further evaluated by comparing their nucleotide sequences.

An exact metadata match does not necessarily establish sequence identity. Sequence verification results are recorded separately.

NCBI metadata represent a saved snapshot and may not reflect subsequent submissions, accession updates or replacements. The repository does not constitute a comprehensive inventory of all publicly available genomes belonging to the represented species.

## Assembly provenance and known limitations

This repository retains historical assembly records, including some unsuccessful or superseded assembly attempts.

Known invalidated assemblies are explicitly documented in [assembly_exclusions.tsv](assembly_exclusions.tsv). These records must not be used in biological analyses.

Run-level technical issues are documented in [assembly_run_notes.tsv](assembly_run_notes.tsv). In particular, an erroneous expected genome size resulted in excessive long-read downsampling in one Hybracter run.

Comparisons between 16 paired assemblies generated using shallow and corrected long-read coverage are summarised in [coverage_comparisons.tsv](coverage_comparisons.tsv). The April 2026 NCPPB 4416 assembly is excluded as an incorrect organism for the intended isolate; the July P765 assembly is selected instead. Historical records are retained for provenance.

For one isolate, NCPPB 4446, additional read-based analysis strongly supports the presence of an approximately 18 kb chromosomal region missing from the shallow-coverage assembly. The supporting analysis is documented [here](coverage_comparisons/NCPPB_4446/README.md).

Assembly completeness, sequence accuracy, contamination, plasmid reconstruction and isolate provenance have not been comprehensively validated for all assemblies.

## Outstanding assembly review

Some isolates have alternative assemblies that differ substantially in sequence content, contiguity or reconstruction of putative plasmids.

Such cases are retained with a `review` recommendation status rather than assigning an unsupported preference.

To list these isolates:

```bash
awk -F '\t' 'NR > 1 && $5 == "review" {
    print $1
}' analysis_assembly_recommendations.tsv
```

## Repository organisation

- Project directories contain assembly sequences, logs and associated outputs.
- Root-level TSV files provide searchable, machine-readable catalogues.
- `scripts/` contains scripts for generating and maintaining the catalogues.
- `ncbi_metadata/` contains retrieved NCBI assembly metadata.
- `coverage_comparisons/` contains supporting assembly comparison results.
- `for-submission/` contains preparation files associated with genome submissions.
- `submitted-assemblies/` contains recovered submission FASTAs and associated manifests and reports.
- `assembly_curation/` records curated assembly provenance.
- `ena_record_recovery/` documents recovery of certain unavailable NCBI Assembly versions from ENA; these recovered records are separate from the current local assembly catalogue.

## Maintaining the catalogue

Detailed instructions for adding assemblies, regenerating catalogues, reviewing strain identifiers, updating NCBI metadata, verifying sequence matches and recording assembly preferences are provided in [CONTRIBUTING.md](CONTRIBUTING.md).

The catalogue is designed to be updated as additional genome assemblies and supporting evidence become available.

## Maintainer

David J. Studholme  
University of Exeter, United Kingdom

---

[David J. Studholme](https://github.com/davidjstudholme) · [Research catalogue](https://github.com/davidjstudholme/davidjstudholme/blob/main/RESEARCH_CATALOGUE.md)
