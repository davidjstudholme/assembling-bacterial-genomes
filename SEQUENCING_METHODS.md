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

Read lengths come from raw mate rows in MultiQC General Statistics. For 10225 the field is Length. For 11203, 11497, 11671 and 12037 the displayed mean and median agree. See the linked review for 11319.

## Suggested wording for confirmed inputs

**10225, 48-library batch.** The Exeter Sequencing Service prepared Illumina libraries using NEBNext Ultra II FS chemistry at one-quarter of the standard reaction volume. Paired-end sequencing yielded 151 bp reads from each end. The facility summarised FastQC and fastp results using MultiQC v1.9.

**11203, SGP7.** The Exeter Sequencing Service prepared libraries using NEBNext Ultra II FS chemistry in quarter-volume reactions. Paired-end sequencing generated 2 × 150 bp reads. The facility summarised read quality using MultiQC v1.19.

**12037, matched libraries.** The Exeter Sequencing Service prepared Illumina libraries using NEBNext Ultra II FS chemistry in half-volume reactions. Paired-end sequencing yielded 2 × 150 bp reads. The facility reported short-read QC using MultiQC v1.31 and summarised Oxford Nanopore read lengths and yields using NanoPlot.

For a manuscript, retain only the technologies used for each isolate. Verify the sample-to-run mapping, instrument and chemistry against submission or run records. Describe trimming, filtering, pooling and polishing from the analysis logs. Facility reports can contain both raw and filtered data even when only one set entered the analysis.
