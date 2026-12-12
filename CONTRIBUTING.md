# Maintaining the assembly catalogue

The assembly run catalogue is generated from tracked Hybracter run summaries and original Unicycler and SPAdes assembly FASTA files. Separate derived reports reconcile isolate identities, select preferred assembler outputs and curated analysis sequences, and summarise public deposits and submission evidence. The catalogue is a working research inventory, not an independently validated reference collection.

## Routine catalogue regeneration

Run from the repository root with Python 3.9 or later and Git available. NCBI Datasets is required for refreshing metadata or downloading public genome FASTAs. The following workflow assumes manually maintained registries have been reviewed, intended source files are tracked (or staged), and the working tree is synchronised with GitHub. Inspect any local changes before pulling.

1. Regenerate the local assembly inventory and strain reconciliation:

   ```bash
   python3 scripts/generate_assembly_catalogue.py
   python3 scripts/reconcile_strain_identifiers.py
   ```

2. Retain the saved NCBI metadata snapshot for an offline rebuild, or run `python3 scripts/update_ncbi_metadata.py` to refresh it. Do not treat a failed retrieval as evidence of absence. A metadata refresh may introduce additional required public genome FASTAs.

3. Regenerate candidate matches:

   ```bash
   python3 scripts/match_ncbi_assemblies.py
   python3 scripts/compare_submission_sequences.py --missing-accessions
   ```

   Review missing accession numbers, check research restrictions before downloading, and obtain eligible public genome FASTAs with NCBI Datasets (`datasets download genome accession ... --include genome`). Extract into `ncbi_sequence_verification/` without overwriting unrelated cached files. Each accession must have exactly one version-matched genomic FASTA under `ncbi_dataset/data/<accession>/`. Check again for missing files before proceeding. The comparison script reports missing public candidates; separately ensure all exact-metadata candidates required by the verification script are available.

4. Regenerate sequence verification and recommendations, in this order:

   ```bash
   python3 scripts/verify_ncbi_sequences.py
   python3 scripts/recommend_preferred_assemblies.py
   python3 scripts/recommend_analysis_assemblies.py --self-test
   python3 scripts/recommend_analysis_assemblies.py
   ```

5. Regenerate submission comparisons and the consolidated assessment:

   ```bash
   python3 scripts/compare_submission_sequences.py --self-test
   python3 scripts/compare_submission_sequences.py
   python3 scripts/summarise_submission_status.py --self-test
   python3 scripts/summarise_submission_status.py
   ```

6. Review the output, warnings and changes before committing:

   ```bash
   git diff --stat
   git diff --check
   git status -sb
   ```

   Check isolate counts, eligibility, selected sequence paths, public accession versions, pending submission categories and the submission shortlist. Stage only intended source records, registries and derived reports. Update the dated statistics in README.md when the snapshot changes. Do not proceed to dependent steps after a failed command. A failed regeneration can leave an older report in place.

The saved public metadata and cached public FASTAs are not a live view of NCBI. Refreshing metadata is a separate operation from regenerating the reports. A change only to submission correspondence or deferral decisions normally requires only regeneration of the submission summary, provided its other inputs remain current. Changes to research exclusions require regeneration of the analysis recommendations and submission summary; review other workflows and input caches independently.

## Inputs and derived reports

Maintain the source registries directly; regenerate the derived reports with the scripts rather than editing report rows manually. Preserve original assembly files, submission filenames and historical evidence. Use canonical reconciled isolate keys and record the source and date of each substantive decision.

