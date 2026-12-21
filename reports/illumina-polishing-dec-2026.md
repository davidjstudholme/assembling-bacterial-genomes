# Contribution of Illumina short-read polishing after ONT assembly

**Briefing for Paul, Sequencing Facility — 21 December 2026**

## Purpose and method

Hybracter first assembles the ONT reads and polishes with Medaka, then uses Illumina paired-end reads for Polypolish and Pypolca. We compared the second Medaka chromosome consensus against the final Pypolca chromosome consensus in the December 2026 Slovenian project, using existing sequence alignment QC. This tests whether Illumina changed the consensus; it is not a definitive comparison of independently optimised ONT-only and hybrid protocols.

## Slovenian isolates (si-dec-2026)

Source: si-dec-2026/polishing-qc/results-all/pairwise_changes.tsv (23 samples).

| Measure | Observation |
|---|---:|
| Chromosome assemblies compared | 23 |
| Net sequence altered by Illumina stages | 18 |
| Unchanged chromosomes | 5 |
| Net nucleotide substitutions | 7 |
| Net insertion events (bases) | 1 (1) |
| Net deletion events (bases) | 24 (43) |
| Total net sequence edit events | 32 |
| ALE read-support score improved / decreased / unchanged | 17 / 1 / 5 |

Polypolish produced changes in 17 samples; Pypolca changed seven relative to the Polypolish result. Deletions predominate. Sample 20 had seven substitutions and a single-base insertion, unlike most isolates. Sample 28 had a less favourable ALE score after polishing; inspect it before claiming universal improvement. These measurements principally concern chromosome sequences; plasmids require separate comparisons.

## NCPPB isolates (ncppb-dec-26)

The tracked GitHub snapshot has 23 complete and 2 incomplete assemblies but does not contain the Hybracter comparison reports or intermediate stage FASTAs, so a reliable NCPPB polishing total is not yet available. The reusable summariser in scripts/summarise_hybracter_polishing.py can extract stage counts from the original Hybracter results on the server. Complete net-alignment and read-support QC should follow the Slovenian method.

## Interpretation and recommendation

Illumina does contribute additional, usually small modifications to the chromosome consensus after ONT/Medaka polishing, and most observed Slovenian edits coincide with improved ALE read-support scores. This is evidence of added sequence refinement, especially involving small indels, **not proof of the actual error rate or of the cost-effectiveness of hybrid sequencing for every isolate**.

A rigorous decision on whether to sequence Illumina reads routinely requires paired ONT-only versus hybrid runs (same isolates and comparable computational workflows), an independent high-confidence reference or validation, plus accuracy, gene-frame integrity, plasmid recovery, sequencing cost and turnaround time. In the meantime, the current data support retaining Illumina for applications where small base-level errors matter, while evaluating which isolates might need it.

**Reproducibility:** docs/hybracter-polishing-qc.md and the existing si-dec-2026/polishing-qc/results-all QC outputs.


## Follow-up: predicted gene consequences (21 December 2026)

We additionally compared Prodigal gene predictions made on the Medaka-2 and
final Pypolca chromosomes (same annotation program and the existing stage
metrics). **14 of the 23 chromosomes had different numbers of predicted
coding sequences** after Illumina polishing: 10 had fewer CDS, four had more,
and nine had unchanged CDS counts. Across chromosomes, the total declined by
20 predicted CDS. Eight chromosomes had fewer predicted proteins under 100
amino acids, two had more, and 13 were unchanged.

This matters because even one small indel may affect several gene predictions.
However, a changed CDS count does **not** demonstrate the rescue of a
frameshift or improved biological annotation: matching loci and short-read
evidence need to be examined before making that conclusion.

Cases prioritised for local validation: sample 17 (one deletion, five fewer
predicted CDS); sample 13 (two deletions, six more CDS); sample 20 (seven
substitutions plus one insertion, unchanged CDS count); and sample 28 (one
deletion, one additional CDS, and slightly worse ALE support). The existing
Prodigal outputs can be compared by coordinates, with care about sequence
rotations and changed reading frames.

