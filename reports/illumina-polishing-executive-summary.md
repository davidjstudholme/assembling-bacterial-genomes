# Executive summary: does Illumina polishing help after ONT sequencing?

**For Paul — Exeter Sequencing Facility | Preliminary findings, 21 December 2026**

**Short answer:** **Yes, Illumina polishing changes the ONT/Medaka consensus, sometimes substantially, and can affect predicted genes.** For many isolates the changes are few or absent. Our results support keeping Illumina available when accurate individual nucleotides and coding sequences are important, but **do not yet establish that every change is correct, or that Illumina is necessary for every sample**.

### Terminology

We use **single-nucleotide difference (SND)** rather than *single-nucleotide polymorphism (SNP)* because the comparisons concern successive assemblies of the **same isolate**, not biological polymorphism. An SND or indel in this report is an assembly difference, **not necessarily a confirmed sequencing error or correction**. MUMmer's source output field remains named `TotalSNPs`.

### What we observed

- **46 completed bacterial hybrid assemblies** were assessed across two December 2026 projects (23 NCPPB and 23 Slovenian). These are retrospective comparisons of Hybracter's **Medaka-round-2** assembly against its final **Polypolish/Pypolca** assembly, not independently validated ONT-only and hybrid assemblies.
- **NCPPB isolates:** 21/23 final assemblies differ from their Medaka-2 versions. Whole-assembly alignments identify **675 single-nucleotide differences (SNDs) and 124 bases involved in insertions or deletions**, totalling **799 aligned nucleotide-level differences**. Changes are heavily concentrated in five isolates (**724/799; 90.6%**). NCPPB_2436 has **227 SNDs and 74 indel bases**, but its unusually large signal needs additional sequence-context inspection.
- **Slovenian isolates:** 18/23 chromosomes differ after Illumina polishing, with **32 net edit events**: seven substitutions, one insertion and 24 deletion events (43 deleted bases). An Illumina-read agreement metric (ALE) improves in 17/23, worsens in one and is unchanged in five. These results predominantly concern chromosomes; plasmids were not fully assessed.
- **Predicted genes:** In the Slovenian collection, Prodigal CDS counts changed in 14/23 assemblies. This indicates possible annotation consequences; it does **not** prove that a coding-sequence error or frameshift was repaired.
- **ONT yield and quality:** In NCPPB, fewer final aligned differences are associated with longer *original* pass reads (Spearman rho **−0.517** for read N50) and a higher fraction of bases in reads with mean Q≥20 (rho **−0.515**). Total original ONT yield shows essentially no association (rho **−0.037**). The Slovenian dataset does not show comparable strong patterns. These are exploratory associations, not predictors validated for routine use.


### An additional benefit: Illumina as a contingency

**Illumina also provides a plan B when ONT sequencing fails or yields too little usable data.** Even if a complete hybrid assembly cannot be produced, sufficient Illumina reads can often support a useful short-read-only draft assembly, preserving much of the scientific value of the sample without requiring immediate resequencing. Such assemblies will generally be more fragmented and less reliable for resolving repeats, plasmid structure and chromosome closure than a successful long-read/hybrid assembly. This contingency benefit is **separate from**, and not captured by, the nucleotide-polishing comparisons above.

### Batch sequencing and a short-read-first rescue workflow

When many isolates can be submitted together, **including Illumina for the whole batch can be more efficient than requesting additional sequencing piecemeal after individual ONT failures**. This pre-emptive fallback reduces the risk of losing time to a second submission or sequencing round. It is especially attractive when samples are valuable or time-sensitive, although the overall economics depend on batch pricing and failure rates.

A pragmatic **two-track assembly strategy** is:

1. **Adequate ONT data:** proceed with the standard ONT-first hybrid assembly and assess Illumina polishing.
2. **Failed or inadequate ONT data, but adequate Illumina data:** proceed **short-read-first**, producing and quality-checking an Illumina-only draft assembly without waiting for repeat ONT sequencing. Revisit long-read sequencing later only if assembly completeness, repeat resolution or plasmid structure is essential.

For a sequencing facility, this contingency should be considered alongside polishing benefits. The present study does not quantify failure-recovery cost savings or establish a universal ONT-yield threshold.

### Small-plasmid recovery: a further reason to retain Illumina