| Maintained input | Purpose |
|---|---|
| `strain_aliases.tsv` | Project-scoped sample identifier mappings |
| `assembly_preferences.tsv` | Explicit selection of an eligible assembler output |
| `assembly_exclusions.tsv` | Run/sample-level invalidations |
| `assembly_run_notes.tsv` | Technical provenance |
| `curated_assemblies.tsv` | Candidate, approved or rejected curated sequences and validation fingerprints |
| `isolate_biosamples.tsv` | BioSample associations and search evidence; multiple samples per isolate may be legitimate |
| `ncbi_wgs_evidence.tsv` | Independently established WGS deposits |
| `ncbi_submission_status.tsv` | Dated evidence of genome submissions and portal observations |
| `ncbi_record_issues.tsv` | Known public assembly record availability issues |
| `submission_deferrals.tsv` | Explicit decisions and prerequisites for reconsideration |
| `assembly_improvement_priorities.tsv` | Planned sequencing or assembly improvements |
| `isolate_identity_issues.tsv` | Sample identity concerns and corrective sequencing evidence |
| `research_exclusions.tsv` | Precautionary research exclusions |
| `submitted-assemblies/submission_manifest.tsv` | Recovered submission-file provenance and checksums |

The principal derived reports are `assembly_runs.tsv`, `isolate_reconciliation.tsv`, `ncbi_assemblies.tsv`, `ncbi_assembly_matches.tsv`, `ncbi_sequence_verification.tsv`, `assembly_recommendations.tsv`, `analysis_assembly_recommendations.tsv`, `assembly_submission_comparisons.tsv` and `assembly_submission_summary.tsv`. The coverage comparison report is maintained separately as described below.

## Selecting sequences for research

Use `analysis_assembly_recommendations.tsv` rather than the assembler-only report for downstream sequence selection. The analysis selector validates approved curated FASTAs against their registered content fingerprint, contig count and length. Research exclusions override both curated and assembler preferences. An excluded isolate has no preferred analysis FASTA.

Consult [RESEARCH_EXCLUSIONS.md](RESEARCH_EXCLUSIONS.md) and `research_exclusions.tsv` before adding, downloading, comparing, sharing or submitting material. The analysis selector and submission summary enforce restrictions by reconciled isolate key; other scripts and external workflows do not universally enforce them. Check aliases, sample provenance and permissions independently. Do not recover suppressed datasets for redistribution. Do not publish private correspondence, confidential permit details or suppressed sequence data. Research exclusions are distinct from assembly invalidations and submission deferrals. Removing a restriction requires documented clearance, not a new assembly or public accession.

## Maintaining submission evidence

A BioSample registration or SRA record does not establish a genome submission. An independently identified WGS record establishes deposit evidence but not sequence identity with a particular local assembly. Preserve the specific BioSample, BioProject and accession relationships, especially when multiple datasets exist for one strain. Do not assume that an assigned accession has been publicly released. Record dated historical portal observations separately from current status, and leave unknown fields unknown. Preserve historical error notifications without assuming they remain unresolved; check the existing submission before creating a replacement. For an NCBI batch requiring correction, follow the instructions for the existing SUB identifier and retain the required original filename.

The exact contig comparison script compares eligible assembler outputs, preparation files, recovered submissions and downloaded public genomes as sequence multisets. It verifies recovered submission file hashes and content fingerprints. A public exact subset means every deposited contig is present in the local sequence multiset, preserving multiplicity and orientation; it does not by itself establish the reason for omitted contigs. No exact contig match does not imply absence of nucleotide homology.

The submission assessment uses the assembler preference for existing sequence comparison relationships and includes the separate analysis preference. These are intentionally distinct: a curated analysis choice does not automatically establish a public sequence match. Explicit exclusions and deferrals take precedence in the assessment; positive deposit evidence remains visible in its supporting columns. Historical identity issue records outside the current catalogue may produce warnings and should be retained. Review conflicts between evidence sources rather than assuming that the assessment category alone settles submission history.

To extract provisional new submission candidates from the regenerated summary:

```bash
python3 - <<'PY'
import csv
with open("assembly_submission_summary.tsv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row["assessment_category"] in {
            "candidate_pending_submission_checks",
            "no_public_or_submission_evidence",
        }:
            print(row["isolate_key"], row["biosample_accessions"],
                  row["assessment_category"], sep="\t")
PY
```

This is a triage list, not authorisation to submit. Verify identity, raw-read associations, assembly quality, applicable permissions and existing submission history first. Pending releases, historical submission errors, unresolved preferences and explicit deferrals have separate categories or evidence fields.

