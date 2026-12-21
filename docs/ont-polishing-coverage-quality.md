# ONT data volume and quality versus Illumina polishing

Research question: does lower ONT yield, shorter read length, or lower ONT Q-score result in more edits after Illumina polishing?

Both December 2026 Hybracter manifests use 4,800,000 bp as estimated genome size. Sampled Hybracter seqkit QC reports show approximately 480 Mb filtered ONT input and around 100x coverage. This indicates likely input normalisation (check across all samples), so post-filtered yield is not the original ONT sequencing yield. Do not conflate the two.

Hybracter processing/qc/seqkit/<sample>_long.txt contains ONT read numbers, total filtered bases, N50 and average length. processing/qc/coverage/<sample>_lr.txt and _sr.txt contain estimated coverages. These summaries do NOT give ONT per-read basecalling Q-scores. Obtain raw/pre-Filtlong QC and ONT chemistry/basecalling details from Sequencing Facility.

## Reproducible steps

First run from the repository root:

    python3 scripts/summarise_hybracter_polishing.py ncppb-dec-26 si-dec-2026
    python3 scripts/ont_polishing_covariates.py ncppb-dec-26 si-dec-2026

Output: polishing-analysis/ont_vs_polishing.tsv, plus exploratory tie-aware Spearman coefficients (NA for constant predictors/insufficient pairs). Missing data remain blank. Slovenian net edit counts come from its existing alignment-based QC; NCPPB net counts remain unavailable pending comparable sequence alignment.

Important: the reported difference-block counts are not net SNP/indel calls, and neither measures independent true accuracy. Prefer net edit events per comparable Mb and validate using read evidence. Consider project/species, genome size, plasmids, GC, Illumina depth and batch effects. The NCPPB collection is heterogeneous; unadjusted pooled correlations could be misleading.

## Stronger experimental design

Measure **original** ONT yield (before filtering), retained yield, read-length distribution, Q-score distribution and ONT sequencing/basecalling metadata. Then, for matched isolates, perform replicate ONT downsampling series (for example 20x, 40x, 60x, 80x and 100x), rerun a fixed ONT-only assembler/polisher and hybrid polishing, and assess base accuracy, indels, gene integrity and structural/plasmid completeness using independent validation/reference data. This will test causality more directly than correlating stage edits against capped post-filtered coverage.

Paul-facing report: reports/illumina-polishing-dec-2026.md.