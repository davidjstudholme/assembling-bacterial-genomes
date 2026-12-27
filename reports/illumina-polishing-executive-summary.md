# Executive summary: what does Illumina add to ONT-based bacterial genome assembly?

**For Paul — Exeter Sequencing Facility | Updated 26 December 2026 | Preliminary, retrospective analysis**

## Principal finding

**For most successful ONT-based bacterial assemblies, subsequent Illumina polishing makes very few nucleotide-level changes.** A smaller group of isolates accounts for the overwhelming majority of such changes. **The potentially larger benefit of Illumina is as an independent diagnostic dataset**: short-read agreement, coverage and local sequence evidence can help identify problems with repeat representation, chromosome ends and assembly structure that warrant long-read-supported investigation. This structural benefit is plausible and illustrated by a detailed case study, but **its frequency across isolates has not yet been measured**.

The same Illumina data also have two distinct contingency uses: producing an informative short-read-only draft when ONT sequencing is inadequate, and potentially revealing small plasmids overlooked in an ONT-first workflow. These benefits should not be conflated with polishing.

## Quantitative results: 46 complete hybrid assemblies

We compared Hybracter **Medaka-round-2** assemblies with their **final Polypolish/Pypolca** assemblies, using audited full-length sequence comparisons, across **23 NCPPB and 23 Slovenian isolates**. These are sequential stages of a hybrid workflow, **not** a controlled comparison between independently assembled ONT-only and hybrid genomes.

| Metric | NCPPB (23) | Slovenia (23) | Combined (46) |
|---|---:|---:|---:|
| Median changed nucleotide bases per genome | 3 | 3 | **3** |
| No nucleotide differences | 2 | 5 | **7** |
| Five or fewer changed bases | 14 | 22 | **36 (78.3%)** |
| Total changed bases | 817 | 51 | **868** |

The five largest counts were **NCPPB 2436 (318)**, **2755 (142)**, **2982 (112)**, **2388 (104)** and **761 (66)**. Together these account for **742/868 = 85.5%** of all changed bases; the other 41 isolates together account for 126. The observed distribution is therefore highly skewed.

These are *changed nucleotide bases* between two stages, **not** independently verified corrected errors, single-nucleotide difference (SND) counts, or counts of distinct indel events. The earlier MUMmer-derived NCPPB totals (675 SNDs, 124 indel bases, 799 combined) and earlier Slovenian 32-event count measure **different units/by different procedures**; they should not be substituted for the now consistent 46-genome changed-base analysis. In particular, stagewise Polypolish/Pypolca log counts are not equivalent to net sequence changes.

Detailed cohort data: [46-genome table](../polishing-analysis/hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv) and [cross-project synthesis](../polishing-analysis/ILLUMINA_AUGMENTATION_SYNTHESIS_2026-12-26.md).

## Structural case study: NCPPB 2436

A large polishing signal proved useful as a **reason to investigate**, not itself a structural diagnosis. The original automated Hybracter assembly comprised a **5,344,271-bp chromosome** and no detected plasmids. Following extensive read-backed manual analysis we obtained a **5,328,449-bp chromosome** with both reconstructed joins supported by sequence evidence. The 15,822-bp difference corresponds to an unsupported extension at the original assembly end, associated with a difficult inverted-repeat structure.

This work relied on **both ONT and Illumina**: long reads were essential to place and bridge the repeat arms and support chromosome connectivity; short reads contributed coverage, junction and polishing evidence and helped expose discordant regions. The structural repair was **not performed automatically by Polypolish or Pypolca**. Polishing by itself should not be described as capable of detecting or fixing a 15.8-kb structural error.

For the **structurally repaired** sequence, a separate careful Pypolca run proposed **127 substitutions**, **126 retained** after review. One proposed **G→C** edit inside the repeat was rejected because copy-anchored ONT reads strongly supported G and the C-supporting Illumina alignments had very low mapping quality. Three nearby repeated motifs retain explicitly documented copy-specific nucleotide uncertainty, despite extensive short-read and long-read checks. Thus Illumina polishing can both improve consensus sequences and introduce errors when near-identical repeats confuse short-read placement.

**Do not conflate the two comparisons:** **318 changed bases** describes the original *Medaka2 → automated Hybracter final* difference; **127 proposed / 126 retained substitutions** describes a *later, separate polishing pass on the manually reconstructed chromosome*.

For scientific provenance, **Hybracter's actual automated output has already been submitted to NCBI with its raw reads** and is intended to be **publicly released first**. The 5,328,449-bp manually curated, dnaA-oriented chromosome is intended as a **subsequent version-2 assembly update after version 1 is public**; it has not been submitted yet. BioProject **PRJNA1437458**, BioSample **SAMN66384703**. This is an explicit two-release decision by the submitter, not an invitation to replace version 1 before release.

Detailed evidence: [NCPPB 2436 handover](../polishing-analysis/NCPPB_2436_HANDOVER.md) and [case-study lessons](../polishing-analysis/NCPPB_2436_ILLUMINA_POLISHING_LESSONS.md).

