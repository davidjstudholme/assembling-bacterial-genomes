# NCPPB and Murray Illumina-only rescue assemblies (December 2026)

## Scope and status

Five samples with incomplete Hybracter 0.12.0 results were assembled using Illumina paired-end reads alone and Unicycler 0.5.1 (normal mode, eight threads, sequential runs). All five Unicycler commands finished and produced `assembly.fasta`. This means **successful execution and draft assembly generation**, not complete or contamination-free genomes. This document records the outcomes separately from the already assessed and submitted Slovenian rescue series: [Slovenian handover](SLOVENIAN_RESCUE.md).

Source files:

- [Original five-genome SeqKit statistics](results/rescue_assembly_stats.tsv), generated using SeqKit 2.3.0, `seqkit stats -a -T`; source assemblies remain locally under `<project>/unicycler-short-reads/<sample>/assembly.fasta`. These Unicycler output directories are excluded from Git tracking.
- [Hybracter-to-Unicycler planning table](assembly_plan.tsv) records original read basenames and paths, previous Hybracter metrics, sample prioritisation and successful rescue-run statuses.
- [Unicycler workflow script](../scripts/short_read_first_unicycler.py) and [methods](../docs/short-read-first-unicycler-dec-2026.md).
- [NCBI submission evidence](../ncbi_submission_status.tsv) records what had been submitted by 23 December; **do not resubmit these genomes merely because a new assembly record is being catalogued**.

## Draft assembly comparison

Metrics are from the tracked assembly plan and the independently recorded SeqKit table. Unicycler contigs include the original unfiltered FASTA, including segments under 200 bp. No circular chromosome is established.

| Isolate | Hybracter bp | Unicycler bp | Unicycler contigs | N50 bp | Longest contig bp | GC % | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---|
| NCPPB 1106 | 158,339 | 6,264,407 | 303 | 76,771 | 238,113 | 58.49 | Major recovery of assembled sequence; fragmented draft |
| NCPPB 4353 | 4,785,576 | 4,420,321 | 582 | 30,673 | 101,805 | 68.58 | **Review required:** smaller and more fragmented than incomplete Hybracter output |
| HA14_1 | 3,911,561 | 4,969,898 | 118 | 161,925 | 456,351 | 65.15 | Substantial improvement in assembled length; fragmented draft |
| HA14_2 | 1,119,466 | 5,096,449 | 122 | 184,809 | 431,621 | 65.02 | Major recovery of assembled sequence; fragmented draft |
| LPO1_4 | 64,529 | 5,071,937 | 154 | 140,678 | 639,714 | 65.04 | Major recovery of assembled sequence; fragmented draft |

These are **within-isolate comparisons of assembly output lengths**, not direct measures of sequence completeness or proof that all additional bases are correct. The NCPPB 4353 outcome requires particular caution: the Unicycler assembly is shorter and more fragmented, although the subsequent CheckM2 run estimates 100% completeness and low contamination. Marker-based completeness does not guarantee correct genome reconstruction, chromosome closure, or absence of problematic sequences. The earlier NCPPB 1106 CheckM2 run carried a scikit-learn version warning; this was addressed by reassessing all five genomes together in a validated compatible environment on 24 December (see below).

## CheckM2 assessment — 24 December 2026

A combined five-genome CheckM2 `predict` run completed successfully, using CheckM2 **1.1.0**, scikit-learn **1.6.1**, eight threads and the existing DIAMOND database `/data/djs217/databases/CheckM2_database/uniref100.KO.1.dmnd`. Input symlinks pointed to the *unfiltered* source Unicycler `assembly.fasta` files. Local report: `short-read-first/rescue-checkm2-validated/quality_report.tsv`; console log: `short-read-first/rescue-checkm2-run.log`. Results as reported on 24 December:

| Isolate | CheckM2 completeness % | CheckM2 contamination % | Coding sequences | Estimated coding density |
|---|---:|---:|---:|---:|
| NCPPB 1106 | 100.0 | 0.56 | 5,733 | 0.879 |
| NCPPB 4353 | 100.0 | 0.12 | 4,193 | 0.848 |
| HA14_1 | 100.0 | 0.03 | 4,221 | 0.854 |
| HA14_2 | 100.0 | 0.27 | 4,393 | 0.853 |
| LPO1_4 | 100.0 | 0.12 | 4,329 | 0.854 |

All five assemblies have very high *estimated* completeness and low estimated contamination; this supports the recovery of usable draft sequences, even in cases with very poor ONT-first assembly recovery. It does **not** establish complete circular chromosomes, base-level correctness, freedom from foreign/vector sequence or NCBI acceptance. NCPPB 4353 remains flagged for comparison with its longer, less fragmented Hybracter sequence and with the exact submitted FASTA. Report preservation and catalogue registration are separate from whether an NCBI genome was already submitted.

## Submission status — recorded evidence, not live NCBI validation

| Isolate | BioProject | BioSample | GenBank submission | Most recent recorded stage |
|---|---|---|---|---|
| NCPPB 1106 | PRJNA1437286 | SAMN66395161 | SUB16735906 | Submitted 23 Dec; review pending |
| NCPPB 4353 | PRJNA1437458 | SAMN66384716 | SUB16735238 | Queued 23 Dec |
| HA14_1 | PRJNA1582795 | SAMN66375277 | SUB16735877 | Submitted 23 Dec; review pending |
| HA14_2 | PRJNA1582795 | SAMN66375278 | SUB16735877 | Submitted 23 Dec; review pending |
| LPO1_4 | PRJNA1582795 | SAMN66375279 | SUB16735877 | Submitted 23 Dec; review pending |

Status is from the [dated tracker](../ncbi_submission_status.tsv); GenBank accessions, contamination-screening outcomes and public release have not been established by this table. The local facility identifier `LPO1_4` differs from the confirmed BioSample strain-label spelling `LP01 (4)`; preserve both as documented rather than silently normalising the sequencing provenance. Existing submitted FASTAs may have been filtered or prepared and are **not automatically identical** to the unfiltered assemblies summarised here.

## Next steps and catalogue integration

1. Preserve the five output FASTAs and Unicycler run logs locally; do not commit the full working directories or filesystem-specific input symlinks.
2. Compare source and submitted sequences if needed, particularly after filtering, and record checksums / exact contig relationships. Avoid recreating submissions.
3. The validated five-genome CheckM2 run is complete; preserve its report and record the results in the tracked summary without repeating the run. Consider targeted read-based or sequence comparisons if deciding whether NCPPB 4353's Hybracter or Unicycler sequence is the better analysis reference.
4. Register new Unicycler runs in the main assembly inventory **only after reviewing the catalogue generator's tracked-file input rules**, verifying any exclusions and ensuring that registration does not overwrite existing preferred-analysis assemblies or submission statuses.
5. Follow GenBank submissions through processing and accession assignment separately from assembly generation.

## Disk cleanup provenance

On 21 December, a guarded ALE cleanup removed three eligible Slovenian SAMs (15.20 GiB apparent size), logged locally to `si-dec-2026/hybracter-hybrid/ale_cleanup_20261221T173003418362Z.jsonl`. Subsequently, 62 intermediate BWA SAM files totalling 140.80 GiB apparent size were removed from completed NCPPB and Slovenian Hybracter `processing/complete/bwa` directories; final assemblies and polishing-stage FASTAs were preserved. Disk space subsequently measured approximately 242–244 GB available on an 885 GB `/data` volume. Deleted SAMs may be regenerated if old Snakemake steps are rerun. No claim is made that full original Hybracter workflows can resume without regenerating those intermediate files.
