# Maintaining the assembly catalogue

The assembly run catalogue is generated from tracked Hybracter run summaries and original Unicycler and SPAdes assembly FASTA files. It is not yet a comprehensive genome catalogue and does not select a preferred assembly for each isolate.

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

The generator requires Python 3.8+ and Git, with no third-party Python packages. It discovers tracked source files (including newly staged ones) using `git ls-files` and reads their working-tree contents. It validates the records before replacing the root catalogue. It does not change any source summary or FASTA file. Named FASTA aliases and submission copies are not counted as independent Unicycler runs.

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