## What does this mean for the sequencing facility?

**1. Routine nucleotide refinement.** In the tested high-coverage hybrid datasets, the *typical* final polishing effect is small: median three changed bases. The results do not establish whether those few changes are correct or necessary, nor can they be generalized without qualification to lower-quality ONT data, different basecalling models or genome compositions.

**2. Detecting exceptional assemblies.** A high number or unusual localization of polishing differences, discordant read coverage, mapping ambiguity or disagreements near repeat junctions can provide **warning signs** for structural review. The scientific gain can greatly exceed the raw change count when this leads to a validated repair. But we have **not demonstrated that large polishing counts reliably predict structural problems**. The remaining outliers (NCPPB 2755, 2982, 2388 and 761) and a selection of low-change genomes need explicit read- and assembly-based structural classification.

**3. ONT-failure contingency.** When long-read yield or quality is inadequate, Illumina reads can support a useful draft assembly without immediate resequencing. In NCPPB 1106, short-read-only Unicycler assembled **6,264,407 bp in 303 contigs** (N50 **76,771 bp**) versus a severely incomplete **158,339-bp Hybracter output**; CheckM2 estimated 100.0% completeness and 0.56% contamination, with the documented model-version warning and usual caveats about quality estimates. This is a concrete benefit, although not a complete genome.

**4. Small-plasmid retention and independent recovery — now an experimentally supported case.** In **NCPPB 994**, an Illumina-only Unicycler run reconstructed a **15,957-bp circular candidate absent from the final Hybracter genome**, with ~**1,402×** unique-placement Illumina coverage (about fourfold chromosomal depth) and **1,333** high-quality reads from **911** templates spanning its circular junction. Remarkably, Plassembler's internal short-read graph already reconstructed the **identical circular sequence**, but hybrid Unicycler failed on an invalid long-read plasmid FASTQ and the output was empty. In the upstream ONT Filtlong dataset **16,057 distinct high-MAPQ read names** aligned to the candidate, whereas **none** mapped from Hybracter's selected ONT subset. **16,055/16,057 (99.99%)** of candidate-aligning upstream ONT reads were shorter than the selected subset's observed 24,405-bp minimum. This is direct evidence of **plasmid information lost in long-read selection and final hybrid reporting**, *not* a fundamental inability of ONT to sequence plasmids or proof Illumina alone is more accurate. Plasmid gene identity, sample provenance and contamination controls are pending, and one case is insufficient to establish prevalence. See [small-plasmid survey and read-level evidence](../docs/short-read-first-unicycler-dec-2026.md).

**5. Gene prediction.** Earlier Slovenian Prodigal comparisons found altered predicted CDS counts in **14/23** assemblies. A changed CDS count is **not** proof of repaired coding sequence or loss of whole genes. For Slovenian isolate 17, the five-CDS net count difference involved a dispersed combination of predictions and boundary changes, not five proven lost genes; see [locus review](../docs/slovenian-17-prodigal-locus-review.md).

**6. Batch efficiency.** Sequencing Illumina alongside ONT provides an immediate fallback for failures and a common orthogonal QC dataset. Whether it is economically worthwhile for every isolate requires facility-specific batch pricing, long-read failure rates, turnaround and the number of validated consequential corrections—not raw polishing counts alone.

## Current interpretation and next study

The results **strongly support a small median nucleotide-level effect** of Illumina polishing in this particular 46-isolate retrospective dataset. They **suggest a less frequent but potentially substantial structural diagnostic benefit**, demonstrated in detail for NCPPB 2436, without yet showing how often it occurs. They also document failure modes due to repeated sequences and an effective short-read rescue pathway.

The next step should be a **blinded-to-polishing-count, evidence-based structural review across all 46 genomes**, starting with the other high-change NCPPB outliers and including some low-change controls. Separate categories should distinguish confirmed structural defects, ambiguous repeats, purely nucleotide-level differences and cases not yet checked. Then evaluate association with polish counts, empirical ONT depth/read characteristics and independent nucleotide accuracy metrics, rather than assuming that more edits imply more value.

**Bottom line for facility planning:** Retain Illumina as a complementary capability for polishing, structural troubleshooting, short-read rescue and potential plasmid recovery; **do not yet claim that it is required for every successful ONT genome or that the costs are justified in all batches**.

---

**Methods and supporting evidence:** [Detailed polishing report](illumina-polishing-dec-2026.md), [cross-project synthesis](../polishing-analysis/ILLUMINA_AUGMENTATION_SYNTHESIS_2026-12-26.md), [46-genome stage-comparison table](../polishing-analysis/hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv), [Dorado read-quality results](../polishing-analysis/dorado_read_quality.tsv), [NCPPB variant-level checks](../polishing-analysis/ncppb_net_dnadiff.tsv).

*All reported sequence differences are differences between assemblies, not independently established improvements in genome accuracy.*
