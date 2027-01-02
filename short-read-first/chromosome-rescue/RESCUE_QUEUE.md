# Remaining chromosome rescue queue (1 January 2027)

Screened 159 preferred Hybracter assemblies excluding approved curated cases, research-excluded isolates, and NCPPB 2436, 4353 and 2371 (previously investigated separately). All 159 per-contig statistics files retrieved; 158 had a chromosome-labelled row, and five explicitly flagged circular=False. NCPPB 1335 lacks a chromosome-labelled row and needs separate review. The screen is not an exhaustive search of all historical/incomplete runs.

| Priority | Isolate | Chromosome bp | Longest contig coverage | Contigs | Recorded Illumina source |
|---|---|---:|---:|---:|---|
| 1 | NCPPB 2064 | 5269038 | 84x | 3 | 12037_2064_S60_R1/R2 FASTP-trimmed facility pair (deleted); SRR37629092 fallback |
| 2 | NCPPB 2352 | 5005593 | 54x | 5 | SRR29695343 |
| 3 | NCPPB 488 | 5203800 | 27x | 3 | SRR29654670 |
| 4 | NCPPB 3086 | 4991678 | 13x | 29 | SRR29692758 |
| 5 | NCPPB 3758 | 4859187 | 11x | 6 | SRR29655429 |

Priorities are pragmatic based on coverage and contiguity, not estimates of probability of success. No preferred independent Unicycler assembly found for these five in the current catalogue. NCPPB 2064 has a documented potential NCBI submission access issue; further bioinformatics can proceed independently of that issue.

## Batch Illumina-only assemblies

[Batch workflow](../../scripts/batch_rescue_unicycler.py) uses the exact paired Illumina filenames found in the original project Hybracter manifests. It checks that the local manifest matches; if both local mates are available it uses them, otherwise recovers both mates of a specified SRA run to a separate external cache. It does not substitute a different facility sample. The software environments are `trycycler_env` (SRA Toolkit and SeqKit) and `unicycler_env` (Unicycler); use 12 threads serially with normal mode. If the 2064 files are missing, the workflow now recovers the verified paired NovaSeq X run SRR37629092 and records its accession, BioSample and BioProject. The original manifest is preserved; equivalence to the deleted FASTP-trimmed files is not established. Each sample gets a separate unicycler-short-only directory under this rescue folder, input statistics, checksums, assembly log and output statistics. Existing output directories are not overwritten. The batch continues after individual failures, with a timestamped TSV status report and nonzero exit code if any attempt fails. `--prepare-only` validates/recover reads without assembling, and `--sample` retries a specified isolate. No original assemblies or preferred catalogue entries are changed. Do not commit raw reads or temporary databases.

## NCPPB 2064 archived reads

NCBI SRA RunInfo retrieved by the investigator on 1 January 2027 identified the following records. The facility FASTQs have been deleted.

| Run | Platform | Layout | Bases | BioProject | BioSample | Role |
|---|---|---|---:|---|---|---|
| [SRR37629092](https://www.ncbi.nlm.nih.gov/sra/SRR37629092) | Illumina NovaSeq X | Paired | 2641487117 | PRJNA1437458 | SAMN56511367 | Short-read-only assembly input |
| [SRR37789909](https://www.ncbi.nlm.nih.gov/sra/SRR37789909) | ONT PromethION | Single | 2356582893 | PRJNA1437458 | SAMN56511367 | Later structural validation |
| [SRR2051463](https://www.ncbi.nlm.nih.gov/sra/SRR2051463) | Illumina MiSeq | Paired | 683873075 | PRJNA264816 | SAMN03142816 | Historical (2015) comparison; not pooled with recent reads |

The ONT record carries a misleading Illumina library name in RunInfo; the platform, layout and BioSample fields distinguish it. The two recent runs share the same BioSample; the historical run has a different BioSample and legacy taxonomic label. The run metadata establish isolate association but do not prove exact preprocessing equivalence or sequence concordance. No genome submission accession is inferred from these read records.

Status: initial batch launched 1 January; 2064 skipped because the facility pair was missing, then successfully assembled in a separate retry using the verified SRA fallback.

## Overnight assembly checkpoint — 2 January 2027

Investigator's server output confirms all five short-read-only FASTAs are present and both background jobs have ended. The original batch's reported failure for NCPPB 2064 was resolved by the separate retry. Statistics below are SeqKit statistics on unfiltered Unicycler FASTAs (not rescued chromosome sizes).

| Isolate | Contigs | Total bp | N50 bp | Longest contig bp | GC (%) | FASTA modification time (server) |
|---|---:|---:|---:|---:|---:|---|
| NCPPB 2064 | 199 | 5227447 | 135176 | 521588 | 64.57 | 2027-01-01 21:04 |
| NCPPB 2352 | 102 | 5132286 | 265938 | 438950 | 64.80 | 2027-01-01 22:14 |
| NCPPB 488 | 247 | 5006403 | 78957 | 212429 | 64.80 | 2027-01-01 23:52 |
| NCPPB 3086 | 192 | 5006165 | 103100 | 299048 | 64.70 | 2027-01-02 03:59 |
| NCPPB 3758 | 190 | 4863376 | 124558 | 528921 | 65.05 | 2027-01-02 06:27 |

Server batch reports: `unicycler_batch_20270101-200900.tsv` (original batch) and `unicycler_batch_20270101-202043.tsv` (2064 retry), in this rescue directory. FASTAs are local server outputs at `<isolate>/unicycler-short-only/assembly.fasta`; this documentation update does not archive them or change preferred assemblies. Individual chromosome rescue and validation remain pending.

## NCPPB 2064 approved — 2 January 2027

NCPPB 2064 reconstruction passed final read mapping, dnaA orientation and CheckM2; submitter approved 5,399,245 bp in three replicons. FASTA archived and approved analysis registry verified (not yet selected by generated analysis registry). See [case evidence](NCPPB_2064/README.md) and [curation](../../assembly_curation/NCPPB_2064/README.md). Next active rescue: NCPPB 2352; four isolates remain unresolved. NCBI prior submission/accession unresolved; contact GenBank before any upload.
