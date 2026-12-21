# Reusable Hybracter polishing QC

Run from repository root:

~~~bash
python3 scripts/summarise_hybracter_polishing.py ncppb-dec-26 si-dec-2026
~~~

Requires Python 3 standard library only. Reads the Hybracter comparison reports under each project's hybracter-hybrid/supplementary_results/comparisons/<sample>/ directory. Outputs polishing-analysis/stage_counts.tsv, intervals.tsv, windows.tsv and README.md. These are small, suitable for selective version control after reviewing results.

Stages: Medaka rounds 1 and 2 (ONT); Polypolish and Pypolca (Illumina). Each comparison report contains a first-line count of "differences"; these are reported difference blocks, not necessarily individual substitutions/indels. Stage totals are gross reports, not net sequence-edit totals. The intervals include flanking sequence and their midpoints support exploratory 10-kb clustering; they are not precise variant coordinates. Some changes may be reversed in later steps.

IMPORTANT: At the time of inspection (21 Dec 2026), the two published GitHub project snapshots do not contain the comparison directories. Run on bio-xanthomonas where the full Hybracter outputs may remain; missing files are indicated, not silently treated as zero.

## Stronger analysis

For net changes, align Medaka round 2 chromosome FASTA to final Pypolca chromosome FASTA and calculate substitutions, insertion/deletion events and inserted/deleted bp. Account for circular rotation, orientation, repeats and incomplete alignment. Do not infer net changes by summing stepwise comparisons. Test Illumina support with consistently mapped and quality-filtered reads; preserve mapper and QC versions. Evaluate gene predictions (particularly frameshift-sensitive CDS) with the same annotation method and read evidence. Study plasmids separately.

The Slovenian project already contains sequence-based QC tables at si-dec-2026/polishing-qc/results-all/pairwise_changes.tsv and stage_metrics.tsv, including ALE support and Prodigal results. Prefer reusing that approach for the NCPPB project once its intermediate chromosome FASTAs are available.

## Study design

An ONT-only intermediate within a hybrid pipeline is NOT necessarily a fully independently optimised ONT-only workflow. To demonstrate an economic/accuracy advantage of hybrid sequencing, compare independently assembled ONT-only and hybrid genomes against a truth reference or independent validation, with coverage, time, costs, structural errors, plasmid recovery and base-level errors reported. Changes made by a polisher are not automatically proven corrections.

See reports/illumina-polishing-dec-2026.md for current findings. Avoid committing raw reads, BAM/SAM or massive intermediate files.
