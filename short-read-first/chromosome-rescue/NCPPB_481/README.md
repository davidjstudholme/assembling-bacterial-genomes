# NCPPB 481 chromosome rescue — initial screen

**1 January 2027; provisional, no curated assembly or submission change.**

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

## Next steps

- [ ] Compare contig 31 and the intervening segment against the whole original chromosome and all three plasmid-labelled contigs; investigate possible duplication or misclassification (especially the 10,267 bp contig).
- [ ] Recover raw Illumina SRR29692761 and ONT SRR30016545, which are specified by the tracked manifest. The initial depth-limited find command returned no FASTQs; locate other local copies or recover from SRA. Record actual versions, read yields and checksums.
- [ ] Construct a provisional candidate only after checking the inferred exact sequence anchors. Map raw reads competitively against the trial chromosome and unmodified plasmid-labelled contigs; inspect coverage, unique read junction support, discordance and alternative arrangements. Test both joins plus full-interval spanning if read lengths permit.
- [ ] Investigate the internal inverted repeat and possible rearrangements if alignment or mapping support conflicts.
- [ ] Validate sequence accuracy, replicon topology and CheckM2; retain the original FASTA and archive the supporting evidence. Document whether closure is proven or inferred.
- [ ] Coordinate with NCBI through the existing submission; no duplicate submission or unverified accession changes.

No assembly preference, taxonomy, original assembly, or submission status has been changed.