**Short-read-first assembly can recover small plasmids missed by ONT-first assembly, even when the ONT chromosome assembles successfully.** Small circular plasmids, especially those under approximately 20 kb, can be underrepresented in some ONT libraries or overlooked by long-read assembly algorithms. Where plasmid discovery matters, it is therefore worth examining an Illumina-only or short-read-first assembly and its graph alongside Hybracter's final result, rather than using short-read assembly solely for failed ONT samples. Candidate plasmids need validation through sequence coverage, circularity, repeat structure and agreement with available ONT reads; short reads do not always resolve complex plasmids.

**Project-specific qualification:** published underrepresentation is strongest for ONT ligation-based library preparation; this project's rapid barcoding protocol may mitigate that source of bias. Plasmid recovery has **not** yet been compared systematically in our December datasets. Relevant evidence: Wick et al., [*Recovery of small plasmid sequences via Oxford Nanopore sequencing*](https://pmc.ncbi.nlm.nih.gov/articles/PMC8549360/), and Wick & Holt, [*Assembling the perfect bacterial genome using Oxford Nanopore and Illumina sequencing*](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010905).

### Practical interpretation

**Illumina often adds relatively little polishing for a successfully assembled isolate, but for some isolates it changes many bases; it also offers a short-read assembly fallback if ONT sequencing fails.** Reasons to retain it include possible base-level refinement and gene-prediction integrity, **plus its contingency value when ONT reads are inadequate**.

**What we cannot yet say:** How many differences are verified error corrections, whether longer or higher-Q reads *cause* lower error rates, which isolates can safely omit Illumina, or whether its benefit justifies the additional cost and turnaround time. Addressing those questions requires independent evidence (for example, held-out reads, validated loci or trusted reference sequences) and controlled ONT-only/hybrid comparisons.

### Specific outstanding observation

In NCPPB_2436, **60 of 187** extracted Polypolish comparison-context regions (32.1%) fall in the first 20 kb—just **0.37%** of its 5.34-Mb chromosome. These approximate *stagewise* positions must not be mistaken for exact positions of the 301 *net* aligned differences. Circularisation, origin placement, local repeats, and alignment behaviour need review.

**Detailed technical report and reproducible methods:** [Illumina polishing investigation](illumina-polishing-dec-2026.md), [Dorado QC metrics](../polishing-analysis/dorado_read_quality.tsv), [NCPPB whole-assembly differences](../polishing-analysis/ncppb_net_dnadiff.tsv), [slovenian results](../si-dec-2026/polishing-qc/results-all/pairwise_changes.tsv).

*Interpret all numbers as changes **between assemblies**, not independently verified corrections.*


### Initial Illumina-only rescue result: NCPPB_1106 (21 December 2026)

A short-read-only Unicycler v0.5.1 assembly using the existing project-12388 Illumina pair produced **6,264,407 bp across 303 contigs** (N50 **76,771 bp**, longest contig **238,113 bp**, GC **58.49%**) for NCPPB_1106, whereas the incomplete Hybracter output contained **158,339 bp across five contigs**. CheckM2 v1.1.0 reported **100.0% estimated completeness and 0.56% estimated contamination** (specific neural-network model; 5,733 predicted CDS). This is compelling initial evidence for the **contingency value of Illumina-only assembly** when ONT-based assembly is unsuccessful, but it is a **fragmented draft**, not a closed genome. Species identification, independent read QC and contig-level contamination review are still needed. No circular contigs were indicated by Unicycler, and high-depth short graph segments must not be presumed plasmids. **Software warning:** CheckM2 emitted an `InconsistentVersionWarning` because a model saved with scikit-learn 1.6.1 was loaded using 1.10.0; verify compatibility and rerun if necessary before treating quality figures as final. The quality report is local at `short-read-first/checkm2-NCPPB_1106-v2/quality_report.tsv` and is **not yet tracked in GitHub**.


### Follow-up to Paul's question about Slovenian isolate 17

The **five fewer predicted CDS in isolate 17 are a net annotation-count difference, not evidence of five contiguous lost genes or a disrupted operon**. Direct comparison of the existing Medaka-2 and Pypolca Prodigal GFFs, accounting approximately for the one-base coordinate shift, found **4,212 unchanged CDS coordinates**, **18 unmatched original predictions** and **13 unmatched final predictions**. Altered predictions occur at dispersed loci; some are boundary shifts rather than entire gene losses. The exact deletion site, affected proteins and any gene-function/operon implications remain to be validated. See [sample 17 locus-review note](../docs/slovenian-17-prodigal-locus-review.md).
