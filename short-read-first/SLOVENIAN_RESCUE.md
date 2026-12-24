# Slovenian Xcc assembly rescue: handover and roadmap (24 December 2026)

BioProject PRJNA1582809, facility project 12388/X0146, 30 registered BioSamples. SI-7 and SI-9 are absent from both source inventories, not missing genomes. SI-20 is registered and separately under review. The 22 earlier non-WGS candidates are recorded as queued under SUB16735262 in [submission status](../ncbi_submission_status.tsv); the seven rescue assemblies below are prepared locally, not submitted or accepted. The 30th isolate (SI-20) is not in either archive.

## Seven short-read rescues

Unicycler 0.5.1 with paired Illumina reads only (facility labels in the table, R1 and R2, no ONT reads used), eight threads per run. The source assembly and command log are preserved locally at `si-dec-2026/unicycler-short-reads/<sample>/assembly.fasta` and `short-read-first/slovenian-rescue-run.log`. SeqKit `seq -m 200` generated separate filtered FASTAs; all retained contigs were >200 bp. CheckM2 1.1.0 was initially run with scikit-learn 1.10.0 (model deserialization warning); a cloned environment `checkm2-validated` with scikit-learn 1.6.1 produced identical raw-assembly reports and no mismatch warning. Filtered assemblies were checked independently. GTDB-Tk 2.8.0, release R232, skani 0.4.0, ani_rep on the raw assembly: all seven satisfy the GTDB species circumscription criteria for Xanthomonas campestris (reference GCF_000007145.1); this does not independently establish pathovar. Submitted strain/pathovar labels come from the BioSample registration inventory, verified against facility labels in the run log.

| SI | BioSample | Facility library | Raw contigs | Final contigs | Final bp | N50 bp | CheckM2 completeness % | CheckM2 contamination % | ANI % | AF | Nominal Illumina coverage x |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | SAMN66383383 | S602 | 130 | 95 | 5056022 | 156250 | 100 | 0.33 | 99.02 | 0.9192 | 248.68 |
| 5 | SAMN66383385 | S603 | 114 | 84 | 5046190 | 177118 | 100 | 0.27 | 98.97 | 0.9207 | 328.29 |
| 6 | SAMN66383386 | S604 | 112 | 87 | 5047603 | 175022 | 100 | 0.27 | 99.02 | 0.9195 | 334.26 |
| 8 | SAMN66383387 | S605 | 119 | 88 | 5046790 | 155780 | 100 | 0.27 | 99.02 | 0.9198 | 320.00 |
| 30 | SAMN66383408 | S626 | 131 | 97 | 5049655 | 177867 | 100 | 0.27 | 99.03 | 0.9193 | 348.44 |
| 31 | SAMN66383409 | S627 | 126 | 91 | 5049218 | 177843 | 100 | 0.27 | 98.97 | 0.9203 | 310.31 |
| 32 | SAMN66383410 | S628 | 131 | 96 | 5048438 | 177143 | 100 | 0.29 | 98.97 | 0.9209 | 316.07 |

Coverage = total bases in both input FASTQ files / filtered genome length, not measured aligned depth. On 24 December the [preparation script](../scripts/prepare_ncbi_slovenian_shortread.py) ran successfully on the actual data and created seven FASTAs, contig and assembly audits, a genome-info TSV, and a tar archive under `~/ncbi-dec26-slovenian-shortread-prepared/`. The QC output and archive are local, not verified independently from the server log. All remain pending foreign contamination screening and submission review.

**Release-date discrepancy:** the local archive name and audit were generated with 2027-12-23, the earlier planning date. Current portal-derived [submission status](../ncbi_submission_status.tsv) for SUB16735262 records scheduled release **2028-01-01 or upon publication, whichever first**; the SRA acknowledgments likewise record 2028-01-01. Confirm the actual desired release date before uploading the rescue batch and use the same date in the portal if intended. The archive filename does not set the portal release date; no new upload has been performed.

## SI-20 (separate)

SI-20, strain CZ-AB-23-16, SAMN66383398. Hybracter FINAL_OUTPUT/complete/20_summary.tsv records 5,126,392 bp, one contig, 94x longest-contig coverage, pypolca and zero circular plasmids. Its [per-contig stats](../si-dec-2026/hybracter-hybrid/FINAL_OUTPUT/complete/20_per_contig_stats.tsv) explicitly report circular=False, despite Complete=True in the summary. Do not describe this as a closed chromosome. This discrepancy is a plausible reason for exclusion from the non-WGS batch, not confirmed evidence of the original exclusion decision. On 24 December the final FASTA was independently sized locally with SeqKit (one contig of 5,126,392 bp; 64.97% GC; no gaps reported). CheckM2 1.1.0 in the validated environment found 100.0% estimated completeness and 0.25% contamination, with 4,405 predicted CDSs. GTDB-Tk 2.8.0 R232/skani 0.4.0 ani_rep identified GCF_000007145.1 as the closest representative, ANI 98.70%, AF 0.924, Xanthomonas campestris circumscription criteria satisfied. Flye's assembly_info.txt reports contig_3, 5,126,394 bp, 94x coverage, circ=N, repeat=N, mult=1, alt_group=*, graph path 3,1,-2,1,-2,1. The non-circular flag therefore predates polishing; repeated graph edges suggest unresolved graph structure but do not establish why closure failed. Final polished length is two bases shorter. Recommendation: retain the Hybracter assembly as a high-quality single-contig draft, do not force circularisation, and prepare a separate submission candidate using the actual hybrid workflow and sequencing metadata. Confirm appropriate WGS/non-WGS classification against NCBI guidance (WGS encompasses incomplete chromosomes; non-WGS requires assigned chromosomal sequences in one piece); no closed chromosome assertion. Foreign contamination screening and submission remain pending. Do not add SI-20 to the seven short-read rescue archive.

## Next actions

- Verify FCS (and any adaptor/vector screening) on the seven submission FASTAs; do not treat CheckM2 alone as FCS.
- Confirm the desired embargo date and that no rescue BioSample already has a genome submission; then manually upload the seven WGS candidates and record NCBI receipt/submission ID.
- Prepare SI-20 as a separate single-contig hybrid draft candidate, verify sequencing metadata and coverage, screen for contamination, confirm submission classification/release date and record receipt. Investigate graph/read support only if closure is subsequently pursued.
- Record the actual NCBI accession and release status from submission correspondence, not from this preparation note.
- Incorporate seven short-read assemblies and the SI-20 decision into the assembly catalogue when local results are committed. Retain the raw assembly, filtered statistics, CheckM2 validated environment and reports, GTDB-Tk results, read stats and assembly audit. Avoid committing archives, FASTQ, private filesystem symlinks, or bulky intermediate processing outputs.
