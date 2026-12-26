# Lessons from finishing NCPPB 2436: what Illumina polishing can and cannot do

*26 December 2026 — concise case-study summary; see [detailed handover](NCPPB_2436_HANDOVER.md) for methods, coordinates and evidence.*

## Main conclusion

**Illumina-based polishing is worthwhile for refining a structurally validated long-read bacterial assembly, but short-read mapping ambiguity can create incorrect copy-specific corrections in near-identical repeats.** High average Illumina depth does not remove this limitation. Evaluate polishing changes, not only polishing reports.

## Evidence from NCPPB 2436

1. **Structural finishing came first.** The starting long-read chromosome contained an unsupported 15,822-bp terminal extension. Long-read examination and read-backed reconstruction supported a corrected 5,328,449-bp circular chromosome, including a validated 10-bp reconstruction at a join. These structural changes could not safely be inferred from a polishing quality score.

2. **Pypolca was valuable.** A real (not `--no_polish`) careful Pypolca v0.3.1 run proposed **127 substitutions and no indels**; pre-polish estimated QV was 46.23. After review, **126 changes were retained** (**82 A>G and 44 T>C**), giving a 5,328,449-bp, single-contig sequence with no Ns. Retention reflects a reasoned polishing decision; these 126 are not all individually independently validated.

3. **One polishing change was rejected.** At re-rotated position **2,734,038**, inside a near-identical 13.7-kb inverted-repeat arm, Pypolca changed **G>C**. The alternative-supporting Illumina reads had mean MAPQ approximately **0.67**. Among **39** long ONT molecules aligned beyond at least one repeat boundary, **34 high-base-quality calls supported G, none C** (four additional low-quality G, one deletion). The reviewed consensus restores **G**. Illumina *base accuracy* is not the same as correct *repeat-copy placement*.

4. **Three more motif differences remained unresolved.** Six Illumina zero-depth reference bases were confined to the same inverted repeat, with **70–78x ONT depth**. At three recurring `TTGA` contexts, the ONT alignments were mixed (`TG` reference pair versus `CG` and `CA`), even among flank-anchored reads. Exact raw Illumina k-mers spanning the motif at **k=31, 71 and 121** showed **zero reference `TG` matches** and hundreds of alternative `CG` matches, but the `CG` k-mers occurred **2–4 times in the reference genome** and could not establish which repeat arm they came from. No speculative changes were made. The case illustrates **short-read identifiability limits despite mean ~284x mapped Illumina depth**.

5. **Quality metrics complemented—not replaced—read evidence.** On the reviewed assembly CheckM2 v1.1.0 estimated **100.0% completeness** and **0.03% contamination**; the prepolish same-coordinate mapping had mean **89.8x ONT** and **284.2x Illumina** depth, with 100% and 99.9999% reference-base coverage respectively. These statistics support overall assembly quality but do not establish base-level accuracy in repeats or circular topology.

6. **A workflow caveat:** Pypolca's `--no_polish` mode was found to bypass consensus editing; its apparent **0 corrections/QV100** in the assessment-only run was not a genuine measured post-polish quality value. The actual careful polishing run gave 127 substitutions. Verify tool modes and source behaviour before interpreting QC summaries.

## Practical recommendations

- **Continue using short-read polishing** when accurate Illumina data are available, *after* long-read structural finishing.
- **Audit correction calls** with VCF, mapping qualities, allele balance, repeat annotation and independent ONT evidence; give special scrutiny to changes in multi-copy repeats or near joins.
- Prefer **copy-anchored long reads**, not merely global mapping depth, for distinguishing near-identical repeat copies.
- Treat exact k-mer counts as evidence about a *sequence somewhere in the genome* unless the k-mer is demonstrably copy-specific.
- **Keep the automated polished and manually reviewed FASTAs separately**, with scripts, checksums and precise edit provenance; avoid unsupported manual changes.
- Report residual repeat-base ambiguity transparently. More depth from the same short-read technology may not solve it; resolving an individual copy may require genuinely copy-discriminating sequence information.
- Do not claim that 126 retained changes are all proved correct, or that CheckM2's high completeness validates every repeat position.

## Current preferred sequence

`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta`

SHA256 of concatenated uppercase sequence (not FASTA file bytes):
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.

**Status:** Preferred, checksum-verified research candidate; final structural/release validation and NCBI accession handling remain outstanding.
