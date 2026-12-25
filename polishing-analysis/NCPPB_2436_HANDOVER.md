# NCPPB 2436 — assembly reconstruction handover (25 December 2026)

## Status

**Paused intentionally.** No NCBI submission or replacement of an existing assembly is authorized or performed. All corrected sequences are **experimental local references**, not final publication-ready assemblies.

**Leading reconstruction:** `NCPPB_2436_trial_gap10_rotated.fasta`, **5,328,449 bp**, generated from Medaka round-2 `contig_1` (5,344,261 bp). It retains original 1-based bases **15,823–5,344,261**, introduces **GTGGCGCATA** at the original-end-to-position-15,823 junction, and rotates the resulting circular-sequence *hypothesis* by 100,000 bp for alignment. Net reduction: **15,812 bp**.

Local project root: `~/PROJECTS/02_assembling-bacterial-genomes`.
Local output: `short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/`.
Original Medaka2 FASTA: `ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta`.

## Evidence collected

1. **Flye graph structure:** Original 5,344,263-bp Flye contig is non-circular (`circ=N`); graph path `-3,-2,1,2,3` traverses two terminal edges in opposite orientations (edge lengths approx. 13.7 and 21.9 kb). Evidence of assembly-graph repeat-resolution complexity, not a definitive biological topology.
2. **ONT split reads:** 18 independent ONT molecules connect original contig end (base 5,344,261) with original position 15,823; 17/18 unaligned gaps are precisely `GTGGCGCATA`; one 13-bp alternative.
3. **ONT mapping to experimental candidates:** Both direct and gap10 candidates show 66 primary MAPQ>=20 spanners over the internal junction. At sequence level, the direct candidate requires `GTGGCGCATA` as a 10-bp CIGAR insertion in **59/60** anchored primary molecules; gap10 has exact matches in **60/61** anchored primary molecules.
4. **Illumina global mapping:** Both candidates have **10,910,941** primary mapped Illumina reads (99.77%). Properly paired: direct 10,858,682, gap10 10,858,684 (99.29% both). Whole-genome mapping rates do *not* distinguish alternatives.
5. **Illumina local evidence:** Direct candidate's quality-filtered `samtools mpileup` at 5,228,439 finds **42 observations of an exact `GTGGCGCATA` insertion**. Against gap10, all 10 sequence positions (5,228,440–5,228,449) have **151–157 high-quality reference-matching bases**, no mismatches in the filtered pileup. Illumina depth across a 131-bp junction window: direct 194.1x mean, min 122x; gap10 216.6x mean, min 159x; 0 uncovered bases in both. Thus local junction sequence has strong ONT and Illumina corroboration.
6. **Discarded original prefix alignment:** `omitted_prefix_15822.fasta` aligns in reverse orientation to three intervals of the retained gap10 reference. Original omitted query 0-based intervals 56–4522 (98.44% identity), 4567–5929 (99.41%), 6016–15822 (98.89%); union **15,634/15,822 = 98.8% of query covered**, but **not exact duplication**. Unaligned query portions total 188 bp.
7. **Final read-depth control (most recent, 25 Dec 2026):** Primary-only `samtools depth -aa -G 0x900` on **original Medaka2 BAMs**; quality filtering `-q 20` minimum *base* quality and `-Q 20` (Illumina) or `-Q 10` (ONT) minimum *mapping* quality.

| Interval in original Medaka2, 1-based inclusive | Length | Illumina depth | Illumina zero | ONT depth | ONT zero |
|---|---:|---:|---:|---:|---:|
| Discarded prefix 1–15,822 | 15,822 | **0.63x** | **68.9%** | **1.58x** | **10.8%** |
| Retained inverted homolog 5,322,381–5,338,168 | 15,788 | **126.00x** | **6.9%** | **67.76x** | **0.0%** |
| Core control 1,000,000–1,015,786 | 15,787 | **282.22x** | **0.0%** | **71.25x** | **0.0%** |

The contrast between **0.63x versus 126x Illumina** and **1.58x versus 67.76x ONT** (discarded region vs retained homolog) strengthens the hypothesis of an erroneously extended / misresolved graph repeat. The homolog Illumina depth (~126x) is lower than control (~282x), and 6.9% zero positions remain, so **do not assert a fully validated copy number or global topology**. The low prefix depth could partly reflect alignment ambiguity and stringent MAPQ filters. A further nuance: the 0–15,822 and homolog sequences share only 98.4–99.4% identity; examine unique variants or k-mers before discarding alternate biological interpretations.

## Immediate next actions on resumption (in order)

1. **Document/check retained homolog depth distribution in fine bins** and local zero-depth intervals, including candidate gap10 reference BAM coverage and chromosome-wide depth. The 126x vs 282x Illumina difference deserves investigation before claiming a complete correction.
2. **Assess copy-specific sequence evidence:** identify sites where omitted prefix differs from the inverted retained homolog (including three unaligned intervals, 188 bp total), then evaluate high-quality ONT and Illumina observations for omitted-prefix-specific alleles/k-mers, including secondary/supplementary and low-MAPQ reads with appropriate safeguards. Do not equate lack of primary MAPQ-filtered depth with proven absence.
3. **Validate the gap10 candidate chromosome comprehensively**: ONT alignment structure across its entire length, Illumina breadth and uniformity, expected assembly length/annotation, structural repeats, and circularization interpretation. Compare Flye graph and original Medaka/Pypolca assembly versions.
4. **Only if justified**, perform final Illumina-aware polishing on a copy of the candidate with circular-boundary-aware mapping, revalidate the proposed junction, and collect QC metrics suitable for an updated NCBI assembly. Check accession/submission status and metadata *before* deciding about any deposition; do not replace any submitted genome automatically.
5. Consolidate methodology, commands, output summary and conclusion into the repo and update this handover/roadmap.

## Reproducible scripts and local files

Repository scripts created during the investigation:
- `scripts/count_ont_junction_spanners.py`
- `scripts/audit_ont_split_junction.py`
- `scripts/extract_ont_split_gap_sequences.py`
- `scripts/build_ncppb2436_junction_candidates.py`
- `scripts/audit_trial_junction_ont.py`
- `scripts/summarize_ncppb2436_illumina_junction.py`

Original alignments:
- `short-read-first/local-reports/NCPPB_2436/ont_vs_medaka2.bam`
- `short-read-first/local-reports/NCPPB_2436/illumina_vs_medaka2.bam`

Trial directory includes:
- `NCPPB_2436_trial_direct_rotated.fasta`
- `NCPPB_2436_trial_gap10_rotated.fasta`
- `candidate_manifest.tsv`
- `ont_trial_direct.bam`, `ont_trial_gap10.bam`
- `illumina_trial_direct.bam`, `illumina_trial_gap10.bam`
- `illumina_trial_direct.junction_base_audit.txt`, `illumina_trial_gap10.junction_base_audit.txt`
- `omitted_prefix_15822.fasta`, `omitted_prefix_vs_gap10.paf`

Primary historical methods and additional discussion: [polishing-analysis/README.md](../polishing-analysis/README.md).

## Restart

At next session: `cd ~/PROJECTS/02_assembling-bacterial-genomes && git pull --ff-only && conda activate genome-alignment`. **Do not rerun any of the prior completed alignments** unless an input has changed. First priority is assessing **omitted-prefix-specific variants and retained-homolog depth**. The user's final message on 25 Dec reported successful depth comparisons and requested a break. No server-side jobs are running as a result of this handover.
