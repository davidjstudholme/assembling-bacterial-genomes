# December 2026 Unicycler catalogue integration

## State and source evidence

The root `assembly_runs.tsv` previously contained 290 tracked-source assembly
records (209 Hybracter, 72 Unicycler, 9 SPAdes). The supplementary
`results/dec26_unicycler_inventory.tsv` records 12 **original Illumina-only
Unicycler assembly runs** and seven **curated filtered Slovenian variants**.
Only the 12 original runs belong in the assembly-run catalogue. The filtered
variants are not independent assembly runs.

`scripts/generate_assembly_catalogue.py` now loads the tracked inventory and
registers its 12 `original_unicycler_run` rows as
`assembly_variant=external_untracked`. Their recorded counts, lengths, N50,
GC and other statistics come from the frozen manifest, **not** from the
optional working-tree FASTAs.

**Important:** `assembly_fasta` is deliberately empty for these records.
The paths and SHA-256 fingerprints of the original files are preserved in
`results/dec26_unicycler_inventory.tsv`. This prevents clean clones from
mistaking absent local FASTAs for selectable analysis sequences. The
`read_mode=short_only` label follows the documented Illumina-only
provenance. Do not turn those rows into preferred FASTA references until
a sequence-distribution and checksum-validation strategy has been implemented.

The seven Slovenian filtered sequences have been verified as exact
contig-subsets of the original Unicycler assemblies. Their prepared NCBI
submission FASTAs match the filtered sequence multisets exactly (independent
of headers and contig order), as documented in
`results/slovenian_submission_identity.tsv` and reproduced by
`scripts/audit_slovenian_submission_sequences.py`. This does **not**
verify eventual accessioned GenBank records.

Five NCPPB/Murray Unicycler rescues have 100% CheckM2 estimated completeness,
documented in `results/rescue_checkm2_quality.tsv`; this does not imply
closed or error-free genomes. Murray 527's original contaminated Hybracter
run remains explicitly excluded in `assembly_exclusions.tsv`, and SI-20
remains a one-contig assembly with chromosome circularity not established.

## Regenerate and validate

From the repository root, after `git pull --ff-only`:

```bash
python3 scripts/generate_assembly_catalogue.py
python3 scripts/reconcile_strain_identifiers.py
python3 scripts/recommend_preferred_assemblies.py
```

Expected catalogue after manifest integration: **302 assembly-run records**,
consisting of 209 Hybracter, 84 Unicycler and 9 SPAdes. The catalogue should contain **234 isolate groups**. Five NCPPB/Murray
rescue runs correspond to previously catalogued isolates; the seven
Illumina-only Slovenian runs add seven previously absent, project-local
isolates (S3, S5, S6, S8, S30, S31 and S32). These seven identifiers
are explicitly retained in `strain_aliases.tsv`, avoiding unsupported
collection-level identity assignments. A further 7 filtered variants are recorded *only* in
the supplementary manifest.

Validate with TSV-aware code, not by interpreting trailing tabs as corrupted
fields. Only stage and commit the regenerated reports after reviewing
detailed diffs and checking the historical review decisions, excluded
Murray 527, and all five incomplete Hybracter rescue cases.

This is a metadata integration, not a signal that the local FASTAs are
published, downloadable or automatically eligible as preferred assemblies.


## Checksum-verified local FASTA availability (December 24, 2026)

The script `scripts/check_dec26_local_availability.py` independently checks
each of the **19** manifest entries against the original file-byte SHA-256
and recomputed FASTA statistics (length, contigs, N50, L50, longest contig,
GC content, ambiguity count, plus circular tags for original Unicycler outputs).

```bash
python3 scripts/check_dec26_local_availability.py --self-test
python3 scripts/check_dec26_local_availability.py
column -t -s $'\t' short-read-first/local-reports/dec26_sequence_availability.tsv
```

Results are intentionally local and ignored by Git:
`short-read-first/local-reports/dec26_sequence_availability.tsv`.
Missing FASTAs receive `missing`, changed files receive
`checksum_mismatch`, metric inconsistencies receive `stats_mismatch`,
and files passing both checks receive `verified`.

The five NCPPB/Murray rescues are cross-checked against the committed
CheckM2 record (genome length, contig count, N50, completeness and
contamination). If locally verified, they are marked
`candidate_for_manual_review`, **not** automatically selected.
Do not confuse CheckM2 predicted completeness with closure or absence
of strain/sequence contamination. This report does not change
`assembly_runs.tsv`, `isolate_reconciliation.tsv`,
`assembly_recommendations.tsv`, or any NCBI files. It does not
download FASTAs or make them available to a fresh clone. Curated
Slovenian variants remain derivatives, not independent assembly runs.

The next potential improvement is a separate, explicitly approved
selection layer for choosing locally verified rescue FASTAs. Keep
the version-controlled main catalogue deterministic across machines.
