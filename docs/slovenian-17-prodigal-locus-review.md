# Slovenian isolate 17: are the five fewer Prodigal CDS contiguous?

**Exploratory annotation review — 21 December 2026**

## Question raised by Paul O'Neill

The existing comparison of Medaka round 2 and Pypolca for Slovenian isolate 17 reports **4,230 versus 4,225 Prodigal CDS**, a net reduction of five, following **one single-base deletion** in the assembly. Does this reflect a block of five neighbouring genes, possibly an operon?

## What the tracked annotation files show

The full gene-coordinate sets in
- `si-dec-2026/polishing-qc/results-all/prodigal/17/medaka_rd_2.gff`
- `si-dec-2026/polishing-qc/results-all/prodigal/17/pypolca.gff`

were compared directly. A **single-base positional offset** was allowed for CDS downstream of the indel, using a breakpoint window near 2.434–2.436 Mb *inferred from the gene-coordinate shift*. This is an approximate matching exercise, **not independent localization of the variant**.

Under this coordinate-offset matching, **4,212 of 4,230** original CDS have identical adjusted start/end and strand coordinates in the final assembly. **18 original CDS coordinates are unmatched and 13 final CDS coordinates are unmatched**. Their difference is the observed net loss of five annotations. Some unmatched pairs overlap but have altered start/end positions, rather than indicating truly absent genes. The altered/unmatched annotations are **not all in one contiguous cluster**: examples occur near **0.428, 0.549, 1.044, 1.488, 1.764, 1.860, 1.969, 2.47, 3.65, 4.01, 4.12, 4.19, 4.29 and 4.45 Mb**.

**Conservative conclusion:** the aggregate reduction of five CDS **does not imply the physical loss of five neighbouring genes or an operon**. No operon inference can be made from this comparison. These data suggest gene-calling differences at multiple dispersed loci, including altered predicted boundaries. The vast majority of CDS are unchanged after accounting for coordinate shift.

## Limitations and follow-up

- Locate the *actual* one-base deletion using exact whole-genome comparison of Medaka2 and Pypolca sequences; compare both FASTAs and confirm orientation/circular origin. The coordinate-offset breakpoint above is only an inference from GFF matching.
- Carry out **locus-level matching** by sequence homology/overlap and inspect translated proteins at affected locations. Annotation totals and exact-coordinate matching alone can overcount truly different genes.
- Rerun Prodigal in an explicitly controlled mode with documented training settings or a fixed training model if feasible. Whole-genome model re-estimation could cause distal prediction changes despite a single nucleotide edit; this mechanism has not yet been demonstrated for this isolate.
- Assess possible operons only after identifying actual neighbouring genes and functional/strand relationships; use appropriate annotations and, if claiming an operon, additional evidence.

**Suggested wording for Paul:** "For sample 17, the count of predicted CDS decreased by five, but this is a *net change across the genome*, not the disappearance of five adjacent genes. A preliminary coordinate-level comparison indicates that most gene predictions are unchanged and the altered predictions are dispersed. We have not identified an operon affected by this change."

This is preliminary exploratory analysis based on the repository's Prodigal GFF files, **not** a biologically validated assessment of gene loss or frameshift correction.
