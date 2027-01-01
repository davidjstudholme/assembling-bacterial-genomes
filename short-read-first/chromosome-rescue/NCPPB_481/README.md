# NCPPB 481 chromosome rescue

**1 January 2027; approved preferred analysis assembly; NCBI replacement pending.**

Recorded isolate: *Xanthomonas axonopodis* pv. *biophyti*, PRJNA742925, SAMN42278566, SUB16687085. GenBank queried chromosome and plasmid topology; Fix submission access requested on 29 December. See [submission checkpoint](../../../docs/ncbi-submission-checkpoint-2026-12-30.md).

## Original assemblies

| Input | Contigs | Total bp | Longest bp | N50 bp |
|---|---:|---:|---:|---:|
| Hybracter | 4 | 4,972,896 | 4,941,137 | 4,941,137 |
| Unicycler v0.5.1, Illumina-only | 99 | 4,916,481 | 572,208 | 219,419 |

Hybracter per-contig stats explicitly mark the chromosome as non-circular despite Complete=True. Plasmid00001 (21,101 bp) is circular; plasmid00002 (10,267 bp) and plasmid00003 (391 bp) are not. Their reported short/long read copy numbers are respectively 2.19/2.2, 0.96/0.48 and 0.76/0.41. These are assembler classifications, not proof of biological replicon identity.

[Hybracter stats](../../../PRJNA742925/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_481_per_contig_stats.tsv) · [Unicycler log](../../../PRJNA742925/NCPPB_481.unicycler/unicycler.log) · [Hybracter input manifest](../../../PRJNA742925/hybracter.csv)

## Terminal screen

Submitter-supplied server output, 1 January 2027. SeqKit stats -a; chromosome extracted using seqkit grep; terminal 50 kb segments extracted with seqkit subseq. Minimap2 2.24-r1122: `minimap2 -x asm5 -c --eqx start.fasta end.fasta`; full assembly alignment: `minimap2 -t 8 -x asm5 -c --eqx chromosome.fasta PRJNA742925/NCPPB_481.unicycler/assembly.fasta`.

A single reverse-strand internal alignment of 1,196/1,198 matching columns connects chromosome intervals [4,924,823, 4,926,021) and [15,906, 17,104). This is **not** a direct terminal overlap. Coordinates are zero-based, half-open.

Unicycler contig 31 (32,569 bp) has two forward, exact, MAPQ 60 hits:
 
| Query interval | Chromosome interval | Matches |
|---|---|---:|
| [0, 15116) | [4926021, 4941137) | 15116/15116 |
| [25643, 32569) | [0, 6926) | 6926/6926 |

[Transcribed contig 31 PAF fields](contig31_terminal_hits.tsv) (not the complete alignment file).

The intervening [15116, 25643) interval is 10,527 bp. It is unaligned **between these two hits**; whether it occurs elsewhere, or corresponds to an assembler-labelled plasmid, remains to be investigated.

![NCPPB 481 candidate junction](candidate_junction.svg)

*Figure: evidence-derived schematic. The segment lengths are drawn approximately in proportion; the proposed insertion is not a validated closure.*

A simple trial inserts the interval between the existing chromosome end and start, without trimming either exact flank. Predicted chromosome length: 4,951,664 bp. Verify the exact matching anchors directly on FASTA before constructing a rotated candidate. The original Flye assembly_info.txt was not found at the expected path in the diagnostic command; do not infer missing or failed Flye data from that alone.

## Trial junction and fragment classification (1 January 2027)

The submitter verified both exact terminal anchors directly on the FASTA and generated a rotated chromosome candidate (original sequence from base 1,000,000 to end, contig 31 [15116,25643), original first 1,000,000 bp). Original sequence unchanged apart from insertion and rotation. The patch is [3941137,3951664) in the 4,951,664 bp candidate. Minimap2 asm5 (2.24-r1122) returned no PAF alignment of the patch to the original chromosome. This is not proof of absence of every shorter or divergent subsequence.