The derived per-sample data are in
[gene_prediction_changes.tsv](../si-dec-2026/polishing-qc/results-all/gene_prediction_changes.tsv),
produced with
[compare_polishing_gene_predictions.py](../scripts/compare_polishing_gene_predictions.py).
Methods and limitations:
[hybracter-polishing-gene-effects.md](../docs/hybracter-polishing-gene-effects.md).

**Updated interpretation:** The facility's hybrid sequencing provides
measurable post-ONT sequence refinement that sometimes alters predicted
genes. We still cannot infer how many actual errors were corrected, whether
the changed gene calls are more accurate, or whether the incremental
benefit justifies the additional sequencing cost without an independent
ONT-only versus hybrid benchmark.


## New question: does ONT yield or read quality affect Illumina's contribution? (21 December 2026)

This is now a priority analysis, rather than a resolved finding. The two Hybracter input manifests specify an expected genome size of 4.8 Mb and example post-filter ONT QC outputs show about 480 Mb (approximately 100x) of retained ONT sequence. This suggests that the assembled ONT input was standardised to a fixed read budget. Consequently, correlation between post-filter ONT volume and number of Illumina edits may be uninformative even if the original sequencing yields differed substantially.

The repository contains ONT read-length summaries and read counts, plus reported ONT and Illumina coverages. It does not yet establish the original per-isolate ONT yield or direct basecalling Q-score distributions. We have added a reproducible join/correlation script: [ont_polishing_covariates.py](../scripts/ont_polishing_covariates.py), with a study plan: [ONT coverage and quality](../docs/ont-polishing-coverage-quality.md). The analysis should be run on the full Hybracter output and interpreted cautiously; no association is reported yet.

For Paul's final decision about whether Illumina is worth generating, the strongest evidence would be independently validated assembly accuracy across replicated ONT downsampling levels, with controlled read-quality differences, rather than simply polishing counts. The briefing and covering email should be finalised after this analysis and the NCPPB net sequence comparisons are complete.


## ONT input quantity/read length versus additional Illumina polishing (21 December 2026)

The local covariate script was run successfully across 48 project samples. For 23 isolates per project it could join stagewise Illumina polishing comparison-block counts to filtered ONT read metrics (NCPPB: 23; Slovenian: 23). A further two NCPPB assemblies were incomplete and are not included in these correlations. Slovenian net sequence-edit data were available for 23 samples; NCPPB net sequence-edit calls were not yet available.

Exploratory Spearman coefficients (rho):

| Predictor | NCPPB: gross blocks (n=23) | Slovenian: gross blocks (n=23) | Slovenian: net edits (n=23) |
|---|---:|---:|---:|
| Retained ONT bases (post filtering) | -0.450 | +0.013 | +0.105 |
| ONT read N50 | -0.205 | -0.097 | +0.023 |
| ONT average read length | -0.137 | -0.088 | +0.023 |
| Illumina read coverage | -0.059 | -0.073 | -0.172 |
| ONT coverage | NA: no variation | NA: no variation | NA: no variation |

The NCPPB retained-ONT-bases versus gross-block correlation is moderately negative. The Slovenian dataset shows no analogous pattern, so it would be premature to infer that higher ONT yield reduces the need for Illumina. Even in NCPPB, the post-filtering read quantity appears to have been capped around 100x (see above); modest differences near a filtering threshold, outliers, chromosome length and biological/sample differences could influence the association. Read N50 showed only weak associations and is not a proxy for basecalling quality. The measured ONT coverage was constant, so its effect cannot be estimated at all here.

**What is still needed:** Original pre-filter ONT yield and read-level Phred Q-score information from the Sequencing Facility; net sequence alignments for the NCPPB chromosome assemblies; plots with individual samples/outliers; and a controlled ONT downsampling experiment with independent validation to establish whether more/better ONT reads materially reduce the value of additional Illumina sequencing. Do not compare the 23 NCPPB gross difference-block counts directly with the 23 Slovenian net-edit counts as if the metrics were interchangeable.

Command: `python3 scripts/ont_polishing_covariates.py ncppb-dec-26 si-dec-2026 --counts polishing-analysis/stage_counts.tsv --out polishing-analysis/ont_vs_polishing.tsv`. The source TSV is currently on the local server; commit the small derived TSV when reviewed if it is to become part of the permanent analysis record.
