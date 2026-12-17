# Exeter project 12388 · X0146

[Sample inventory and QC](qc.tsv) · [Cross-project methods](../SEQUENCING_METHODS.md)

On 15 December 2026 the Exeter Sequencing Facility announced that the short reads were available. Long-read sequencing was reported complete, with delivery expected 16–17 December. Long-read receipt remains unconfirmed.

## Short-read upload reported on 17 December 2026

The [NCBI FTP manifest](ftp_manifest.tsv) records the supplied filename listing. **SRA submission had not been initiated.** All 61 facility identifiers match the QC inventory, each with one R1 and one R2 file. The 122 filenames cover 60 samples and the NTC. The control is recorded separately by role. Its inclusion in the upload does not determine whether it will be submitted.

This check covers filenames only. FTP contents, file sizes and checksums have not been independently verified.

## Inventory and delivery checks

All 61 labels and well positions agree between the populated half-reaction sheet and Upload to LIMS. Each has both FastQC mate rows, one fastp row and a Krona dataset. There are 25 NCPPB labels, 35 other samples and one NTC. The two mates have identical reported sequence counts for every label.

- Preserve the spelling of `SI_4` (capital I). The other 29 `Sl_` labels use lowercase L. Neither `Sl_7` nor `Sl_9` occurs in the workbook. Check against the original submission list before renaming or inferring missing samples.
- Check facility checksums where available, record local checksums and retain an independent backup.
- Keep NCPPB 2182 separate from the earlier catalogue record pending confirmation of read provenance. No assembly or accession is assigned by this table.
- Reconcile the long-read manifest independently on arrival. The short-read inventory does not establish long-read membership.

The facility warns that links can expire and data may be deleted after six months. Treat 15 June 2027 as a planning date only. Archive the files well beforehand.

## QC interpretation

The 60 sample libraries account for 369,072,788 reported pairs. The median was 5,803,856, with a range from 4,600,747 (NCPPB_2755) to 20,397,501 (HA14_2). The next highest count was 7,513,385. The NTC had 2,065 pairs, displayed as 0.0 million in MultiQC. Retain it for review. Read counts alone cannot diagnose contamination.

The table uses the numeric sorting values in MultiQC General Statistics (report generated 13 December). FastQC counts in millions were converted back to reads and checked for mate agreement. Pair counts assume synchronised mates. Mean lengths refer to the adapter-processed reads. The fastp columns give percentages of Q30 bases after QC filtering and reads passing the QC assessment. These figures describe the fastp QC analysis. They do not count delivered FASTQ reads.

Krona columns are the Root and No hits counts from the X0146 HTML, matched by exact report ID. Root is 1,000 for all 61 datasets. The DRAGEN methods note specifies 10,000 reads. Confirm the subsample size before publication. The screen used an April 2020 database snapshot and cannot independently establish species identity.

## Suggested short-read methods

The Exeter Sequencing Facility prepared Illumina libraries using the NEBNext Ultra II FS DNA Library Prep Kit for Illumina (E7805) in half-volume reactions. Libraries were sequenced on a NovaSeq X using a 25B flow cell with a 2 × 150 bp configuration. Online DRAGEN v4.4.12 demultiplexed reads and removed adapters. The facility used fastp v0.23.4 for insert-size estimation and quality assessment, FastQC v0.12.1 for read quality assessment and FastQ Screen v0.16.0 to screen for common contaminants. MultiQC v1.31 summarised the results.

The facility also assessed sequence composition using BLASTN v2.11.0+ against the NCBI nucleotide collection (nt, downloaded 6 April 2020) and visualised the results using KronaTools v2.7.1.

## Evidence

- EXSQ SOP034 v3 workbook, visible Half Reaction <50ng sheet dated 2 December 2026. It records Omega MagBind beads, index set 5 and five amplification cycles. Other reaction sheets are hidden templates.
- Project 12388 short-read DRAGEN note, flow cell 25FWHTLT4. The facility explicitly limits fastp to QC and insert-size estimation. Adapter removal took place in DRAGEN.
- X0146 MultiQC and Krona HTML reports, facility delivery notice and download instructions. Private access details and original reports are omitted.
