# NCPPB 2064 chromosome rescue

Approved 2 January 2027; [curation record](../../../assembly_curation/NCPPB_2064/README.md). Results below are transcribed from the investigator's server outputs, 1–2 January 2027. Original assembly and historical versions are preserved separately.

![Proportional whole-chromosome and local reconstruction](reconstruction.svg)

## Reads and original assemblies

Recent Illumina SRR37629092 and ONT SRR37789909 (PRJNA1437458, SAMN56511367), historical independent MiSeq SRR2051463 (PRJNA264816, SAMN03142816). Facility FASTQs no longer available; no assertion of exact preprocessing equivalence. Independent Unicycler v0.5.1 short-only assembly: 199 contigs, 5,227,447 bp, N50 135,176 bp. Original Hybracter chromosome 5,269,038 bp, two circular plasmids (77,750 and 27,985 bp). Original Flye graph unavailable.

## Reconstruction

| Version | Chromosome bp | Total bp | Change |
|---|---:|---:|---|
| Original | 5269038 | 5374773 | Noncircular chromosome |
| V0 | 5265370 | 5371105 | Removed 3668 bp terminal internal duplicate; rotated by 1 Mb |
| V1 | 5265365 | 5371100 | Removed 5 bp duplicated CGACT junction overlap |
| V2 | 5293503 | 5399238 | Restored 28138 bp tandem unit |
| V3 | 5293503 | 5399238 | Four SNPs corrected |
| V4 | 5293503 | 5399245 | Two plasmid insertions (+7 bp) |
| dnaA-oriented | 5293503 | 5399245 | Exact reverse-complement rotation; plasmids preserved |

Original chromosome suffix [5265370,5269038) exactly matches [5237232,5240900), zero-based half-open. 225 unambiguous ONT read pairs connect termini; 210 have exact breakpoint 5265370→0 and 5 bp query overlap. Original rotated model: 303 spanning reads, 0 without indels ≥100 bp; 274 show 3673 bp deletion. V0: 303/304 clean; 275/304 spanning reads show local 5 bp deletion. 19 V1-specific 31-mers supported in both recent and historical Illumina; 27/29 V0-specific absent in recent and 29/29 absent historical.

V1 array [4235713,4265370) has identical 1519 bp direct repeats separated by 26619 bp. Copy-number anomaly ~2x seen in ONT depth and independent recent and historical Illumina k-mer abundance (regional baseline 354 and 71). Candidate V2 inserts 28138 bp unit; array [4235713,4293508) = 57795 bp. Central junction: 197 clean spanning ONT reads (102 forward,95 reverse); five reads also connect junction to an outer unique flank (SRR37789909.192290, .219465, .260208, .274172, .347192), align continuously to V2 versus split V0. One has a 394 bp insertion in both models. No single read spans the entire array and both flanks; expected counts under uniform starts were 1.765 for single and 0.127 for tandem at 3 kb flanks. The depth anomaly resolves in V2 (MAPQ0 medians 381/409 for units, flanks 403/386). Historical data corroborate dosage, not independently long-range arrangement.

## Sequence refinements

Coordinates are 1-based V2/V3 positions before V4 indels and dnaA reorientation.

| Replicon and position | Change | Evidence |
|---|---|---|
| chromosome 4274452 | A→G | Copy 2: 61/67 anchored reads G; copy 1 at 4246314: 75/80 A |
| plasmid 1 53772 | T→C | 567/568 anchored reads C |
| plasmid 1 63480 | C→A | 478/478 right-anchored reads A |
| plasmid 1 63990 | A→C | 569/571 anchored reads C |
| plasmid 1 54512 | CTT→CTTT | 680/692 ONT local haplotypes; 2 Illumina fragments |
| plasmid 1 57106 | AC→ACAGCCGC | 702/710 ONT local haplotypes; 2 Illumina fragments; overlapping 57107 call not applied separately |

Copy-specific SNP k-mer median counts A/G: NovaSeq 307/300; MiSeq 66/95. Plasmid repeat sharing complicates short-read assignment; SNPs confirmed with unique-marker-bearing ONT reads; indels have exact 15 bp local flanks, not distant anchor validation.

## Final validation

Minimap2 2.24-r1122, ONT map-ont and Illumina sr; secondary alignments suppressed. ONT primary mapped 355805/356628 (99.77%); Illumina primary mapped 19525607/19644520 (99.39%), properly paired 98.90%. All replicons 100% coverage breadth by samtools coverage. Mean depth ONT/Illumina: chromosome 418.863/475.525, plasmid1 733.804/790.479, plasmid2 1234.03/1571.16. bcftools haploid calls MAPQ≥30, baseQ≥20, excluded flags 0xF04, max depth 2000: zero ONT calls and eleven Illumina SNPs (depth 1–2 each), no remaining convincing discrepancy. CheckM2 and Dnaapler results in curation record.

## Archive and submission

Server final FASTA checksum verified by investigator; run `scripts/archive_ncppb2064_rescue.py` in a clean Git worktree to copy exact FASTA, compress originals/intermediates, collect evidence and update approved registry. No NCBI upload confirmed. Keep older original assembly and submission history separate.