Minimap2 asm5 with -k11 -w5 -m30 -s30 -n2 -N50 -c --eqx identified exact, full-length, adjacent alignments of both non-circular plasmid-labelled contigs (MAPQ 60):

| Sequence | Length | Unicycler contig 31 interval | Rotated candidate interval |
|---|---:|---|---|
| plasmid00002 | 10267 | [15050,25317) | [3941071,3951338) |
| plasmid00003 | 391 | [25317,25708) | [3951338,3951729) |

Both are forward, 100% identity, no gap between the two hits. Their concatenation (10,658 bp) covers the 10,527 bp patch, plus 66 bp of the preceding original chromosome end and 65 bp of the following original chromosome start. Contig 31 aligns continuously across [3926021,3958590), with 32,569/32,569 matching bases, MAPQ 60. Plasmid00001 (21,101 bp) shows only repeated partial ~1,201 bp matches to the candidate (MAPQ 0); retain it unchanged pending read-based validation of its topology. The full reported PAF is local; [selected transcribed PAF fields](trial_junction_hits.tsv) are not the complete alignments.

![Fragment reintegration schematic](fragment_reintegration.svg)

*Figure: assembly-level evidence strongly supports chromosome fragment classification rather than independent plasmids; raw-read support and closure remain to be tested. The close-up enlarges the short overlaps for legibility.*

Proposed two-replicon trial assembly: 4,951,664 bp chromosome + 21,101 bp unchanged plasmid00001 = 4,972,765 bp. Compared with the original total 4,972,896 bp, this is a reduction of 131 bp (=66+65). The trial chromosome is 10,527 bp longer than the original. Do not remove contigs from the original assembly or approve this candidate until raw-read support for the joins and lack of evidence of additional independent copies are checked.

## Raw-read recovery and trial assembly (1 January 2027)

Submitter confirmed that `candidate_v0_two_replicons.fasta` contains 4,951,664 bp candidate chromosome plus unchanged 21,101 bp plasmid00001 (4,972,765 bp total, 2 contigs, 64.95% GC, no gaps). The two original SRA runs were recovered using prefetch and fasterq-dump 3.1.1 (--split-files, 8 threads), gzip compression, and SeqKit stats -a.

| Read file | Reads | Bases | Read N50 (bp) | Q20 (%) | Q30 (%) |
|---|---:|---:|---:|---:|---:|
| SRR29692761_1.fastq.gz | 2236479 | 559119750 | 250 | 97.12 | 92.92 |
| SRR29692761_2.fastq.gz | 2236479 | 559119750 | 250 | 96.13 | 91.32 |
| SRR30016545.fastq.gz | 39922 | 117013503 | 9797 | 86.79 | 77.2 |

Illumina read pairs: 2,236,479 (2 × 250 bp); combined input bases 1,118,239,500. Nanopore maximum read length 153,563 bp. Nominal input depth, calculated using the two-contig candidate size: Illumina 224.87×, ONT 23.53× (not aligned depth or the depth used by Hybracter). Raw reads reside on the submitter's server outside the repository. Checksums and mapping validation remain outstanding.

## Read-mapping evidence (1 January 2027)

Submitter-supplied mapping and depth output: minimap2 2.24-r1122 (`-ax sr` and `-ax map-ont`, 12 threads) and samtools 1.21. Both original four-contig and provisional two-contig assemblies were mapped independently with the same raw reads.

| Metric | Original | Trial |
|---|---:|---:|
| Illumina primary mapped reads | 4440309 (99.27%) | 4440317 (99.27%) |
| Illumina properly paired reads | 3885308 (86.86%) | 3885376 (86.86%) |
| Mate on different reference sequence | 736 | 318 |
| Mate on different reference sequence (MAPQ>=5) | 524 | 146 |
| ONT primary mapped reads | 38277 (95.88%) | 38277 (95.88%) |

