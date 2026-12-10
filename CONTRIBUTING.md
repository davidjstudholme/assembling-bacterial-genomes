# Maintaining the assembly catalogue

The assembly run catalogue is generated from tracked Hybracter run summaries. It is not yet a comprehensive genome catalogue and does not select a preferred assembly for each isolate.

## Adding a new assembly project

1. Create or reuse a project directory, preferably named with the BioProject accession if known.
2. Preserve the assembly commands, input manifest, software environment and run configuration.
3. Retain the Hybracter `FINAL_OUTPUT/hybracter_summary.tsv`, per-sample statistics and selected assembly files. Keep alternative runs in distinct directories.
4. Inspect and stage the intended records with Git. Raw reads and regenerable intermediates need not be committed.
5. From the repository root, run:

   ```bash
   python3 scripts/generate_assembly_catalogue.py
   git diff -- assembly_runs.tsv
   git add assembly_runs.tsv
   git status -sb
   ```

6. Review the staged files, then commit and push as usual.

The generator requires Python 3.8+ and Git, with no third-party Python packages. It discovers tracked summary files (including newly staged ones) using `git ls-files` and reads their working-tree contents. It validates the records before replacing the root catalogue. It does not change any source summary.

## Interpretation

Each row represents a sample in a particular assembly run. Repeated sample identifiers across runs are intentional. The source summary path and run directory preserve provenance. The historical-name flag merely identifies run paths containing an old, backup or archive name; it does not establish which run is preferred.

The complete field reproduces Hybracter's classification, not NCBI assembly level or independently verified genome completeness. Unknown plasmid counts remain Unknown. BioProject identifiers are inferred only from directory names; blank identifiers require later reconciliation.

This first version does not parse Unicycler or SPAdes results, query NCBI, or resolve multiple assemblies for an isolate. Those are separate future steps.

## First use

After merging the generator, run the command above locally to produce the initial `assembly_runs.tsv`. If a source summary fails validation, inspect the reported file and line before deciding how to handle the discrepancy. Do not silently discard records or alter historical outputs merely to satisfy the generator.
