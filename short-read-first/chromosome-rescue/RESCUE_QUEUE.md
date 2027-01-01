# Remaining chromosome rescue queue (1 January 2027)

Screened 159 preferred Hybracter assemblies excluding approved curated cases, research-excluded isolates, and NCPPB 2436, 4353 and 2371 (previously investigated separately). All 159 per-contig statistics files retrieved; 158 had a chromosome-labelled row, and five explicitly flagged circular=False. NCPPB 1335 lacks a chromosome-labelled row and needs separate review. The screen is not an exhaustive search of all historical/incomplete runs.

| Priority | Isolate | Chromosome bp | Longest contig coverage | Contigs | Recorded Illumina source |
|---|---|---:|---:|---:|---|
| 1 | NCPPB 2064 | 5269038 | 84x | 3 | 12037_2064_S60_R1/R2 FASTP-trimmed facility pair |
| 2 | NCPPB 2352 | 5005593 | 54x | 5 | SRR29695343 |
| 3 | NCPPB 488 | 5203800 | 27x | 3 | SRR29654670 |
| 4 | NCPPB 3086 | 4991678 | 13x | 29 | SRR29692758 |
| 5 | NCPPB 3758 | 4859187 | 11x | 6 | SRR29655429 |

Priorities are pragmatic based on coverage and contiguity, not estimates of probability of success. No preferred independent Unicycler assembly found for these five in the current catalogue. NCPPB 2064 has a documented potential NCBI submission access issue; further bioinformatics can proceed independently of that issue.

## Batch Illumina-only assemblies

[Batch workflow](../../scripts/batch_rescue_unicycler.py) uses the exact paired Illumina filenames found in the original project Hybracter manifests. It checks that the local manifest matches; if both local mates are available it uses them, otherwise recovers both mates of a specified SRA run to a separate external cache. It does not substitute a different facility sample. The software environments are `trycycler_env` (SRA Toolkit and SeqKit) and `unicycler_env` (Unicycler); use 12 threads serially with normal mode. If the 2064 files are missing, supply the exact original filenames with `--facility-r1` and `--facility-r2`. Each sample gets a separate unicycler-short-only directory under this rescue folder, input statistics, checksums, assembly log and output statistics. Existing output directories are not overwritten. The batch continues after individual failures, with a timestamped TSV status report and nonzero exit code if any attempt fails. `--prepare-only` validates/recover reads without assembling, and `--sample` retries a specified isolate. No original assemblies or preferred catalogue entries are changed. Do not commit raw reads or temporary databases.

Status: workflow created; server execution and assembly results pending.