The 72.1% reduction in high-MAPQ cross-reference mate mappings is consistent with the reconstruction, but a reduction in the number of reference sequences changes how this metric is counted; it is not independent proof of biological topology.

Depth screen: samtools depth -aa -Q 30 -G 0x800, base quality threshold 20 for Illumina and 0 for ONT, region 3940638–3952164 (1-based inclusive; 11,527 bp). Illumina mean/min/max 172.54/66/261; ONT 10.66/5/18. No zero-depth positions for either dataset.

A screen of primary ONT alignments (-F 0x904 -q 30) found one full-patch spanning read, SRR30016545.36430, reference positions 3933362–3955814 (1-based inclusive; length 22,453 bp), MAPQ 60. Parsing the supplied CIGAR gives M=22,258, I=120, D=195, soft-clipped=106 bases; maximum individual I=8 and D=9 bp. All three junctions lie inside M operations: J1 in a 168M segment, J2 and J3 in the same 545M segment. No large deletion/skip across the patch. M includes mismatches; exact identity requires the NM tag. This establishes strong direct read support for the reconstructed region, not independent proof of every aspect of replicon topology. See [transcribed CIGAR](ont_full_patch_spanning_candidates.tsv).

![Observed spanning read](spanning_read_evidence.svg)

*Figure: the observed full-patch spanning alignment, with 22,453 bp reference span and MAPQ 60.*

### Same molecule, original versus trial assembly

Submitter-supplied `samtools view -N` output and script summary (1 January 2027): identity estimated as 100 × (1 − NM / sum(M,I,D,=,X)). All alignments MAPQ 60, reverse strand. Flag 16 primary; flag 2064 supplementary.

| Assembly | Reference | Flag | Reference interval (1-based inclusive) | NM | Identity (%) |
|---|---|---:|---|---:|---:|
| Original | chromosome00001 | 2064 | 1–4150 | 101 | 97.580 |
| Original | chromosome00001 | 2064 | 4933362–4941137 | 197 | 97.482 |
| Original | plasmid00002 | 16 | 1–10267 | 250 | 97.576 |
| Original | plasmid00003 | 2064 | 1–391 | 1 | 99.744 |
| Trial | NCPPB_481_candidate_v0 | 16 | 3933362–3955814 | 547 | 97.577 |

Four original reference spans sum to 22,584 bp (4,150 + 7,776 + 10,267 + 391); trial reference span 22,453 bp. Difference 131 bp is consistent with 66+65 bp redundant terminal sequence. This is a single molecule with four alignments, not four independent reads. It now aligns continuously to one chromosome with comparable nucleotide identity, directly supporting the physical adjacency of both fragments and chromosome ends. The data do not alone exclude an independent duplicate replicon in the sample.

[Transcribed alignment summaries](spanning_read_comparison.tsv).

![Same read against original and reconstructed assemblies](spanning_read_comparison.svg)

*Figure: comparison of the same molecule's alignments, not an independent read count. Segments are shown in reference orientation; the mapped read is reverse strand.*

## Final sequence accuracy screen (1 January 2027)

Submitter ran bcftools/htslib 1.21, `mpileup -q 30 -Q 20 --ff 0xF04 -d 1000 -a FORMAT/DP,FORMAT/AD` against the two-replicon candidate, using the Illumina mapping BAM; `bcftools call --ploidy 1 -mv`. Three SNPs were called genome-wide and no indels, MNPs or multiallelic sites. None is in the reconstructed region and 500 bp flanks (3940638–3952164, inclusive). The three [transcribed candidate calls](illumina_variant_screen.tsv) have filtered depth 1, 2 and 1, respectively. No high-depth variant evidence justifies correcting these bases. Recommend retaining the candidate sequence unchanged; the low-depth positions are not independently validated by this screen. No new polishing was performed.

## DnaA orientation and CheckM2 (1 January 2027)

