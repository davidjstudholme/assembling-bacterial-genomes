# Assessing the added value of Illumina reads for ONT bacterial genome assemblies

*Working synthesis, 26 December 2026. Scope: hybrid bacterial genomes in two Exeter batches; preliminary analysis, not a causal technology comparison.*

## Main emerging hypothesis

**Most ONT-derived bacterial assemblies change very little following short-read polishing, while a minority show appreciably greater polishing differences and may warrant additional structural investigation.**

This requires two scientifically distinct evaluations:

1. **Nucleotide-level augmentation:** the number and types of differences between ONT-polished pre-Illumina consensus (Medaka round 2) and final Illumina-polished (Polypolish/Pypolca) sequence.
2. **Structural troubleshooting:** independent evidence that Illumina data helped detect or diagnose misassembly, repeats, unsupported extensions or other chromosome-structure problems. Polishing differences alone **do not measure** structural problems or establish that polishing fixed them.

A third, logically independent endpoint is **whether an observed change is actually correct**, ideally evaluated using independent evidence, not exclusively the same Illumina reads used to produce the change.

## Quantitative result from existing 46-genome dataset

Source: [hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv](hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv), based on verified full-length Medaka2-versus-Pypolca comparisons, not on unverified stage-level "difference blocks".

| Metric | NCPPB hybrid (n=23) | Slovenian hybrid (n=23) | Combined (n=46) |
|---|---:|---:|---:|
| Total net changed bases | 817 | 51 | **868** |
| Median changed bases/genome | 3 | 3 | **3** |
| Zero changed bases | 2 | 5 | **7** |
| Changed bases <=5 | 14 | 22 | **36 (78.3%)** |

The five largest net changes, all among NCPPB assemblies, are:

| Isolate | Net changed nucleotide bases |
|---|---:|
| NCPPB 2436 | 318 |
| NCPPB 2755 | 142 |
| NCPPB 2982 | 112 |
| NCPPB 2388 | 104 |
| NCPPB 761 | 66 |

Together **742/868 = 85.5%** of all changed bases. The 41 other assemblies account for 126. Counts represent **bases affected** by direct, independently audited stage-to-stage sequence differences, **not necessarily independent errors or verified corrections**. Structural analysis of these five must not be inferred from a high change count alone.

The old pooled `ont_long_coverage` field is capped and unsuitable for depth correlations; use `ont_filtered_bp / assembly_bp` as a clearly labelled *nominal input depth* or actual remapped depth. Earlier within-batch Spearman correlations were weak and exploratory; do not claim a causal effect of ONT depth/read N50 from these cohorts.

## Qualitative structural case study: NCPPB 2436

The original Hybracter v1 output (5,344,271bp) is **already submitted** with raw reads and is intentionally intended for **public release 1**, preserving automated pipeline provenance. The manually reviewed v2 (5,328,449bp) is a planned **separate subsequent versioned public release**, after v1 is public, using BioSample **SAMN66384703**, BioProject **PRJNA1437458**. The user expressly does **not** want a pre-release substitution of v1. Full evidence in [NCPPB_2436_HANDOVER.md](NCPPB_2436_HANDOVER.md) and [NCPPB_2436_ILLUMINA_POLISHING_LESSONS.md](NCPPB_2436_ILLUMINA_POLISHING_LESSONS.md).

- Evidence from both sequencing technologies helped evaluate a **15,822bp unsupported terminal extension**, reconstructed chromosome junctions and two near-identical 13.7kb inverted repeats. This was **manual structural finishing**, not an automatic sequence correction by Pypolca.
- Short-read policing proposed one copy-specific **G>C** change in a repeat that was contradicted by flank-anchored ONT evidence (34 high-quality **G**, 0 C); review restored G. In repeated motifs, short-read mapping could not unambiguously identify the copy even with 31-, 71-, 121-mer searches. These are **costs/limitations** of Illumina-based correction.
- The careful Pypolca run on the structurally corrected trial changed 127 nucleotides; **126 were retained** following review (not all independently proved correct).
- The original pre-Illumina Medaka2 vs complete Hybracter Pypolca difference was **318 changed bases**, which is **not the same comparison** as the post-structural-repair 127 changes. Never conflate these numbers.
- The curated chromosome is one 5,328,449bp contig, dnaA forward oriented; CheckM2 estimated 100% completeness, 0.03% contamination. These QC measures do not prove perfect base-level repeat accuracy.

**Interpretation:** Illumina reads can add high-value *diagnostic* information even when their ordinary polish changes are few; however, NCPPB 2436's repair was made possible by combined Illumina and ONT evidence and should not be attributed to Illumina alone.

## Next decisive analyses

1. **Classify structural evidence independently from polishing counts.** For each of 46 genomes, inspect graph/assembly circularity flags, full-vs-partial assembly alignment, unexplained large indels or extra terminal sequence, coverage discontinuities, supplementary long-read alignments, repeat-copy ambiguity and any documented manual correction. Record `none_detected`, `suspected`, `supported`, `resolved`, or `not_checked`, and provide a reproducible evidence file; don't treat `not_checked` as `none_detected`.
2. **Review the high-change NCPPB outliers** NCPPB 2755, 2982, 2388 and 761 first, comparing stage-level PAF/VCF and raw-read or log evidence for structural changes. The 104bp NCPPB 2388 net difference comparison previously required an exact-identical-contig workaround because of repeat mapping ambiguity; that alone is not proof of a biological misassembly.
3. **Establish assay specificity:** Use clearly defined structural warning indicators (e.g. partial/split alignments, high-concentration indel clusters, abnormal ONT/Illumina depth, large repeat-copy conflicts) and quantify how frequently each indicator corresponds to independently supported assembly structure issues. There may be structural errors with **few polishing edits** and many polishing edits without structural errors.
4. **Assess incremental value**, separately measuring (a) nucleotide changes; (b) validated increase in sequence accuracy; (c) confirmed structural diagnoses/repairs assisted by Illumina versus what ONT alone detects; and (d) failure modes due to repeat multi-mapping.
5. **Provide reproducible cohort summary and figures**, including the strongly skewed distribution of changed bases, NCPPB-vs-Slovenian strata, structural flags per isolate, mapped ONT depth/read N50, and case studies. Avoid implying the 46 are a random sample or all isolates in the wider repo.

## Working conclusion

Our observed data **strongly support** a *small typical nucleotide-level impact* of Illumina polishing (combined median **3 changed bases**, **78.3% of assemblies <=5**). They **suggest**, but do **not yet quantify**, a less frequent and potentially much more consequential *structural diagnostic value*. Confirm that with focused analysis of outliers and a systematic scan for structural flags among otherwise low-change assemblies.

## Future extension: retrospective plasmid-recovery audit

A dedicated [historical missed-plasmid audit roadmap and handover](RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md) now captures the long-term multi-project design, including reuse of existing assemblies, stringent plasmid confirmation and sample/NCBI provenance. **Do not expand retrospective analyses before reviewing the 46-complete-hybrid-genome survey**, which is running separately. NCPPB 994 has strong candidate evidence but remains a putative plasmid pending biological provenance checks; the NCPPB 4353 rescue isolate is excluded from the primary 46-genome denominator.