## Adding a new assembly project

1. Create or reuse a project directory, preferably named with the BioProject accession if known.
2. Preserve the assembly commands, input manifest, software environment and run configuration.
3. Retain the Hybracter `FINAL_OUTPUT/hybracter_summary.tsv`, per-sample statistics and selected assembly files. For Unicycler retain the original `<sample>.unicycler/assembly.fasta` and `unicycler.log`. Use `<sample>.unfiltered.unicycler/` for unfiltered runs. For SPAdes retain `<sample>.spades/contigs.fasta`, `scaffolds.fasta`, `spades.log` and `params.txt` where available. Only the final contigs are catalogued as an assembly run; scaffolds and intermediate k-mer outputs are excluded. Keep alternative runs in distinct directories.
4. Inspect and stage the intended records with Git. Raw reads and regenerable intermediates need not be committed.
5. From the repository root, run:

   ```bash
   python3 scripts/generate_assembly_catalogue.py
   git diff -- assembly_runs.tsv
   git add assembly_runs.tsv
   git status -sb
   ```

6. Review the staged files, then commit and push as usual.

The inventory generator requires Python 3.8+ and Git, with no third-party Python packages; use Python 3.9+ for the complete workflow. It discovers tracked source files (including newly staged ones) using `git ls-files` and reads their working-tree contents. It validates the records before replacing the root catalogue. It does not change any source summary or FASTA file. Named FASTA aliases and submission copies are not counted as independent Unicycler runs.

## Interpretation

Each row represents a sample in a particular assembly run. Repeated sample identifiers across runs are intentional. The source summary path and run directory preserve provenance. The historical-name flag merely identifies run paths containing an old, backup or archive name; it does not establish which run is preferred.

The complete field reproduces Hybracter's classification, not NCBI assembly level or independently verified genome completeness. Unknown plasmid counts remain Unknown. BioProject identifiers are inferred only from directory names; blank identifiers require later reconciliation.

## FASTA-derived metrics

N50 and L50 use all contigs, without a length cutoff. GC percentage uses only A, C, G and T in the denominator; ambiguous_bases counts all other valid IUPAC DNA bases, including N. n_bases counts N alone. Unicycler circular_contigs counts explicit circular=true header tags, not independently verified circularity. For Hybracter the field is blank unless all contig headers explicitly mark circular status. Original Hybracter length, count and longest-contig summary values are retained; discrepancies with FASTA statistics produce warnings and require review. A missing untracked historical final FASTA is reported and sequence-derived metrics remain blank. Hybracter-only summary fields remain blank for Unicycler. An empty assembly_variant does not imply read filtering was performed.

SPAdes circularity is left blank, and Hybracter-specific fields are not populated. This version does not query NCBI or select preferred assemblies. Those are separate future steps.

## First use

After merging the generator, run the command above locally to regenerate the `assembly_runs.tsv`. If a source summary fails validation, inspect the reported file and line before deciding how to handle the discrepancy. Do not silently discard records or alter historical outputs merely to satisfy the generator.

## Reconciling strain identifiers

After regenerating assembly_runs.tsv, run:

```bash
python3 scripts/reconcile_strain_identifiers.py
```

The generated isolate_reconciliation.tsv is a provisional grouping, not a definitive biological catalogue. Simple NCPPB and WHRI punctuation/case variants are standardised automatically, retaining leading zeros and WHRI letter suffixes. Matching collection identifiers are grouped across projects, but this does not verify sample provenance or rule out mislabelling.

Other identifiers are scoped to their project. Review strain_aliases.tsv, whose rows are keyed by project_directory and original sample_id. Pending candidates are never applied automatically. Set status to approved only after checking the input manifest or culture collection records and record evidence in note. Approved targets must be canonical NCPPB or WHRI identifiers. Set status to retain for a reviewed project-local identifier. New non-standard identifiers without a mapping remain pending and appear in the report. Never alter original assembly sample IDs just to achieve a match.