Dnaapler v1.4.0 in dnaapler-ncppb2436 (MMseqs2 20.ae60e, Pyrodigal 3.7.1) identified dnaA at input coordinate 1671317 on the reverse strand (as reported by tool). Best hit sp~Q3BZT1~DNAA_XANC5: 442/442 amino acids covered; 441 identical (99.77%). The chromosome was reverse-complemented and rotated; direct string-equivalence test confirmed no sequence-content change modulo reverse complement and rotation. Original plasmid00001 sequence retained. The resulting local FASTA `NCPPB_481_candidate_dnaA.fasta` contains 2 contigs, 4,972,765 bp, no gaps, 64.95% GC; file SHA256 `4aa63370f820802df2c6c18a9c14d24b9d9035748314e9ade2d69966d3ac22f6`.

CheckM2 1.1.0 in checkm2-validated, 8 threads, both assemblies processed together:

| Metric | Original | DnaA-oriented candidate |
|---|---:|---:|
| Completeness (%) | 100.0 | 100.0 |
| Contamination (%) | 0.18 | 0.18 |
| Coding density | 0.860 | 0.861 |
| Predicted CDSs | 4181 | 4183 |
| Contig count | 4 | 2 |
| Contig N50 (bp) | 4941137 | 4951664 |
| Total bp | 4972896 | 4972765 |

The predicted CDS count difference is an automated gene-call observation, not evidence of gain of biological genes. The reconstructed region has direct continuous spanning-read support, complete depth coverage, and no Illumina variant calls. Retain the sequence unchanged. Three low-depth variants elsewhere remain uncertain; evidence does not independently exclude separate copies of the fragments/plasmid topology alternatives. Candidate and QC results are confirmed by submitter output. On 1 January 2027 the FASTA checksum was verified locally and the candidate, original Hybracter and Unicycler assemblies, trial assembly, patch, evidence and read checksums were archived in [commit 33f32123](https://github.com/davidjstudholme/assembling-bacterial-genomes/commit/33f321231f6375b3ebed6443769fcca812ed7efa). See [candidate and evidence](../../../assembly_curation/NCPPB_481/README.md) and [archive manifest](archived_assemblies/manifest.tsv). The remote checksum record and manifest agree with the submitter's successful archival log; the sequence file is accessible. The submitter explicitly approved the reconstructed assembly as the preferred analysis assembly on 1 January 2027. The replacement FASTA is prepared; existing NCBI submission correction remains pending.

## Next steps

- [x] Compare contig 31 and the intervening segment against the whole original chromosome and all three plasmid-labelled contigs; both non-circular plasmid-labelled contigs match the candidate junction exactly.
- [x] Recover raw Illumina SRR29692761 and ONT SRR30016545; versions and read yields recorded. Record checksums with the validation evidence.
- [x] Verify exact anchors and construct rotated trial chromosome.
- [x] Assemble trial chromosome plus unchanged plasmid00001; confirmed total and replicon lengths.
- [x] Compare raw-read mapping against original four-contig and trial two-contig reference sets; record coverage and full-interval spanning support.
- [x] Examine exact identity and comparative mapping of the spanning read to original and trial assemblies.
- [ ] Count individual junction-supporting reads and screen for discordance/alternative arrangements.
- [ ] Investigate the internal inverted repeat and possible rearrangements if alignment or mapping support conflicts.
- [x] Screen candidate with Illumina haploid variant calling; no convincing candidate corrections, no variants in reconstructed region.
- [x] Orient chromosome to dnaA and verify exact sequence equivalence; compare CheckM2.
- [x] Archive original and trial sequences, patch, candidate and supporting evidence including read checksums (commit 33f32123).
- [x] Obtain submitter approval before changing assembly preference; retain low-depth and topology limitations.
- [ ] Coordinate with NCBI through the existing submission; no duplicate submission or unverified accession changes.

The curated analysis preference has changed to the approved reconstructed assembly. The original assembler preference, original FASTA, taxonomy and NCBI submission status remain unchanged. See the [replacement handover](../../../assembly_curation/NCPPB_481/README.md).
