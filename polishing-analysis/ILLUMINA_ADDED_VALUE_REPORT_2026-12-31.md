# The added value of Illumina sequencing for ONT-based bacterial genome assembly

**Briefing for the Exeter Sequencing Facility (Paul) — 31 December 2026**

## Executive summary

A comparison of 46 complete-hybrid bacterial assemblies from two Exeter sequencing batches (23 diverse NCPPB isolates and 23 Slovenian isolates) shows that additional Illumina consensus polishing generally changes very few nucleotide bases. However, independent short-read assembly provides valuable complementary evidence for detecting missing small circular sequences and diagnosing major structural assembly deficiencies that standard completeness metrics can miss.

This is a retrospective workflow comparison, not a controlled ONT-only versus hybrid sequencing experiment. Its key implication is that the usefulness of Illumina data should be evaluated beyond the number of consensus changes.

## 1. Nucleotide-level polishing: small typical effect, marked outliers

The direct comparison of Medaka round 2 (ONT-polished consensus) with final Pypolca output quantified the net effects of the intervening Illumina polishing stages (Polypolish and Pypolca).

| Metric | NCPPB (n=23) | Slovenia (n=23) | Combined (n=46) |
|---|---:|---:|---:|
| Net changed nucleotide bases | 817 | 51 | 868 |
| Median changed bases per genome | 3 | 3 | 3 |
| Genomes with zero changes | 2 | 5 | 7 |
| Genomes with <=5 changed bases | 14 | 22 | 36 (78.3%) |
| Maximum changed bases per genome | 318 | 8 | 318 |

Five NCPPB outliers (2436, 2755, 2982, 2388 and 761) account for 742 of 868 changed bases (85.5%). These are nucleotide differences, not independently verified sequencing-error corrections. Nominal ONT input depth and N50 showed only weak exploratory within-batch associations with polishing changes; the cohorts do not establish a quantitative read-length or depth threshold that makes Illumina unnecessary. The sequencing and processing batches differ, and nominal input depth is not measured chromosomal coverage.

## 2. Small circular sequence recovery: a complementary benefit

All 46 complete-hybrid assemblies were compared with independent Illumina-only Unicycler assemblies. Of 7,364 circular-labelled or <=200 kb short-read contigs evaluated against the full original hybrid assemblies, one detected circular element was absent from the final hybrid output, in NCPPB 994. A second circular element (NCPPB 4273, 52,771 bp) was exactly identical to an already reported plasmid. No circular-labelled Unicycler contig was detected in the 23 Slovenian primary-cohort assemblies. The screen is not an exhaustive census of possible missing plasmids.

**NCPPB 994 (15,957 bp):** extensive Illumina junction support (911 distinct templates) and high-specificity ONT mapping establish a strong omitted circular-element candidate. The facility-filtered upstream ONT dataset contained 24,556 candidate PAF alignment records (24,524 MAPQ>=20), whereas the Hybracter-selected ONT subset yielded none under the same mapping criteria. These are alignment records, not unique molecules. The identical element existed in Plassembler's internal short-read graph, but its internal hybrid Unicycler run failed without emitting it. Predicted ParB is compatible with plasmid maintenance, though not diagnostic. The result demonstrates loss of representation during the workflow, not an intrinsic inability of ONT to sequence the element or proof that length selection was the sole cause.

**Historical examples (separate incomplete-hybrid stratum):** pre-existing historical hybrid Unicycler assemblies of three Xanthomonas pv. cyamopsidis isolates retained small circular elements absent from the original incomplete Hybracter assemblies. The recovered original SRA libraries provide cross-technology support:

| Isolate | Element (bp) | Illumina mean depth | ONT MAPQ>=20 read names | ONT junction-span read names | ONT near-full-length read names |
|---|---:|---:|---:|---:|---:|
| NCPPB 2997 | 1,854 | 6,978x | 22 | 15 | 10 |
| NCPPB 2998 | 1,854 | 1,741x | 6 | 3 | 3 |
| NCPPB 3204 | 1,858 | 5,132x | 145 | 73 | 60 |

Near-full-length is >=90% union of candidate reference alignment spans per read (minimap2 MAPQ>=20); junction span means a single alignment extends >=100 reference bp either side of the original junction in a rotated whole-assembly reference. No claim of gap-free exact junction sequence, independent biological replication, or physical plasmid topology is made. The older Unicycler runs used both read technologies; the isolated circular graph structures were already present in their short-read graph stages. The two 1,854 bp sequences are identical; the 1,858 bp candidate differs by four cytosines in a homopolymer, whose exact biological length remains uncertain. Shared sample provenance or contamination is not excluded. These cases are not added to the 46-complete-genome denominator.

### Literature context (added 1 January 2027)