The reconciliation report counts all assembly runs, including historical runs; it does not select preferred assemblies or infer public accessions. Review both the alias table and report before committing changes.

## Recommending primary assemblies

After regenerating the assembly and reconciliation reports, run:

```bash
python3 scripts/recommend_preferred_assemblies.py
```

The generated assembly_recommendations.tsv distinguishes provisional candidates, unresolved review cases and manual choices. The automated rules favour an available FASTA, exclude severely truncated unsuccessful Hybracter runs from candidate selection (less than 70% of the largest available assembly), and may recommend a Hybracter-complete assembly over verified short-read-only Unicycler alternatives when lengths are within 10% and N50 is at least twice as large. These are provisional triage heuristics, not validated completeness or accuracy thresholds. All other ambiguous comparisons remain for review. Length disagreement above 10% of the largest assembly is flagged, including non-invalidated historical summary-only records. A single available sequence does not establish quality.

The assembly_runs.tsv read_mode column and the recommendation report use the same shared parser to infer Unicycler read mode from logged invocations, including unicycler-runner.py. Values are short_only, hybrid, long_only or unknown. Conflicting invocations in an appended log remain unknown. Hybracter and SPAdes read modes remain unknown until their input provenance is explicitly parsed; assembler name alone does not establish read mode. Hybrid Unicycler alternatives are flagged for review, reflecting the maintainer's experience that they can perform better at low long-read coverage. No universal coverage threshold is assumed. For Unicycler FASTA files, explicitly circular contigs at most 100 kb long are listed for accessory-element review. This is a screening cutoff, not a plasmid definition; these elements may already exist in the preferred assembly, and their sequence identity and circularity need checking. No sequence is appended, removed or declared absent automatically.

Record a manual preference in assembly_preferences.tsv with the isolate_key, exact run_directory, sample_id and supporting note. Manual choices override automated candidates, but flags remain visible. Review sequence accuracy, contamination, completeness, coverage, accessory sequences and accession provenance independently. Alternative FASTA paths remain in the report and all original run records are retained.

## Invalidated assemblies

The manually maintained assembly_exclusions.tsv identifies invalidated runs by exact run_directory and original sample_id, with a reason, evidence and decision date. On 11 December 2026 the maintainer confirmed that four historical Project_12297/hybracter-hybrid.old records (NCPPB_2511, NCPPB_2915, NCPPB_2924, NCPPB_4430) resulted from mismatched long- and short-read strain identities at the sequencing facility. The chimaeric assemblies were deleted and replaced with correctly matched assemblies. Do not reassign these erroneous assemblies to other strains.

Regenerate assembly_runs.tsv after changing exclusions. Its assembly_status and exclusion_reason columns explicitly identify invalidated records; not_invalidated does not mean independently quality-validated. The inventory and isolate reconciliation retain historical labelled records for audit purposes, not as evidence that their sequences belong to the named isolate. Recommendation counts distinguish total, eligible and invalidated records. Invalidated runs cannot be selected automatically or manually, contribute to length disagreement, or appear among alternative FASTA paths or circular-contig candidates. Unknown or duplicate exclusion keys cause an error. For any separate biological analysis or assembly benchmarking, filter assembly_status == not_invalidated before comparing runs. This is a mandatory eligibility filter, not a sufficient quality-control criterion.

## Retrieving deposited assembly metadata

With NCBI Datasets CLI installed and network access, run:

```bash
python3 scripts/update_ncbi_metadata.py
```

The script derives distinct BioProjects from assembly_runs.tsv and queries public GenBank assemblies, requesting all available accession versions. It saves original JSON Lines reports in ncbi_metadata/ (one per queried project), a retrieval manifest recording CLI version and report counts, and a combined ncbi_assemblies.tsv keyed by versioned GCA accession. Queried projects and reported assembly BioProject are separate fields. Missing metadata remain blank. Paired assembly accessions are retained when reported. An accession appearing in multiple queries is counted once, without collapsing distinct versions. All queries are staged before output replacement; failed or empty queries stop the update rather than silently treating missing results as absence of deposited genomes. The manifest defines the current query set; older raw reports may remain in the directory if projects are removed.

