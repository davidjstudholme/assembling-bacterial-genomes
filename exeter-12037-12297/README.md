# Exeter sequencing projects 12037 and 12297

[Sample QC index](qc_index.tsv) · [Assembly catalogue](../assembly_runs.tsv)

The Exeter Sequencing Service reports match 58 catalogue numbers across both sequencing technologies. Use the index to look up sequencing yield and read lengths before interpreting assembly statistics.

| Project | Matched labels | Raw Illumina R1 (million reads) | ONT yield (Mb) | ONT read N50 (bp) |
| --- | ---: | ---: | ---: | ---: |
| 12037 (X0106) | 52 | 6.7–14.5 | 671–4,997 | 5,873–11,455 |
| 12297 (X0133) | 6 | 8.6–12.9 | 1,107–3,615 | 15,991–18,680 |

Ranges cover the indexed samples only. Read N50 describes reads before assembly. Yield alone cannot establish effective coverage.

## Interpreting the links

For 12037 the facility supplied bare numbers. Each retained number occurs in the 12037 LIMS worksheet, Illumina report and ONT summary and matches an NCPPB number in the catalogue. These are candidate links. Labels 6–9 had no corresponding NCPPB key and four non-numeric labels were outside this comparison. Project 12297 explicitly uses NCPPB labels. Directory names separated by `|` list all catalogue matches by number, including historical runs. For example, the 12037 record for 4682 does not establish which reads were used in the earlier Fera assembly.

**Project 12297 requires particular care.** The historical `hybracter-hybrid.old` assemblies for 2511, 2915, 2924 and 4430 remain invalidated because the long and short reads were mismatched. The catalogue lists separate replacements under `hybracter-hybrid`. The other two numbers (113 and 2477) occur in the old directory without that invalidation. Matching report labels cannot verify biological pairing or identify the FASTQ files used for a particular assembly. Check run records before attributing these metrics to an SRA accession or assembly version.

## Source fields

- MultiQC v1.31 General Statistics in `12037_X0106_sequencing_qc.html` and `12297_X0133_sequencing_qc.html` supplies raw R1 sequence counts from the R1_001 rows and post-filter Q30 base percentages and passing read percentages from the sample fastp rows. Values retain display precision. R1 counts exclude R2.
- The 12037 well comes from “Upload to LIMS 12037” in the joint 11925/12037 EXSQ SOP034 v3 workbook for NEBNext Ultra II FS DNA library preparation (E7805, half reaction). No well is assigned for 12297. The workbook does not document that project's protocol.
- NanoPlot summaries `P0224_260302_12037_nanoplot_summary.csv` and `P0263_260930_12297_nanoplot_summary.csv` supply columns 2, 3, 4, 6, 8 and 10 (one-based). The header repeats a quality label and omits trailing fields. We omit both ambiguous quality columns and take the Q10 percentage directly from the parenthesised field. Both summaries use the suffix PBK60708, so it cannot distinguish the projects.

The index excludes unrelated samples, barcode sequences, internal paths and interactive reports. No taxonomic or contamination verdict is inferred from the Krona plots.
