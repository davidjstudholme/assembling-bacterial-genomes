# Hybracter chromosome polishing QC

For completed Hybracter 0.12.0 runs with the retained supplementary outputs. Requires Python 3, minimap2, Prodigal and optionally base R. No read mapping or SAM files are generated. Run sequentially (minimap2 defaults to two threads).

From a project directory, with this toolkit stored at the repository root in `polishing-qc/`:

```bash
python ../polishing-qc/run_qc.py hybracter-hybrid --out polishing-qc/results-v1 --sample 10
# Full run, separate output directory
python ../polishing-qc/run_qc.py hybracter-hybrid --out polishing-qc/results-all
Rscript ../polishing-qc/plot_qc.R polishing-qc/results-all
```

Use fresh output directories for each run; existing named outputs can be overwritten. Input assemblies are never modified. Sample IDs are taken from FINAL_OUTPUT/hybracter_summary.tsv; only Complete=True samples with all four chromosome FASTAs and ALE scores are analysed. Plasmids and incomplete assemblies are excluded. Review skipped.tsv. Software versions and Prodigal logs are retained.

## Outputs and interpretation

- stage_metrics.tsv: sequence SHA256 (uppercase sequence, ignoring FASTA headers/wrapping), chromosome length, ALE score and Prodigal metrics. Protein lengths exclude terminal stop symbols. Prodigal uses single-genome mode and genetic code 11 at each stage. Short proteins are defined descriptively as <100 aa, not necessarily erroneous.
- pairwise_changes.tsv: successive changes and direct Medaka 2 to Pypolca comparison. Positive ALE change indicates better fit to the reads, not independent proof of accuracy. ALE per Mb does not correct for read depth. Exact sequence identity is checked before alignment. Nonidentical sequences are aligned using minimap2 asm5 with long cs tags. Only single forward end-to-end primary alignments are counted; unresolved alignments have blank variant counts, not zeros. Rotations, reverse complements, split alignments and terminal differences may require separate investigation. Indel counts are alignment-dependent, and nontriplet indels are not necessarily coding frameshifts. Insertions/deletions are relative to the earlier assembly.
- polishing_qc.pdf: paired changes in ALE and gene prediction metrics, and net short-read ALE change.

## Validation and limitations

Start with sample 10 of xcc-slovenia. Its reported ALE scores are identical from Medaka 2 through Pypolca, but Medaka 1 and 2 differ in predicted CDS counts despite Hybracter reporting zero differences. Inspect SHA256 and independent alignment counts. Do not treat Hybracter comparison summaries as ground truth. Investigate unresolved alignments before summarising variant counts. Prodigal metrics are proxies; confirm putative rescued genes at individual loci. The same reads used for polishing underlie ALE, so independent truth is unavailable. This workflow does not yet implement homopolymer context, BUSCO, locus-level gene rescue or k-mer QV. Pre-polish ALE and plasmid polishing are outside this initial scope.

Keep scripts and documentation in Git; avoid committing bulk FASTA/protein outputs unless intentional. Retain small TSVs and figures as appropriate. Record exact command, input run and software versions in project notes.