This is an inventory of public metadata returned by the selected project queries, not proof of ownership, completeness of submission history or a match to a local FASTA. Projects with unknown BioProject identifiers and submissions outside queried projects require separate investigation. Metadata extraction follows the [NCBI genome assembly report schema](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-reports/genome-assembly/). Review the raw reports and generated table before committing. Do not automatically modify assembly preferences on the basis of retrieval alone.

The parser accepts both snake_case CLI reports (including Datasets 18.42.0) and camelCase reports. The original 25 TSV columns retain their positions; current_accession and five CheckM fields are appended. CheckM metrics describe the deposited assembly report, not necessarily a local assembly. Missing values remain blank, and the script rejects a table with entirely missing organism names, assembly levels or total sequence lengths. It prints field population counts for review.

To regenerate the TSV from the saved raw reports without downloading anything:

```bash
python3 scripts/update_ncbi_metadata.py --from-cache
```

Cache mode checks the manifest's query scope and record counts against the saved JSONL files and preserves those files and the original manifest unchanged. It does not check for newer NCBI records. Run without --from-cache when refreshing public metadata.

## Comparing deposited and local assemblies

Run `python3 scripts/match_ncbi_assemblies.py` after regenerating local and NCBI inventories. A known remaining limitation is that multiple distinct collection identifiers in public metadata may be reported as conflicting even when their equivalence is documented (for example NCPPB 4416 / WHRI 8475). A July 2026 Fera assembly without a BioProject in its directory name may also have unknown local project agreement; consult the BioSample registry. Do not relax identity checks globally. The output ncbi_assembly_matches.tsv includes one row per accession/candidate-run pair, or one placeholder row when no candidate exists. Counts printed by the script are per accession, not per comparison row. Canonical NCPPB and WHRI identifiers and approved local aliases define candidate groups. Unprefixed numbers and conflicting collection identifiers are not automatically reconciled. Explicit exclusions apply before matching. A unique exact metadata match requires a single candidate with the same principal assembler (first named in the NCBI method string), total length, contig count and contig N50. Missing metrics cannot constitute exact matches. Differences are local minus deposited; project agreement is reported independently and not required for a match. Inspect project discrepancies, BioSample and sequence provenance before accepting a match. Distinct accession versions remain separate; exact metadata matches do not prove sequence identity. The report does not alter recommendations or preferences.

## Verifying deposited sequence content

Download the current exact-metadata candidate accessions with NCBI Datasets, using --include genome, and extract into ncbi_sequence_verification/ so each versioned accession has a single *_genomic.fna file under ncbi_dataset/data/. The directory is ignored by Git; deposited genomes can be downloaded again. Run:

