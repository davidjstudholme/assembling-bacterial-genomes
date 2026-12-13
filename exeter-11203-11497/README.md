# Exeter 11203 and 11497

[Illumina and Krona table](illumina.tsv)

## Project 11203

The two LIMS sheets in the project’s NEBNext Ultra II FS quarter-reaction workbook each contain 96 wells. All 192 labels match datasets in the corresponding V0334 Krona files. The public table contains 89 MG1 and 96 SGP7 records. Seven possible matches to the [research exclusions](../research_exclusions.tsv) were withheld, including suffixed and compound labels. Keep the remaining labels as supplied. A number alone does not establish a collection identity.

The January NovaSeq S4 XP worksheet (240123) lists both pools. The February S4 worksheet (240216) also mentions MG1. Planning sheets alone cannot establish sequencing output or identify a rerun. Only SGP7 has a supplied MultiQC report. Its General Statistics table gives per-mate FastQC metrics. MG1 has wells and Krona counts only.

## Project 11497

N0006 has five explicitly labelled NCPPB samples (1016, 1427, 4350, 4406 and 4620). For 4350, the report gives 4.6 million R1 reads averaging 300 bp. Keep this record separate from [12037](../exeter-12037-12297/qc_index.tsv), which also contains a 4350 label. Neither label establishes which dataset was used for the catalogue assembly. No assembly selection has changed.

## Reading the tables

The Illumina table joins the facility sequencing QC HTML and corresponding Krona HTML by full sample ID within each run. Per-mate duplication, GC, average length and sequence counts come from raw R1_001 and R2_001 rows in MultiQC General Statistics. Where available, sample fastp rows give the percentage of bases at Q30 or higher after filtering and the percentage of reads passing filters. Values retain display precision. Blank cells indicate unavailable fields.

Krona columns are the Root and “No hits” counts in dataset order. The denominator is the number screened, which can differ between reports. A no-hit count does not measure contamination or identify an organism.
