# Exeter sequencing evidence for Materials and Methods

Choose the row that matches the actual input reads. Project IDs are Exeter facility numbers. MultiQC versions identify the reporting software. The instrument model, library kit and software used to process assembly inputs require their own evidence.

| Project and source | MultiQC | Raw paired reads | Scope and limitations |
| --- | --- | --- | --- |
| [10225](exeter-10225/README.md) V0078 and V0086 | 1.9 | 2 × 151 bp | NEBNext Ultra II FS quarter reactions documented for the 48 libraries in the 25 January report only. |
| [11203](exeter-11203-11497/README.md) V0334 | 1.19 | 2 × 150 bp for SGP7 | NEBNext Ultra II FS quarter-reaction workbook covers both pools. MG1 has no supplied MultiQC report. |
| [11319](exeter-11319/README.md) V0351 | 1.16 | 2 × 250 bp for non-empty core libraries | ENA lists NovaSeq 6000. The 150 bp planning entry conflicts with observed lengths. |
| [11497](exeter-11203-11497/README.md) N0006 | 1.25.1 | 2 × 300 bp | Five NCPPB samples. Distinguish 4350 from the later 12037 label. |
| 11671 [Cala/Nox](https://github.com/davidjstudholme/hpa-genome-assembly/tree/main/exeter-11671) and [EXE/Guernsey](https://github.com/davidjstudholme/vibrio/tree/main/exeter-11671) | 1.26 | 2 × 150 bp | X0052 includes both groups. X0062 covers Cala/Nox and Nc. Duplicate ONT statistics preclude summing Cala/Nox yields. |
| [12037](exeter-12037-12297/README.md) X0106 | 1.31 | 2 × 150 bp | NEBNext Ultra II FS half-reaction workbook with a project-specific LIMS sheet. |
| [12297](exeter-12037-12297/README.md) X0133 | 1.31 | Median 150 bp per mate | Mean lengths 147–149 bp. Preserve the four historical assembly exclusions. No kit assignment from 12037. |
| [12388](exeter-12388/README.md) X0146 | 1.31 | 2 × 150 bp configured | NovaSeq X 25B. Online DRAGEN 4.4.12 demultiplexed and removed adapters. See the linked methods and composition-screen discrepancy. |

Except for the 12388 configuration from the facility note, read lengths come from raw mate rows in MultiQC General Statistics. For 10225 the field is Length. For 11203, 11497, 11671 and 12037 the displayed mean and median agree. See the linked review for 11319.

## Details recovered from the facility records

### Project 12037, Oxford Nanopore

The MinKNOW report for experiment P0224_260302_12037 identifies a PromethION run on 2–4 March 2026. Its Run setup, Run settings and Software versions panels provide direct evidence for this run.

| Field | Recorded value |
| --- | --- |
| Flow cell | FLO-PRO114M, ID PBK60708 |
| Kit | SQK-NBD114-96 |
| Basecalling | Super-accurate, 400 bases/s, minimum Q score 10 |
| Barcoding | Enabled, barcode trimming off in MinKNOW |
| Other settings | Duplex and modified-base calling disabled |
| Software | MinKNOW 25.05.14, MinKNOW Core 6.5.14, Dorado 7.9.8 as listed in the report |

The report gives no exact model filename. Its Dorado entry is the bundled component version. The report cannot establish whether the facility subsequently re-basecalled, trimmed or filtered delivered reads. The 125.09 Gb passing the run threshold covers the entire multiplexed run, including samples outside the catalogue. Use per-sample evidence for isolate yields.

The 12297 NanoPlot labels also end in PBK60708. The March report explicitly identifies 12037. Do not carry its settings over to 12297 or 11671.

### Illumina preparation records

| Libraries | Evidence | Scope for reporting |
| --- | --- | --- |
| 10225, 48-library batch | Library preparation sheet, rows 1–10, 162–168, 391 and 421–438 | The worksheet lists a five-cycle amplification programme. The embedded cleaned-pool trace shows a 545 bp library peak. The size-adjusted pool qPCR estimate was 3.79 nM. The peak includes library adapters and cannot be used as a genomic insert size. |
| 11203, MG1 and SGP7 | Separate preparation sheets dated 4 and 10 January 2024, respectively, and Clean up of pools sheet dated 18 January | NEBNext Ultra II FS (E7805L), NEBNext 96 Unique Dual Index Primer Pairs sets 4 (MG1) and 2 (SGP7). Both sheets record a seven-cycle programme and Promega QuantiFluor ONE measurements. Following detection of residual primer dimers, both pools underwent AMPure XP cleanup with TapeStation D1000 checks. |
| 12037 | Joint EXSQ SOP034 v3 workbook, half-reaction sheet dated 24 February 2026, rows 29–93, 253 and 277–293 | NEBNext Ultra II FS (E7805), Omega beads and six amplification cycles explicitly recorded as performed. The completed QC checklist documents QuantiFluor dsDNA ONE for all libraries and TapeStation D1000 checks on eight libraries from the joint batch. |

For 12037, 51 of the 52 indexed labels have a calculated input of 50 ng to rounding. Label 4630 has 44.82 ng. These are worksheet calculations. The repeated 385 bp field in the LIMS sheet cannot be interpreted as an individual measurement for every library.

### Facility software versions

These versions come from the Software Versions tables of the individual MultiQC HTML reports. They describe facility QC. They do not establish which read files entered an assembly.

| Reports | FastQ Screen | FastQC | fastp | MultiQC |
| --- | --- | --- | --- | --- |
| 11203 V0334 SGP7 | 0.14.0 | 0.11.9 | Unlisted | 1.19 |
| 11497 N0006 | 0.16.0 | 0.12.1 | 0.23.4 | 1.25.1 |
| 11671 X0052 and X0062 | 0.16.0 | 0.12.1 | 0.23.4 | 1.26 |
| 12037 X0106, 12297 X0133 and 12388 X0146 | 0.16.0 | 0.12.1 | 0.23.4 | 1.31 |

### Project 12388, Oxford Nanopore

[Long-read methods and QC](exeter-12388/README.md#long-read-evidence) document P0272 and the distinct Dorado versions for basecalling and adapter removal.

## Suggested wording for confirmed inputs

**10225, 48-library batch.** The Exeter Sequencing Service prepared Illumina libraries using NEBNext Ultra II FS chemistry at one-quarter of the standard reaction volume. Paired-end sequencing yielded 151 bp reads from each end. The facility summarised FastQC and fastp results using MultiQC v1.9.

**11203, SGP7.** The Exeter Sequencing Service prepared libraries using NEBNext Ultra II FS chemistry in quarter-volume reactions. Paired-end sequencing generated 2 × 150 bp reads. The facility summarised read quality using MultiQC v1.19.

**12037, matched libraries.** The Exeter Sequencing Service prepared Illumina libraries using NEBNext Ultra II FS chemistry in half-volume reactions. Paired-end sequencing yielded 2 × 150 bp reads. The facility summarised FastQC v0.12.1, FastQ Screen v0.16.0 and fastp v0.23.4 results using MultiQC v1.31.

**12037, long reads from the March run.** The Exeter Sequencing Service generated long reads on an Oxford Nanopore PromethION using a FLO-PRO114M flow cell and kit SQK-NBD114-96. During sequencing, MinKNOW v25.05.14 performed super-accurate basecalling at 400 bases per second with a minimum Q score of 10. The facility summarised read lengths and yields using NanoPlot.

For a manuscript, retain only the technologies used for each isolate. Verify the sample-to-run mapping, instrument and chemistry against submission or run records. Describe trimming, filtering, pooling and polishing from the analysis logs. Facility reports can contain both raw and filtered data even when only one set entered the analysis.