```bash
python3 scripts/verify_ncbi_sequences.py
``

The root ncbi_sequence_verification.tsv contains one row per exact candidate pair, including both candidates for ambiguous metadata matches. Explicit invalidations and stale local paths are checked again. Missing or malformed FASTAs stop the run before replacing the report. Exact sequence comparisons ignore headers, line wrapping, case and contig order but preserve multiplicity. Reverse-complement equivalence is reported separately. Rotation equivalence is also screened exactly, but reported as circularity unverified: rotation is biologically appropriate only for circular replicons and FASTA sequences alone cannot establish topology. Different length distributions and other sequence differences are distinguished, not aligned or quantified. SHA-256 content fingerprints are computed from the sorted list of per-contig sequence SHA-256 digests, joined with newlines; these preserve orientation and starting coordinates but ignore header and order. They are not hashes of the original file bytes. No assembly preferences or source sequences are altered. The report verifies the downloaded local copies, not independent sample identity or assembly accuracy.

## Incorporating deposited sequence evidence in recommendations

After updating the local catalogue, NCBI metadata, candidate matches and sequence verification report, run `python3 scripts/recommend_preferred_assemblies.py`. The three NCBI reports are now required inputs. Current status refers to the saved NCBI metadata snapshot, not a live lookup. Explicit invalidation remains mandatory and manual preferences take precedence. For automatic deposited evidence, the local and reported BioProject must agree; exact metadata criteria must be satisfied. Full identical sequence multisets take precedence over unique exact metadata matches. Local content hashes are recomputed against saved verification fingerprints; changed local sequence content stops the update. Reverse-complement or rotation-only evidence and failed sequence comparisons require review rather than being promoted by metadata alone. If multiple verified runs have the same fingerprint, choose a nonhistorical representative first, then lexicographically by run directory and sample ID; this is a deterministic bookkeeping choice, not proof of submission-file provenance. Distinct verified sequence fingerprints require review. Existing review flags are retained. The three appended columns record preferred current NCBI accessions, evidence type and equivalent alternative FASTA paths. A deposited match supports a provisional preference, not independent accuracy or completeness validation. Refresh all matching and verification reports after changes to source data or NCBI metadata before regenerating recommendations.

## Run-level provenance notes

The manually maintained `assembly_run_notes.tsv` records run-specific experimental or processing context using exact `run_directory` values, a note type, date and evidence. Notes are descriptive and do not change eligibility or override assembly preferences. The shallow-coverage Hybracter run in PRJNA1437458 arose from an unintended tenfold underestimate of expected genome size, which affected long-read downsampling. It is not an invalidated run. Retain its assemblies for comparison with corrected-parameter runs; do not assume deliberate experimental downsampling, sequence identity, or superior accuracy of higher-coverage assemblies. Existing sequence-verified deposited assembly choices remain unchanged unless explicitly reviewed. Consult the notes table alongside the assembly catalogue; it is not automatically joined to generated reports.

## Comparing corrected and shallow-coverage Hybracter runs

Run `python3 scripts/compare_coverage_assemblies.py` with MUMmer's nucmer and dnadiff on PATH. The script uses the documented shallow-run note, reconciled identities and eligible Hybracter runs from the same project. It checks that alternative runs have higher reported longest-contig coverage; this is a pairing heuristic, not proof of matching read inputs. Multiple corrected candidates must have identical sequence fingerprints before a deterministic representative is selected. Both FASTAs and their content fingerprints, tool version and individual report paths are recorded. All pairs are rerun, including the pilot. Individual outputs go under coverage_comparisons/<isolate_key>/comparison.* and the combined coverage_comparisons.tsv is replaced only after successful parsing of every pair. Reference is the corrected-parameter assembly and query the shallow assembly. Neither is ground truth. Reciprocal aligned percentages are calculated from unrounded base counts; one-to-one identity is taken from the rounded dnadiff report. SNP/indel counts are reported in both columns as emitted, not summed across sides. Structural feature estimates can reflect circular origins, repeats and fragmented alignments; inspect alignment outputs before claiming rearrangements. No preferred assemblies are changed. Retain the root TSV and individual .report files; other generated intermediates need not be committed.


## Public-facing genome catalogue

Run `python3 scripts/generate_genome_catalogue.py` from the repository root after refreshing the underlying catalogues. Maintain `reviewed_taxonomy.tsv` only with evidence-backed reviewed assignments and `isolate_publications.tsv` with explicitly documented strain-to-paper associations. Do not infer exact assembly equivalence from publication association. Review the generated diff before committing.

Maintain `bioproject_topics.tsv` with concise project topics and evidence; these are descriptive labels, not necessarily official BioProject titles. Regenerate the catalogue after changes.

Maintain `published_genomes.tsv` as an independent literature-derived inventory. Do not add historical accessions to preferred-assembly evidence without sequence comparison. Resolve ambiguous strain identifiers before linking them to reconciled keys.

Maintain `companion_read_runs.tsv` with strain-level run associations from tracked companion workflows or manifests, including an evidence URL and explicit scope. Do not infer identical raw-read provenance for all assembly runs from shared strain identifiers. Refresh the generated catalogue after updates. Related repository links are drawn from `related_repositories.tsv`.
