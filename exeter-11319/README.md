# Exeter sequencing project 11319

[QC index](qc_index.tsv) · [Assembly catalogue](../assembly_runs.tsv) · [Study QC and limitations](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/assembly-quality/exeter_qc.md)

The Exeter Sequencing Service supplied the project QC reports. The study owner purchased DNA directly from NCPPB for the identification study. The index connects facility labels to catalogue strain numbers to help trace candidate source files. It does not select preferred assemblies or change exclusions.

## Using the index

* **Core** covers 33 PRJNA1129555 records. The [32 Illumina aliases](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/assembly-quality/illumina_aliases.tsv) match V0351. NCPPB 3200 has zero Illumina reads. P00143 includes all 30 core strains with ONT runs. NCPPB 2856, 2864 and 3959 have short-read assemblies.
* **Case** covers NCPPB 3005 from PRJNA774146, absent from the current run catalogue. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_041228095.2/) lists Trycycler, Flye, Medaka and Polypolish. The [case record](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/assembly-quality/NCPPB3005.md) documents its distinct workflow.
* **Candidate** covers 43 additional strain numbers matching the catalogue. Verify original file aliases and run IDs before assigning QC to a specific assembly. For example, NCPPB 113 occurs in two directories. A number match cannot establish which sequencing batch was assembled. No entry overrides a previous read mismatch or invalidation.

## How the table was built

The 13 December 2026 snapshot uses catalogue blob `99e0633fa59cbc16532392927f74380c86c26ef2`. We matched whole numeric NCPPB identifiers, allowing an optional underscore in catalogue IDs and an optional NCPPB prefix after 11319 in facility labels. Multiple directories are separated by a vertical bar. We excluded ambiguous compound labels and non-catalogued samples except 3005. No P00146 label met the same criteria.

V0351 values come from MultiQC 1.16 general statistics, matched separately by label for each metric. The fastp count is individual reads after filtering, twice the pair count for paired output. Q30 is the reported post-filter percentage. The study's non-empty core libraries show 2 × 250 bp before filtering despite a 150 bp plan. ENA reports NovaSeq 6000. The facility QC does not specify the exact model. See the [instrument review](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/assembly-quality/instrument_review.md).

P00143 columns retain rounded yields in Mb and read N50 in bp separately for NanoPlot CSV parts 1 and 2 (columns 3 and 8). NA marks missing or undefined values. Do not sum N50 values or infer assembly input depth from facility totals. [Public assembly differences](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/assembly-quality/core_comparison.tsv) remain separate from sequencing QC.