Natural Xanthomonas miniplasmids below 3 kb have long been documented: [Dittapongpitch & Ritchie, 1993](https://doi.org/10.1094/Phyto-83-959) reported 1.7–2.5 kb size classes, [Weng et al., 1996](https://ejournal.sinica.edu.tw/bbas/content/1996/2/bot372-01.pdf) characterized the high-copy approximately 1.8-kb pXV64, [Baldini et al., 1999](https://doi.org/10.1006/plas.1999.1404) described the 1,738-bp pXG33, and [Kim et al., 2006](https://doi.org/10.1016/j.plasmid.2006.03.001) sequenced the 1,315-bp pXAG82. The three historical 1,854–1,858 bp cyamopsidis candidates therefore have a biologically plausible miniplasmid size, although homology to the published plasmids, replicon identity and precise biological provenance have not been established. NCPPB 994 is larger and is considered separately.

Especially relevant to sequencing strategy, [Carpenter et al., 2019](https://doi.org/10.1093/gbe/evz085) explicitly considered small-replicon exclusion by long-read library size selection, recovered approximately 1.8-kb plasmids separately from their PacBio sequencing, and reported that their reassembly of strain 8ra did not capture the previously characterized 1.3-kb pXAG82. This is published precedent for missing small plasmids in long-read genome studies, not evidence that the same omission mechanism operated in our Hybracter cases. The original primary/historical cohort counts are unchanged. See the [annotated miniplasmid literature and full references](RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md#1-january-2027-published-precedent-for-xanthomonas-miniplasmids-and-their-omission-from-genome-assemblies).

## 3. Structural assembly diagnosis: potentially much larger effect

**NCPPB 2371:** independent Illumina-only assembly revealed three contigs totaling 136,185 bp with no alignment to the hybrid final assembly. Follow-up established that this was chromosomal sequence already present in the original Flye assembly but subsequently omitted. Graph audit localized disappearance to final internal Unicycler cleanup in the Plassembler workflow. Combined long- and short-read evidence enabled restoration of a 138,677 bp chromosome prefix and reclassification of sequence previously labelled plasmid-derived. The reconstructed representative chromosome and retained plasmid total 5,305,189 bp, versus 5,166,516 bp in the original Hybracter output (net gain 138,673 bp). CheckM2 completeness changed only from 99.99% to 100%, with contamination unchanged at 0.22%. Subsequent Polypolish and careful Pypolca introduced **zero** nucleotide changes, verified by sequence equality. This illustrates that consensus-polishing metrics and marker-based completeness alone would miss a major structural deficiency. Alternative chromosome configurations were supported by long reads; one representative configuration was prepared for deposition.

**NCPPB 2436:** combined ONT and Illumina evidence helped diagnose an unsupported 15,822 bp terminal extension and repeat-associated assembly problems. Manual structural finishing was required. A copy-specific Illumina-proposed substitution was contradicted by flank-anchored ONT evidence, demonstrating that short-read polishing also has limitations in repeats. The original and curated outputs are preserved for planned successive public versioned release; the original is not to be replaced before its release.

## Practical implications for future sequencing

- For projects requiring high-confidence complete bacterial genomes, evaluate short-read data for **three** distinct purposes: consensus refinement, recovery of omitted circular elements and independent structural QC.
- Retain access to upstream ONT reads; depth-based or length-based subsampling should not eliminate access to shorter molecules when investigating small replicons.
- Preserve pipeline intermediates and check independent short-read-first assembly against the complete final long-read-first/hybrid assembly, not just its chromosome.
- Report consensus changes independently from validated corrections and structural recovery. Review high-impact discrepancies with read mapping from both technologies; be particularly cautious in repeats and homopolymers.
- Record ONT yield, read-length distribution, library protocol and filtering choices, and retain low-yield isolates as a distinct rescue stratum. The present data cannot specify a universal minimum ONT depth or demonstrate cost-effectiveness across all bacterial species or library preparations.

## Conclusion

For most genomes in the studied batches, Illumina polishing made only minor nucleotide changes. The less frequent but much larger benefits of Illumina-based independent assembly and cross-technology validation are potentially more important: missed sequences can be recovered and major assembly deficiencies can be detected even when conventional QC is excellent. ONT remains essential for resolving long repeats and structural configuration. The two technologies provide complementary evidence, and the observed failures motivate improved workflow QC rather than a blanket technology preference.

## Reproducibility and source records

- [46-genome net polishing table](hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv)
- [Polishing comparison methods and results](README.md)
- [Earlier quantitative synthesis and NCPPB 2436 lessons](ILLUMINA_AUGMENTATION_SYNTHESIS_2026-12-26.md)
- [Short-read-first cohort methods and NCPPB 2371 structural reconstruction](../docs/short-read-first-unicycler-dec-2026.md)
- [Retrospective circular-element audit and original read accessions](RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md)
- Scripts: [net polishing](../scripts/measure_net_illumina_polishing.py), [candidate inventory](../scripts/inventory_unicycler_plasmid_candidates.py), [assembly comparison](../scripts/compare_unicycler_vs_hybracter_candidates.py).

The report summarizes observed terminal outputs and versioned repository records, not newly rerun analyses. Remaining biological identity, provenance and sequence-version decisions are tracked separately.
