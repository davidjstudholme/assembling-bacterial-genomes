# Gene-prediction consequences of Illumina polishing

Run the existing sequence-level QC first, then from the repository root:

~~~bash
python3 scripts/compare_polishing_gene_predictions.py   si-dec-2026/polishing-qc/results-all   --out si-dec-2026/polishing-qc/results-all/gene_prediction_changes.tsv
~~~

The script requires only Python 3 (standard library). Inputs are existing `stage_metrics.tsv` and `pairwise_changes.tsv`. It compares the **Medaka round 2** chromosome against the **Pypolca** chromosome, producing net changes in predicted CDS counts, total predicted protein residues, and numbers of predicted proteins shorter than 100 amino acids. It joins the sequence alignment edits and ALE score change for context. Missing/unresolved comparisons are explicitly flagged.

### Results (23 Slovenian chromosomes; 21 December 2026)

- Net Illumina changes were found in 18/23 chromosome sequences: 7 substitutions, 1 single-base insertion event and 24 deletions (43 bp), giving 32 net sequence-edit events.
- Predicted CDS counts changed in 14/23 chromosomes: 4 increased, 10 decreased, 9 unchanged. Aggregate CDS count across chromosomes declined by 20.
- Counts of proteins shorter than 100 aa declined in 8 chromosomes, increased in 2 and were unchanged in 13.
- ALE scores improved in 17 chromosomes, declined in one (sample 28) and were unchanged in five.

**Important:** comparing Prodigal aggregate gene counts does not tell us whether a specific gene was repaired, split, fused, deleted or newly called. Counts can change due to start-site shifts, annotation heuristics, or local sequence changes. Protein-length totals are not a direct measure of gene completeness. No frameshift-rescue claims should be made until the affected loci have been inspected.

### Priorities for locus-level follow-up

1. Sample 17: one net deletion event, CDS count -5 and total predicted amino acids -950; examine before/after GFFs and overlapping genes carefully.
2. Sample 13: two deletions, CDS count +6 and 418 more predicted amino acids; check whether this represents splitting or recovery of gene predictions.
3. Sample 20: seven substitutions and one insertion, CDS count unchanged; assess specific genes, not just counts.
4. Sample 28: one deletion, CDS count +1 but ALE score **decreased**; validate the short-read mapping support.
5. Sample 29: one deletion, CDS count -4 and 646 fewer amino acids; investigate possible gene joining or structural annotation differences.

The repository already retains Prodigal GFF and FAA outputs under `si-dec-2026/polishing-qc/results-all/prodigal/<sample>/`; a subsequent locus-based comparison should map matching CDS across stages, use exact variant positions, inspect the direction of indels in coding frames, and check read evidence. Do not treat a changed gene count as an accuracy measurement.

For the sequencing facility summary see `reports/illumina-polishing-dec-2026.md`. This gene analysis is reusable for other projects by supplying their QC directory containing the same two input TSV schemas.
