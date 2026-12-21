# Extract original ONT read quality from Dorado sequencing summaries

Project 12388 contains per-isolate gzip-compressed sequencing summaries in `09_QC_reports/`, including pass and fail reads. Relevant columns are `sequence_length_template`, `mean_qscore_template` and `passes_filtering`.

Run from the assembly repository root after generating `polishing-analysis/ont_vs_polishing.tsv`:

```bash
python3 scripts/summarise_dorado_qc.py \
  --qc-dir ../project-12388/P0272_261208_12388/09_QC_reports \
  --projects ncppb-dec-26 si-dec-2026 \
  --covariates polishing-analysis/ont_vs_polishing.tsv \
  --output polishing-analysis/dorado_read_quality.tsv
```

The script uses the project `hybracter.csv` manifest to map sample names to Dorado sequencing summary names, retains original sample-name case (`SI_4` versus `Sl_4`), streams compressed TSV rows, and writes only aggregate statistics. No read IDs, paths, raw sequences or per-read scores are included in the output.

Metrics include original summary total bases, pass bases, pass fraction of reads/bases, N50/median of pass read lengths, median and mean *read-level* Q-score, and percentages of pass reads/bases in reads with mean Q>=20 or Q>=30. These last percentages are **not** the percentages of individual bases above Q20/Q30. They are not ground-truth sequencing accuracy.

Input summaries may contain both pass and fail reads. The `passes_filtering` field determines pass status; do not use only the first row of a sample to judge quality. Summary yield is upstream of the separate Filtlong and Hybracter transformations and may not match the exact set of FASTQ reads retained downstream. If multiple sequencing-summary files match one sample, the script flags this for review rather than inadvertently double counting.

The generated file also joins Hybracter comparison blocks and (where available) net edit events and prints exploratory project-stratified rank correlations. Evaluate outliers and source completeness before making causal claims, and do not pool dissimilar species without controlling for genome and batch effects.

Original local source: `../project-12388/P0272_261208_12388/09_QC_reports/12388_<sample>_PBM97466_sequencing_summary.txt.gz`. The Facility documented super-accurate Dorado basecalling and NanoPlot QC. Do not commit raw per-read QC files.

Note also the NCPPB_2436 Polypolish difference-block clustering: 46 extracted comparison regions in 0-10 kb and 14 in 10-20 kb (60 of 187 extracted regions). Do not interpret these as 60 of 300 nucleotide edits. The first 20 kb may include an unusually complex or misaligned origin region; investigate with an independent whole-genome alignment before inferring biological significance.