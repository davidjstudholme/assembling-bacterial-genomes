# Exeter project 12388 · X0146 and P0272

[Sample inventory and QC](qc.tsv) · [Cross-project methods](../SEQUENCING_METHODS.md)

On 15 December 2026 the Exeter Sequencing Facility announced that the short reads were available. On 17 December the facility announced long-read availability. Download, integrity and long-read FTP staging remain unverified.

## Xcc Slovenia

On 18 December 2026 the study owner supplied a directory listing for `xcc-slovenia`. The 83 FASTQ filenames cover 30 sample labels. All have both Illumina mates from X0146. For 23 labels the listing also contains a Nanopore file bearing PBM97466. The seven labels absent from the P0272 reports also lack a long-read filename here. This agreement establishes the scope of the supplied listing. It leaves open whether another delivery exists. File integrity and biological identity have not been independently verified.

The identifier `SI_4` has a capital I in both technologies. Keep the facility spelling in provenance records. The remaining 29 identifiers use a lowercase L. No sample numbered 7 or 9 occurs in the facility inventory for this group.

### Manuscript record

The Exeter Sequencing Facility generated paired-end Illumina reads for 30 samples on a NovaSeq X (2 × 150 bp). The facility used Online DRAGEN v4.4.12 for demultiplexing and adapter removal. Oxford Nanopore read files were also listed for 23 of these samples. See the [short-read methods](#suggested-short-read-methods) and [long-read evidence](#long-read-evidence) for the facility records.

The [Hybracter summary](../si-dec-2026/hybracter-hybrid/FINAL_OUTPUT/hybracter_summary.tsv) records 23 assemblies. The [portal report for SUB16735262](../submitted-assemblies/portal-reports/genome-info-16735262.tsv) lists 22 queued assemblies on 23 December 2026. The difference is **SI-20** (CZ-AB-23-16, SAMN66383398). Hybracter reports a single 5,126,392 bp contig. SI-20 was submitted separately as a single-contig hybrid WGS draft under SUB16738035 on 24 December; GenBank initially acknowledged receipt at 15:50:08 UTC and subsequently confirmed accession assignment and initial validation pass; manual review pending. The submitter answered the sequence-settings inquiry at 16:26 UTC confirming a non-circular contig-level draft. The accession email initially confirmed release following processing; the submitter requested embargo until 2028-01-01 at 17:07 UTC on 24 December. GenBank explicitly confirmed the requested amendment at 21:32:51 UTC, superseding the 2026-12-29 date reported in the 18:32 UTC PGAP notification. Release is scheduled for 2028-01-01 or earlier if accession or sequence becomes public. Both the SI-20 and seven-genome batch PGAP notifications confirm automated release validation passed; manual review pending. SI-4 is in the original queued batch. The other seven isolates were rescued by Illumina-only Unicycler and submitted under SUB16737994 on 24 December; all seven passed initial validation and received WGS master accessions. They are processing, with embargo confirmed until 2028-01-01 or earlier if accession or sequence becomes public. Actual accessions are deliberately omitted from this public repository. All 30 genome assemblies have now been submitted, with no further assembly submission outstanding for this batch. See [Slovenian assembly handover](../short-read-first/SLOVENIAN_RESCUE.md) and [submission tracker](../ncbi_submission_status.tsv).

The seven Illumina-only labels (SI-3, SI-5, SI-6, SI-8, SI-30, SI-31 and SI-32) are outside both that summary and the [short-read run log](../short-read-first/rescue-run.log). Local assembly status remains unconfirmed.

## December assembly review

**S27 (2)** (local 527, facility 527_2, SAMN66375276) is the likely mixed sample. The [assembly plan](../short-read-first/assembly_plan.tsv) records two contigs totalling 10,765,102 bp. The investigator reports apparent Xanthomonas and Pseudomonas sequences. This interpretation remains provisional. Keep the combined output out of single-isolate analyses and deposits pending review. The source of the apparent mixture is unknown.

The [Unicycler log](../short-read-first/rescue-run.log) records HA14_1, HA14_2, LPO1_4 and NCPPB_4353 as assembled and NCPPB_1106 as already assembled. The last also has a [CheckM2 report](../short-read-first/checkm2-NCPPB_1106-v2/quality_report.tsv). These statuses establish output generation only. They do not identify which version was submitted. In particular, reconcile the submitted sequence for NCPPB 4353 (SUB16735238) before considering a replacement.

## Long-read evidence

The [paired inventory](nanopore.tsv) matches the P0272_261208_12388 NanoPlot CSV, HTML and Krona datasets to X0146 by exact sample label. All three reports contain 53 samples including all 25 NCPPB labels, plus the NTC.

- Sl_3, Sl_5, Sl_6, Sl_8, Sl_30, Sl_31 and Sl_32 are absent from all three reports. Blanks indicate missing evidence. The alphabetically sorted list ends at Sl_2.
- The facility lists PBM97466 and PBM98794 but every dataset label ends in PBM97466. Confirm whether results were combined or another report is due.
- Five yields are below 20 Mb — LPO1_4 (2), C_fab (4), NCPPB_1106 (7), HA14_2 (10) and HA14_1 (19). The next lowest is 402 Mb. The NTC has 2 Mb. The cause remains unconfirmed.
- The note specifies a 1,000-read screen. Krona Root counts are 10,000 for 48 labels and 160–1,163 for six. Confirm before publication.

NanoPlot columns 1–4, 6, 8 and 10 avoid duplicated quality headings. Counts in thousands can display zero for non-empty libraries. Krona counts follow the exact dataset IDs.

### Suggested long-read methods

The Exeter Sequencing Facility generated Oxford Nanopore reads using kit SQK-RBK114.96 and FLO-PRO114M flow cells. On-instrument super-accurate basecalling (v5.2.0, 400 bases/s) used Dorado Server 7.13.9 (Dorado 1.3.2). The facility removed adapters with Dorado CLI 1.2.0+f9443bb8, excluded reads shorter than 500 bp with Filtlong 0.3.1 and assessed quality with NanoPlot 1.43.0. The composition screen used BLASTN 2.11.0+ against NCBI nt dated 6 April 2020.

### Follow-up

The facility requested Illumina polishing statistics. Record per-sample changes by polishing step separately from net changes and long-read corrections when results become available.

## Short-read upload reported on 17 December 2026

The [NCBI FTP manifest](ftp_manifest.tsv) records the supplied filename listing. **SRA submission had not been initiated as of 17 December 2026.** All 61 facility identifiers match the QC inventory, each with one R1 and one R2 file. The 122 filenames cover 60 samples and the NTC. The control is recorded separately by role. Its inclusion in the upload does not determine whether it will be submitted.

This check covers filenames only. FTP contents, file sizes and checksums have not been independently verified.

## Inventory and delivery checks

All 61 labels and well positions agree between the populated half-reaction sheet and Upload to LIMS. Each has both FastQC mate rows, one fastp row and a Krona dataset. There are 25 NCPPB labels, 35 other samples and one NTC. The two mates have identical reported sequence counts for every label.

- Preserve the spelling of `SI_4` (capital I). The other 29 `Sl_` labels use lowercase L. Neither `Sl_7` nor `Sl_9` occurs in the workbook. Check against the original submission list before renaming or inferring missing samples.
- Check facility checksums where available, record local checksums and retain an independent backup.
- Keep NCPPB 2182 separate from the earlier catalogue record pending confirmation of read provenance. No assembly or accession is assigned by this table.
- The Slovenia listing covers a subset of the project. Receipt of the full long-read delivery remains unverified.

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

## NCBI registration acknowledgments received on 22 December 2026

The [registration inventory and candidate local label crosswalk](../ncbi_biosample_registrations_2026-12-22.tsv) records 51 BioSamples across the following BioProjects:

- PRJNA1582795 (SUB16731987): four Murray Xcc samples; HA14 (1) and HA14 (2) match facility labels HA14_1 and HA14_2. The submitter confirmed on 22 December 2026 that S27 (2) versus 527_2 (local assembly identifier 527) and LP01 (4) versus LPO1_4 are transcription errors in the labels supplied for sequencing. The NCBI isolate names S27 (2) and LP01 (4) are authoritative; keep the original facility labels and filenames unchanged for traceability. A further acknowledgment confirms the same BioProject and submission identifiers; public visibility remains unverified.
- PRJNA1582809 (SUB16732054): 30 Slovenian Xcc samples, numbered 1–32 excluding 7 and 9, matching the number range and omissions in the facility inventory. Preserve the original NCBI and facility labels separately.
- PRJNA1437458 (SUB16732187): 17 of the 25 NCPPB labels in the facility inventory. The remaining eight are covered by the 23 December acknowledgment below. NCPPB 2182 has a separate older candidate BioSample (SAMN42488057) and the new registration SAMN66384706; retain both until dataset-specific provenance is established.

BioProject links for the first two groups follow from matching submission IDs in separate emails. BioSample registration and a request for release after processing do not establish SRA ingestion, genome deposition, or verified public visibility. No WGS, GCA or SRR numbers were provided by these acknowledgments.

## NCBI registration acknowledgment received on 23 December 2026

The [23 December registration inventory](../ncbi_biosample_registrations_2026-12-23.tsv) records eight additional BioSamples under PRJNA1437286 (SUB16733183), SAMN66395161–SAMN66395168, for NCPPB 1106, 2445, 2598, 2755, 3374, 3739, 4273 and 667. All eight match the facility NCPPB labels exactly. Together with the 17 Xanthomonas registrations on 22 December, all 25 NCPPB labels in project 12388 are accounted for. The two dated inventories cover 59 bacterial samples (25 NCPPB, 30 Slovenia, 4 Murray); the fungal C_fab sample and NTC are outside this registration tally. No genome or SRA run accessions were provided; public visibility and read/assembly links remain unverified.

## SRA acknowledgment received on 23 December 2026

The [SRA acknowledgment inventory](../ncbi_sra_acknowledgments_2026-12-23.tsv) records five successfully processed submissions, not independently verified public releases:

- PRJNA1582795, SUB16731987 (Murray Xcc): scheduled release 23 December 2026. The email provides the BioProject citation accession but no individual run list.
- PRJNA1582809, SUB16732054 (Slovenian Xcc): 30 distinct run objects; scheduled release 1 January 2028.
- PRJNA1582809, SUB16732139 (Slovenian Xcc): 23 distinct run objects; scheduled release 1 January 2028.

The two Slovenian batch counts match the 30 Illumina paired-end and 23 Nanopore datasets in the facility inventory; this is a count-based inference, not verification of the platforms or individual run-to-BioSample associations. Internal SRA object identifiers are not SRR accessions. Individual embargoed run object identifiers are not reproduced here. Preserve the scheduled release dates; no change to release settings was requested. NCBI recommends citing the BioProject accession for the SRA data. A further acknowledgment at 13:00 on 23 December confirms PRJNA1437458, SUB16732187 (17 NCPPB Xanthomonas strains), processed with scheduled release on 23 December 2026. Objects.txt lists 34 distinct internal run objects, consistent with 17 Illumina and 17 Nanopore datasets, but not proof of individual platform or BioSample mappings. At 22:10 UTC on 23 December, SUB16733183 (PRJNA1437286, eight NCPPB Pseudomonas strains) was acknowledged as processed, with scheduled release on 23 December 2026 and 16 distinct internal run objects. The count is consistent with eight Illumina and eight Nanopore datasets, but individual run links and platform assignments are unverified. All 59 bacterial samples are now covered by SRA processing acknowledgments; public visibility is not independently verified.

## Genome submission acknowledgment received on 23 December 2026

The [23 December genome submission acknowledgment inventory](../ncbi_genome_acknowledgments_2026-12-23.tsv) records NCPPB 4353 (Xanthomonas theicola), SUB16735238, received at 13:50 UTC for GenBank review. Its filename matches the registration for SAMN66384716 under PRJNA1437458; the acknowledgment itself does not specify either accession. No GenBank accession or release confirmation is provided.

At 21:10 UTC on 23 December, GenBank acknowledged receipt of SUB16735906, `ncppb-dec-26_NCPPB_1106_shortread.fsa`. The filename matches NCPPB 1106 (Pseudomonas syringae pv. tomato), SAMN66395161, PRJNA1437286 in the BioSample inventory. Review and accession assignment are pending; the acknowledgment does not specify a BioSample or BioProject itself.
