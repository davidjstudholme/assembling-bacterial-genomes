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

## Update: retained inverted homolog in trial gap10 has uniform high-quality depth (25 December 2026)

The user ran the first planned resumption experiment. Using `samtools depth -aa -G 0x900 -q 20 -Q 20` for Illumina and `-Q 10` for ONT, they examined the **rotated gap10 candidate** interval **5,206,559–5,222,345** in 1-kb bins (final bin 787 bp). This is different from the earlier depth analysis against the original error-prone Medaka2 assembly.

- **Illumina:** all 16 bins **0.0% uncovered**, mean depths per bin **238.86–276.63x**, generally ~250x, and close to the original core comparison of 282.22x.
- **ONT:** all 16 bins **0.0% uncovered**, bin means **70.16–77.26x**, close to core comparison of 71.25x.
- Thus the earlier apparent drop in mapped depth over the retained homolog using the **original** reference (Illumina 126.00x and ONT 67.76x with 6.9% Illumina uncovered) is largely resolved by aligning to the experimental gap10 reference. This is consistent with reference-dependent placement of reads among competing highly similar inverted regions.

Full bin table supplied by the user:

| Rotated gap10 1-based bin | Illumina mean depth | ONT mean depth | Zero coverage, both |
|---|---:|---:|---:|
| 5206559–5207558 | 252.57 | 70.25 | 0% |
| 5207559–5208558 | 254.71 | 71.36 | 0% |
| 5208559–5209558 | 272.04 | 74.26 | 0% |
| 5209559–5210558 | 250.61 | 71.62 | 0% |
| 5210559–5211558 | 276.63 | 73.43 | 0% |
| 5211559–5212558 | 256.40 | 71.46 | 0% |
| 5212559–5213558 | 250.14 | 76.19 | 0% |
| 5213559–5214558 | 244.43 | 76.09 | 0% |
| 5214559–5215558 | 238.95 | 71.14 | 0% |
| 5215559–5216558 | 238.86 | 70.16 | 0% |
| 5216559–5217558 | 257.51 | 73.06 | 0% |
| 5217559–5218558 | 258.15 | 72.36 | 0% |
| 5218559–5219558 | 256.54 | 72.33 | 0% |
| 5219559–5220558 | 256.56 | 70.39 | 0% |
| 5220559–5221558 | 246.76 | 70.29 | 0% |
| 5221559–5222345 | 243.70 | 77.26 | 0% |

**Interpretation:** The reconstruction preserves a well-supported retained inverted homolog. However this is not proof that all divergent bases within the omitted 15,822-bp prefix are unsupported; 98.4–99.4% identity between aligned segments requires testing copy-specific variants and the 188 bp outside homologous alignments. It is also not yet proof of circular topology or full structural correctness.

**Next targeted analysis:** identify distinguishing positions between the omitted-prefix alignments and retained gap10 reference by parsing the existing `omitted_prefix_vs_gap10.paf` CIGAR (`cg:Z:`) plus query/target FASTAs, or use a small reproducible alignment utility. Compare candidate-specific allele observations from independent Illumina and ONT mappings; explicitly account for low-MAPQ/ambiguous mappings and both strands. Begin by quantifying structural representation and the number of distinguishing bases rather than immediately replacing an assembly. Keep all raw reads/BAMs/FASTA artifacts local and uncommitted.


## Resumption: minimap2 cs alignment ready; extraction script committed (25 December 2026)

The user initially ran commands on their Mac terminal instead of Linux `bio-xanthomonas`, causing missing-path/environment errors and corrupted multiline paste. They reconnected successfully and produced `short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/omitted_prefix_vs_gap10_cs.paf` on Linux. The PAF exists (~1.7 KB), and all **three reverse-strand alignments** contain minimap2 `cs:Z:` tags. No raw data or existing genome files were modified.

A single reusable script, [`scripts/summarize_minimap2_cs_paf.py`](../scripts/summarize_minimap2_cs_paf.py), now parses minimap2 cs tags, validates their syntax, and reports SNP, insertion and deletion base/event counts separately per alignment and overall. It explicitly distinguishes **query-specific** and **target-specific** inserted bases: in the PAF, the query is the omitted-prefix sequence, target is gap10. It **does not** count bases in unaligned query intervals.

Next user command:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 scripts/summarize_minimap2_cs_paf.py \
  short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/omitted_prefix_vs_gap10_cs.paf
```

Continue investigating distinguishing bases and alignment gaps with raw ONT and Illumina reads. All candidate assemblies remain experimental; no NCBI action.

## Update: 98 SNPs and 45 indel events distinguish omitted prefix from retained inverted homolog

The user ran `scripts/summarize_minimap2_cs_paf.py` on
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/omitted_prefix_vs_gap10_cs.paf`
and obtained:

| Omitted query interval [0-based) | SNPs | Query-specific inserted bp (events) | Target-specific inserted bp (events) |
|---|---:|---:|---:|
| 6,016–15,822 | 63 | 17 (12) | 29 (16) |
| 56–4,522 | 31 | 18 (6) | 21 (8) |
| 4,567–5,929 | 4 | 1 (1) | 3 (2) |
| **Total, three homologous blocks** | **98** | **36 (19)** | **53 (26)** |

These are alignment differences, not independently confirmed biological alleles. **188 query bases outside the three aligned query intervals** remain to be characterised. The 98 SNPs are the most useful first-pass targets for verifying whether the removed prefix contains unique, truly supported bases. In the minimap2 cs notation, `+` is query-specific sequence and `-` is target-specific sequence; here the query is the *discarded prefix*. The target is the retained inverted homolog in the trial gap10 assembly. All three alignments are reverse-strand.

**Recommended next action:** Generate and count exact canonical 31-mers that distinguish the omitted prefix from the gap10 chromosome using **raw Illumina FASTQs**, rather than relying exclusively on read mappings that may be ambiguous in a nearly identical inversion. Prioritise 31-mers centred on SNPs and exclude any that have further matches elsewhere in the candidate genome. Compare support for the homologous reference-specific k-mers; document sequencing error, coverage, low-complexity, and k-mer placement caveats. If no k-mer counter is installed, identify tool availability on the server before deciding how to implement this efficiently. Following this, inspect the 188 unaligned query bases with longer unique-flank evidence and assess structural ONT-read support. The experimental gap10 candidate is still **not approved for NCBI replacement**.

## Update: targeted Illumina k-mer comparison without additional software

The user's active `genome-alignment` environment on
`bio-xanthomonas` does not expose `jellyfish`, `kmc`,
`meryl` or `bbduk.sh`. To avoid tool installation, added
[`scripts/count_ncppb2436_diagnostic_kmers.py`](../scripts/count_ncppb2436_diagnostic_kmers.py).
It streams the same original fastp Illumina paired FASTQs,
counts canonical (strand-invariant) **31-mers** and writes
only a concise TSV summary. It uses:
- **omitted-prefix-only:** unique canonical k-mers in the
  original 15,822 bp that occur nowhere in the full
  5,328,449-bp gap10 candidate;
- **retained-homolog-only:** unique canonical k-mers of the
  candidate occurring in the three PAF-aligned target
  intervals but nowhere in the omitted prefix.

These marker classes are *not* strictly paired
homologous alleles. Neighbouring k-mers from a variant
are correlated, so no significance tests or copy-number
inference should count them as independent observations.
K-mer counts are also influenced by sequencing errors
and low-complexity sequence; zero/low prefix-specific
support across many locations would reinforce the
assembly-artifact hypothesis but not prove it alone.

Run on `bio-xanthomonas`, with previously generated
FASTA/PAF files:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/count_ncppb2436_diagnostic_kmers.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
QC=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
python3 scripts/count_ncppb2436_diagnostic_kmers.py \
  --prefix "$OUT/omitted_prefix_15822.fasta" \
  --candidate "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
  --paf "$OUT/omitted_prefix_vs_gap10_cs.paf" \
  --r1 "$QC/NCPPB_2436_1.fastq.gz" \
  --r2 "$QC/NCPPB_2436_2.fastq.gz" \
  --out "$OUT/diagnostic_31mers_illumina_summary.tsv"
cat "$OUT/diagnostic_31mers_illumina_summary.tsv"
```

No published assemblies or genome FASTAs are changed.
This diagnostic may use appreciable CPU/RAM because it
enumerates canonical 31-mers in the 5.3-Mb candidate
and streams all Illumina reads. After its summary is
available, prioritise any prefix-only k-mers supported
at multiple counts and inspect their sequence positions,
quality and ONT corroboration.

## Update: decisive Illumina diagnostic 31-mer support for retained homolog (25 December 2026)

User ran `scripts/count_ncppb2436_diagnostic_kmers.py` successfully with
the original `fastp` paired FASTQs and the previously generated omitted
prefix FASTA, trial gap10 FASTA and three-block alignment PAF.
**5,467,969 R1 and 5,467,969 R2 reads (10,935,938 total)** were scanned.
Local output:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/diagnostic_31mers_illumina_summary.tsv`.

| Metric | 31-mers unique to discarded prefix | 31-mers unique to retained homolog |
|---|---:|---:|
| Distinct diagnostic canonical 31-mers | **2,369** | **2,138** |
| Markers with zero exact observations | **2,308** (97.4%) | **0** |
| Markers with 1–2 observations | **61** | **0** |
| Markers with 3–9 observations | **0** | **0** |
| Markers with >=10 observations | **0** | **2,138** (100%) |
| Median exact observations | **0** | **190** |
| Mean exact observations | **0.03** | **193.25** |
| Sum of exact observations (over markers) | **61** | **413,164** |

This is especially powerful because counting canonical exact k-mers in
FASTQs bypasses the mapping ambiguity caused by highly similar inverted
regions. **No prefix-specific marker is observed more than once**
(the 61 observed markers each have one observation, given totals).
The retained-specific markers all have strong support and a median
of 190. The 61 singleton prefix-specific hits are consistent with
sequencing errors/background but are not independently assigned causes.

**Interpretation:** These data strongly support the hypothesis that
the removed 15,822-bp Medaka2 prefix is an **incorrectly represented
assembly-graph extension**, not a separately supported biological
copy. Together with the 10-bp end-to-position-15,823 junction supported
by ONT and Illumina, they make the **5,328,449-bp gap10 candidate**
the leading putative correction. Importantly: overlapping k-mers are
correlated; this is a marker-class comparison, not paired allele
counts or a formal copy-number test. The 188 omitted-query bases
outside the three PAF blocks have NOT been separately characterised.
Evidence from the ONT reads and whole-genome structural assessment
is still required before declaring complete circular assembly.

**Next steps** (do not change NCBI yet):
1. Check exact omitted-prefix-specific 31-mer support independently in
   original filtered/trimmed ONT reads, preferably with the same
   canonical marker definitions and sufficiently tolerant interpretation
   of ONT basecalling error. Zero exact ONT 31-mers is *not* proof
   of absence because the long-read error rate destroys many exact
   k-mers. The existing Illumina result is much stronger.
2. Explicitly inspect the 188 unaligned query bases (0-based 0–55,
   4,522–4,566 and 5,929–6,015), examine Illumina support for
   boundary-spanning and region-specific sequences, and
   map the regions to Flye repeat edges.
3. Quantify whole-genome coverage and structural read mapping against
   gap10, including the artificial FASTA boundary (rotate again or
   use circular-aware methods), compare original graph, and validate
   consensus differences against both ONT and Illumina.
4. If justified by completed QC, create a separate polished final
   candidate and review NCBI accession/deposition status before
   any replacement.

All trial references and raw evidence remain local, not committed.

## Update: candidate-wide Illumina coverage is not complete; ONT coverage is complete

User ran genome-wide `samtools depth -aa -G 0x900 -q 20`
on the **5,328,449-bp gap10 experimental candidate** with
mapping-quality threshold `-Q 20` for Illumina and
`-Q 10` for ONT:

| Metric | Illumina | ONT |
|---|---:|---:|
| Mean depth | **270.72x** | **85.24x** |
| Zero-depth proportion | **0.9526%** (approx. 50.8 kb) | **0.0000%** |
| Under-10x proportion | **2.3703%** (approx. 126.3 kb) | **0.0000%** |

These results show excellent ONT breadth; however,
about 0.95% of the genome has **no high-quality Illumina
coverage under the specified filters**, and ~2.37%
has fewer than 10 filtered Illumina bases. Without
localisation it is premature to conclude these bases are
sequencing gaps or erroneous sequence; repetitive regions,
read placement and mapping/base-quality filters matter.
Importantly, the candidate's artificial linear FASTA
boundary needs separate circular-aware consideration.

Added
[`scripts/report_coverage_hotspots.py`](../scripts/report_coverage_hotspots.py)
to stream `samtools depth`, identify contiguous zero-depth
and below-10x runs, and write per-1kb bin coverage
statistics. **Next step**: localise the Illumina hotspots,
then compare ONT support and inspect raw/low-MAPQ
Illumina reads in the longest intervals. Rerunning
minimap2 is not necessary.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/report_coverage_hotspots.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/report_coverage_hotspots.py \
  --bam "$OUT/illumina_trial_gap10.bam" \
  --out-prefix "$OUT/illumina_gap10_hotspots" \
  --baseq 20 --mapq 20 --top 15
```

No changes to the deposited or original assembly are
authorized. The trial gap10 remains the leading
reconstruction, supported by the detailed junction
and diagnostic 31-mer analyses documented above.

## Update: Illumina coverage gaps are clustered, including near junction (25 Dec 2026)

User ran `scripts/report_coverage_hotspots.py` on
`illumina_trial_gap10.bam` (5,328,449 bp), `samtools depth`
primary alignments, minimum baseQ 20, MAPQ 20.
Confirmed totals: **50,760 zero-depth bases (0.9526%)**,
**126,301 bases below 10x (2.3703%)**; global mean
**270.72x**. The diagnostic generated two local files
`illumina_gap10_hotspots_bins.tsv` and
`illumina_gap10_hotspots_runs.tsv` under
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/`.

Longest contiguous zero-depth intervals (1-based inclusive):
- 5,228,922–5,233,415 (**4,494 bp**), beginning 483 bp after the
  proposed junction (after 5,228,439).
- 5,202,219–5,206,002 (**3,784 bp**), directly before the
  previously tested retained inverted homolog starting at 5,206,559.
- 2,783,786–2,786,607 (**2,822 bp**).
- 1,728,983–1,731,721 (**2,739 bp**).
- 4,032,813–4,034,514 (**1,702 bp**).
- 1,212,888–1,214,338 (**1,451 bp**).
- 1,211,338–1,212,565 (**1,228 bp**).
- 4,036,748–4,037,775 (**1,028 bp**).

Longest below-10x runs:
1,206,568–1,214,469 (**7,902 bp**);
4,030,271–4,038,010 (**7,740 bp**);
5,228,749–5,235,963 (**7,215 bp**);
5,193,125–5,200,265 (**7,141 bp**);
5,236,104–5,241,748 (**5,645 bp**);
5,200,802–5,206,182 (**5,381 bp**);
1,669,381–1,674,373 (**4,993 bp**);
2,317,600–2,322,539 (**4,940 bp**).

**Important scientific qualification:** The **junction sequence itself**
has strong ONT and Illumina nucleotide-level support.
That does NOT establish the correct topology of the nearby
highly repetitive terminal sequence. Two long low-depth
intervals flank the retained inverted region, and several
independent internal low-depth clusters exist. These could
represent repetitive elements with ambiguous alignment,
quality-filter artifacts, or genuine unresolved assembly
issues; avoid calling them sequencing gaps based only on
MAPQ-filtered depth. ONT had 100% of the candidate above
10x under a separate quality-filtered depth screen.

**Next, priority diagnostic:** compare short-read depth in
a few representative hotspot and control regions under
MAPQ thresholds 0 and 20, retaining minimum base quality
20 and primary alignments only. This separates
reads omitted for ambiguous MAPQ from genuinely absent
short-read alignments. For example:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
BAM="$OUT/illumina_trial_gap10.bam"
CHR=NCPPB_2436_trial_gap10_rotated
for REGION in \
  junction_flank:5228922-5233415 \
  other_terminal_flank:5202219-5206002 \
  hotspot_1213k:1212888-1214338 \
  hotspot_1730k:1728983-1731721 \
  hotspot_2785k:2783786-2786607 \
  hotspot_4033k:4032813-4034514 \
  core_control:1000000-1004999; do
  LABEL=${REGION%%:*}
  SPAN=${REGION#*:}
  for MQ in 0 20; do
    samtools depth -aa -G 0x900 -q 20 -Q "$MQ" \
      -r "$CHR:$SPAN" "$BAM" |
      awk -v label="$LABEL" -v mq="$MQ" '
        {n++;sum+=$3;if($3==0)z++;if($3<10)lo++}
        END{printf "%s\tMAPQ>=%d\tmean=%.2fx\tzero=%.1f%%\tbelow10=%.1f%%\n",
                   label,mq,(n?sum/n:0),(n?100*z/n:0),(n?100*lo/n:0)}'
  done
done
```

If raw MAPQ>=0 depth is restored, examine MAPQ distributions,
secondary alignment patterns, and repetitiveness of the
candidate windows. If not restored, compare ONT depth
and read composition and investigate whether the
particular regions appear elsewhere in the chromosome.
Preserve experiment files and original submission;
no NCBI replacement at this stage.

## Update: MAPQ sensitivity resolves apparent Illumina coverage gaps (25 Dec 2026)

The user compared original paired Illumina alignments to the **5,328,449-bp
gap10 trial reference**, retaining baseQ>=20, primary alignments only,
at mapping-quality thresholds MAPQ>=0 and MAPQ>=20.

| Region (gap10 1-based interval) | MAPQ>=0 mean depth | MAPQ>=0 zero fraction | MAPQ>=20 mean depth | MAPQ>=20 zero fraction |
|---|---:|---:|---:|---:|
| Junction flank 5,228,922–5,233,415 | **248.20x** | 0.2% | **0.00x** | 100% |
| Other terminal flank 5,202,219–5,206,002 | **298.08x** | 0% | **0.00x** | 100% |
| Internal 1.21 Mb 1,212,888–1,214,338 | **274.75x** | 0% | **0.00x** | 100% |
| Internal 1.73 Mb 1,728,983–1,731,721 | **300.91x** | 0% | **0.00x** | 100% |
| Internal 2.78 Mb 2,783,786–2,786,607 | **292.40x** | 0% | **0.00x** | 100% |
| Internal 4.03 Mb 4,032,813–4,034,514 | **292.37x** | 0% | **0.00x** | 100% |
| Unique core control 1,000,000–1,004,999 | 293.29x | 0% | 292.20x | 0% |

All hotspots were fully below 10x at MAPQ>=20; at MAPQ>=0 all
but the first have 0% bases below 10x (first 1.0% below 10x).

**Interpretation:** apparent ~50.8-kb zero-MAPQ-filtered Illumina breadth
is overwhelmingly due to low-confidence mapping of short reads, not a
true absence of sequence data. High MAPQ mapping recovers over the
core control as expected. This pattern is consistent with highly
repeated sequence, although placement ambiguity is not proof of the
number of repeat copies or their genomic organization. The proposed
10-bp repair itself has strong high-MAPQ Illumina and ONT base support;
the low-MAPQ junction-flanking interval is distinct.

**Next priority**: characterize the underlying repeats and candidate
structural integrity. Begin by tallying MAPQ distributions of
primary alignments over the six hotspot intervals and the core, then
compare interval sequences to the full candidate reference for
high-identity duplicated copies and possible inverted orientations.
Map the same locations against the Flye graph when feasible;
also inspect ONT junction-spanning molecules and read coverage
across repeated edges (including the artificial FASTA linearization
boundary). Ensure raw read evidence supports correct adjacency and
copy number before considering a final circularized/polished genome.
Do not treat overall high MAPQ>=0 depth as proof of correct assembly.

**Minimal no-rerun test:**

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
CHR=NCPPB_2436_trial_gap10_rotated
BAM="$OUT/illumina_trial_gap10.bam"
for REGION in 5228922-5233415 5202219-5206002 1212888-1214338 \
              1728983-1731721 2783786-2786607 4032813-4034514 \
              1000000-1004999; do
  echo "=== $REGION ==="
  samtools view -F 0x900 "$BAM" "$CHR:$REGION" |
    awk '{m=$5;n++;if(m==0)zero++;else if(m<20)low++;else high++}
         END{printf "primary_alignments=%d MAPQ0=%d MAPQ1-19=%d MAPQ>=20=%d\n",
                    n,zero,low,high}'
done
```

Note `samtools view` region counting reports any alignment *overlapping*
an interval, including mates and reads anchored outside it; its
counts are not independent molecules or per-base depth. The
comparison provides a first view of MAPQ distribution only.

## Update: all six Illumina hotspots are overwhelmingly MAPQ 0 (25 Dec 2026)

The user queried primary alignments from the already generated
`illumina_trial_gap10.bam` with `samtools view -F 0x900`,
counting alignment records overlapping each interval, grouped
by their mapping qualities. Results:

| Rotated gap10 region, 1-based inclusive | Primary records overlapping | MAPQ 0 | MAPQ 1–19 | MAPQ >=20 |
|---|---:|---:|---:|---:|
| 5,228,922–5,233,415 (junction flank) | 8,452 | 8,435 | 17 | **0** |
| 5,202,219–5,206,002 (other terminal flank) | 8,484 | 8,426 | 58 | **0** |
| 1,212,888–1,214,338 | 3,119 | 3,076 | 43 | **0** |
| 1,728,983–1,731,721 | 6,299 | 6,297 | 2 | **0** |
| 2,783,786–2,786,607 | 6,352 | 6,349 | 3 | **0** |
| 4,032,813–4,034,514 | 3,875 | 3,796 | 79 | **0** |
| 1,000,000–1,004,999 core control | 10,912 | **12** | 85 | **10,815** |

In the six problematic regions about 98–100% of
primary alignment records overlapping the tested
intervals have MAPQ 0, in contrast to ~99.1%
of the core-control alignments with MAPQ >=20.
This **confirms ambiguous/minimap2-low-confidence placement as
the proximate cause of the previous filtered-depth
gaps**. The previous MAPQ>=0 depths of roughly
248–301x (mostly fully covered) were not
missing sequencing data. Low MAPQ is consistent
with repeats but **does not establish repeat
copy number, exact orientation or structural
correctness**. Read counts here are overlapping
alignment records, not counts of independent
DNA fragments nor per-base depth.

**Next:** determine whether hotspot sequences occur
at two or more positions in the 5,328,449-bp
gap10 candidate by extracting representative
3–4 kb intervals and aligning them against
the complete reference, reporting target position,
orientation, identity and aligned length. Compare
the two terminal-flank regions with internal
repeat families. Then inspect long-read bridges
over the repeat boundaries and the artificial
FASTA breakpoint. Continue using local trial data,
not the deposited assembly.

Suggested initial sequence-comparison command:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_trial_gap10_rotated.fasta"
CHR=NCPPB_2436_trial_gap10_rotated
samtools faidx "$REF"
for REGION in \
  5228922-5233415 5202219-5206002 \
  1212888-1214338 1728983-1731721 \
  2783786-2786607 4032813-4034514 \
  1000000-1004999; do
  echo "=== QUERY $REGION ==="
  samtools faidx "$REF" "$CHR:$REGION" |
    minimap2 -x asm5 -c --secondary=yes -N 20 "$REF" - 2>/dev/null |
    awk -F '\t' 'BEGIN{OFS="\t"} {printf "target:%d-%d\tstrand=%s\taligned_query=%d/%d\tidentity=%.4f\tMAPQ=%d\n", $8+1,$9,$5,$4-$3,$2,($11?$10/$11:0),$12}'
done
```

**Caution:** minimap2's short-query sensitivity for
sub-kb imperfect copies is imperfect, and `-N 20`
may truncate a highly repeated family's secondary
hits. Query-vs-target alignments describe sequence
homology, not proof of biological copy structure.

## Update: direct sequence alignments confirm a four-location inverted repeat family

User extracted selected hotspot intervals from the **5,328,449 bp gap10 trial chromosome** and mapped each back to the candidate using `minimap2 -x asm5 -c -N 20`. Representative alignments:

### Query: 5,228,922–5,233,415 (4,494 bp)
| Target (1-based inclusive) | Strand | Query aligned | Reported identity | MAPQ |
|---|---|---:|---:|---:|
| 5,228,922–5,233,415 | + | 4,494/4,494 | 1.0000 | 19 |
| 5,201,593–5,206,086 | - | 4,494/4,494 | 0.9993 | 0 |
| 2,783,547–2,788,040 | + | 4,494/4,494 | 0.9987 | 0 |
| 1,728,202–1,731,840 | - | 3,634/4,494 | 0.9981 | 0 |

### Query: 5,202,219–5,206,002 (3,784 bp)
| Target | Strand | Aligned | Reported identity | MAPQ |
|---|---|---:|---:|---:|
| 5,202,219–5,206,002 | + | 3,784/3,784 | 1.0000 | 12 |
| 2,783,631–2,787,414 | - | 3,784/3,784 | 0.9995 | 0 |
| 5,229,006–5,232,789 | - | 3,784/3,784 | 0.9992 | 0 |
| 1,728,202–1,731,756 | + | 3,550/3,784 | 0.9983 | 0 |

### Query: 1,728,983–1,731,721 (2,739 bp)
Three distinct full-length **100%-identity** hits at
1,728,983–1,731,721 (+), 2,783,666–2,786,404 (-),
and 5,203,229–5,205,967 (+); fourth 99.96%-identity
full-length hit at 5,229,041–5,231,779 (-). All MAPQ 0.

Unique core 1,000,000–1,004,999: only self match,
5,000/5,000 at 100% identity and MAPQ 60.

**Interpretation:** The data show a near-identical repeat family
represented at approximately **1.73 Mb, 2.78 Mb, 5.20 Mb and
5.23 Mb**, with alternating orientation relationships.
This offers a specific explanation for the low Illumina
MAPQ of multiple hotspots and suggests an inverted-repeat
structure relevant to the original Flye graph ambiguity.
These are sequence-alignment relationships in the
candidate, not independently established biological
copy counts, complete repeat boundaries, or finished
structural verification. Note that the user requested
a query vs candidate mapping, and some shorter
matches may be omitted by minimap2 settings.

**Next** (ONT structural evidence): committed
[`scripts/audit_ncppb2436_ont_repeat_spans.py`](../scripts/audit_ncppb2436_ont_repeat_spans.py).
For each hotspot and a core control, use the existing
`ont_trial_gap10.bam` to count individual primary
ONT alignments whose reference CIGAR interval covers
each repeat plus 2kb on both sides. Break spanning
counts out by MAPQ0, 1–9, 10–19 and >=20; identify
those without large deletions or reference skips.
This is a screening assay, **not proof of unique
structural support**: flanking sequences must themselves
be tested for uniqueness and alignments checked against
alternative structures. ONT read length determines
whether spans across ~4.5kb plus 4kb flanks are possible.

Run:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/audit_ncppb2436_ont_repeat_spans.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_ont_repeat_spans.py \
  --bam "$OUT/ont_trial_gap10.bam" --flank 2000 |
  tee "$OUT/ont_repeat_spans_flank2000.tsv"
```

Trial assembly remains **experimental**, no NCBI replacement.

## Update: high-MAPQ ONT read alignments span all six repeat-associated hotspots (25 Dec 2026)

The user ran `scripts/audit_ncppb2436_ont_repeat_spans.py --flank 2000`
against `ont_trial_gap10.bam`, whose reference is the
**5,328,449-bp trial gap10 rotated chromosome**. Each
"spanning" primary alignment has a CIGAR reference interval
extending over the specified hotspot **and 2,000 bp on
both sides**. Only primary, mapped alignments were counted.
Results:

| Locus | Primary alignments overlapping window | Spanning primary | Spanning MAPQ 0 | Spanning MAPQ >=20 | Spanning no large deletion / skip |
|---|---:|---:|---:|---:|---:|
| Terminal junction flank (5,228,922–5,233,415) | 143 | **20** | 0 | **20** | **16** |
| Other terminal flank (5,202,219–5,206,002) | 162 | **29** | 0 | **29** | **24** |
| Internal 1.21 Mb (1,212,888–1,214,338) | 127 | **49** | 0 | **49** | **44** |
| Internal 1.73 Mb (1,728,983–1,731,721) | 146 | **34** | 0 | **34** | **30** |
| Internal 2.78 Mb (2,783,786–2,786,607) | 169 | **55** | 0 | **55** | **46** |
| Internal 4.03 Mb (4,032,813–4,034,514) | 149 | **40** | **1** | **39** | **35** |
| Core control (1,000,000–1,004,999) | 185 | **36** | 0 | **36** | **34** |

Across the six hotspot intervals: **227 spanning primary
alignment records**, of which **226 MAPQ>=20** and
**195 have <=100 bp total CIGAR deletions and no N operations**.
These are counts *across separate intervals*, not verified
unique long-read molecules (a read may be counted more than
once if it spans two test intervals). The CIGAR filter rules
out gross deletions/skips but does not mean base-perfect
alignment.

**Interpretation:** Strong support for alignment continuity
through all tested repeat-associated segments, including
both near the corrected junction. The result is compatible
with a structurally coherent candidate, but it does not yet
establish physical copy number, unique flanking sequences,
or exclude competing arrangements. MAPQ is an aligner score,
not an independent structural test.

**Next diagnostic:** Rerun the same alignment audit at
**5 kb flanks**, saving the output separately, to see
whether the evidence extends farther into potentially
unique sequence. This is a more stringent screen requiring
~11–15 kb aligned reference intervals, so fewer spanning
reads are expected, given the filtered ONT N50 ~13 kb.
If any repeat has weak 5-kb spanning support, inspect
read-level split alignments and separately determine
the actual lengths of unique flanking sequence.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_ont_repeat_spans.py \
  --bam "$OUT/ont_trial_gap10.bam" --flank 5000 |
  tee "$OUT/ont_repeat_spans_flank5000.tsv"
```

**Important remaining work:** check unique flanks and
individual ONT read sequences bridging each repeat;
test alternative adjacency/copy arrangements using the
original Flye graph and long read placements; examine
the remaining 188 omitted-prefix bases; circular-aware
repolishing, comprehensive reference QC, and accession
review before any NCBI replacement.

## Update: ONT primary spans persist with 5-kb flanks (25 December 2026)

The user reran `scripts/audit_ncppb2436_ont_repeat_spans.py`
with `--flank 5000` against the existing gap10 ONT BAM.
Results (spanning counts involve **one primary alignment** per read
covering the full hotspot and >=5 kb on *both* sides):

| Locus | Overlapping primaries | 5-kb spanning primary | MAPQ>=20 spanning | Spanning without >100-bp deletion or skip | Earlier 2-kb spanning |
|---|---:|---:|---:|---:|---:|
| Terminal junction flank 5,228,922–5,233,415 | 197 | **9** | **9** | **6** | 20 |
| Other terminal flank 5,202,219–5,206,002 | 227 | **12** | **12** | **9** | 29 |
| Internal 1.21 Mb | 175 | **21** | **21** | **18** | 49 |
| Internal 1.73 Mb | 210 | **19** | **19** | **15** | 34 |
| Internal 2.78 Mb | 223 | **25** | **25** | **19** | 55 |
| Internal 4.03 Mb | 206 | **17** | **17** | **13** | 40 |
| Unique core control | 254 | **17** | **17** | **16** | 36 |

Across six hotspot intervals there are **103 spanning alignment
records, all MAPQ>=20**; the 5.23-Mb region requires coverage of
~14,494 bp, and the 5.20-Mb region of ~13,784 bp. Counts across
different windows are not necessarily distinct molecules. The
long-read evidence is compatible with local continuity over
all six repeat-associated regions even with much longer anchors,
but this is **not independent proof of copy number or exclusion
of alternate long-range genome structures**.

Output saved locally at
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/ont_repeat_spans_flank5000.tsv`.

**Revised priority:** Rather than increasing the required flanks
again, determine whether the sequences 5 kb outside each terminal
repeat are *unique* to their genomic locus. Extract ~1-kb
outer-flank anchors from the two terminal repeat intervals and
self-align against the whole candidate; evaluate whether unique
anchors lie within the observed primary ONT spans. Then audit
read IDs, clipping, secondary/supplementary alignment, and
possible competing split-read/alternative junction evidence;
cross-reference Flye repeat graph paths. Independently verify
the 188 omitted-query bases outside PAF blocks. These steps
precede circular-aware consensus polishing and any change
to deposited records.

Suggested reference self-alignment prep (non-destructive;
the first and last 1kb of the **5kb flanks** for each terminal
hotspot, 1-based inclusive):

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_trial_gap10_rotated.fasta"
CHR=NCPPB_2436_trial_gap10_rotated
for REGION in \
  left_523:5223922-5224921 \
  right_523:5237416-5238415 \
  left_520:5197219-5198218 \
  right_520:5210003-5211002; do
  LABEL=${REGION%%:*}
  SPAN=${REGION#*:}
  echo "=== $LABEL $SPAN ==="
  samtools faidx "$REF" "$CHR:$SPAN" |
    minimap2 -x asm5 -c -N 20 "$REF" - 2>/dev/null |
    awk -F '\t' '{printf "target=%d-%d strand=%s aligned=%d/%d identity=%.4f MAPQ=%d\n", $8+1,$9,$5,$4-$3,$2,($11?$10/$11:0),$12}'
done
```

**Note:** the selected anchors are the *outermost* 1-kb of
each 5-kb flank, not a guarantee that all 5 kb between
anchor and repeat are unique. For the 5.23-Mb right
anchor, the calculated position starts at 5,237,416
(5,233,415 + 4,001). Some flanks may have sequence
similarity too high for unique short-read mapping.
Do not interpret an absence of secondary minimap2
hits as proof of complete uniqueness without
considering alignment sensitivity.

## Update: outer 5kb anchor test shows extended inverted duplication (25 Dec 2026)

User extracted four **1kb outermost anchors from the prior 5kb flanks**
around the two terminal repeat-associated Illumina-MAPQ0 intervals,
and re-aligned each to the full **5,328,449 bp** rotated gap10
candidate with `minimap2 -x asm5 -c -N 20`.

| Anchor (1-based inclusive) | Alignment hits (1-based inclusive) | Identity | MAPQ |
|---|---|---:|---:|
| `left_523`: 5,223,922–5,224,921 | self, + | 100% | **60** |
| `right_523`: 5,237,416–5,238,415 | 5,196,594–5,197,593, **-**; self, + | **100% both** | **0 both** |
| `left_520`: 5,197,219–5,198,218 | self, +; 5,236,791–5,237,790, **-** | **100% both** | **0 both** |
| `right_520`: 5,210,003–5,211,002 | self, + | 100% | **60** |

**Interpretation:** The apparent *outer 5kb* anchors of the
terminal-repeat regions cannot all be considered unique.
Specifically, `right_523` and `left_520`
are reciprocal-ish subsequences of an **extended inverted
duplication**, mapping between the ~5.197 Mb and ~5.237 Mb
zones with 100% identity. The other two flank probes
(`left_523` and `right_520`) are uniquely placed
in the reported minimap2 self-alignments. This refines
but does not invalidate the previous 5kb-flank ONT
continuity result; **9 and 12 high-MAPQ spanning ONT
alignments do not establish two unique-flank anchors
at each terminal repeat**.

**Spatial ordering matters**: along increasing gap10 coordinates
we encounter 5.197 Mb duplicated anchor, 5.202 Mb hotspot,
5.210 Mb unique anchor, 5.224 Mb unique anchor,
5.229 Mb hotspot, 5.237 Mb duplicated anchor.
The terminal repeats could be parts of a larger
inverted structure, but do NOT assert the complete
structure or biological copy number without
sequencing evidence and graph analysis.

**Next test:** assess whether 1kb probes progressively
more distal from the *duplicated* inner-facing flanks
remain duplicated. Suggested quick `samtools faidx` +
`minimap2` mapping of `5,192,219–5,193,218`,
`5,187,219–5,188,218`,
`5,242,416–5,243,415`,
and `5,247,416–5,248,415`.
These flank probes are farther out in opposite directions
from the paired inverted matches.
Based on the results, distinguish sequence-uniqueness
of *actual ONT read flanking segments* from mere
high alignment MAPQ; extend to read-level alternative
paths using original Flye graph. Do not replace
deposited genome yet.

## Update: four distal terminal-region 1-kb probes map uniquely (25 December 2026)

The user extended the self-alignment search from previously
duplicated 1-kb anchors at ~5.197 Mb and ~5.237 Mb. All four
new 1-kb probes have a **single reported full-length
100%-identity self match with MAPQ 60**, using
`samtools faidx` piped to `minimap2 -x asm5 -c -N 20`:

| Distal probe, 1-based inclusive | Reported match | Alignment | MAPQ |
|---|---|---|---:|
| 5,192,219–5,193,218 | self only, + | 1,000/1,000 at 100% | 60 |
| 5,187,219–5,188,218 | self only, + | 1,000/1,000 at 100% | 60 |
| 5,242,416–5,243,415 | self only, + | 1,000/1,000 at 100% | 60 |
| 5,247,416–5,248,415 | self only, + | 1,000/1,000 at 100% | 60 |

Contrast previous anchor probes:
- 5,197,219–5,198,218 was an exact reverse-strand repeat
  of 5,236,791–5,237,790;
- 5,237,416–5,238,415 was an exact reverse-strand repeat
  of 5,196,594–5,197,593.

**Consequence:** The outward repeat-to-unique transitions
fall somewhere between the duplicated 5.197–5.198 Mb
anchor and unique 5.192–5.193 Mb probe on one side,
and between the duplicated 5.237–5.238 Mb anchor
and unique 5.242–5.243 Mb probe on the other.
These observations do not establish that the ~40-kb
separation is a single uninterrupted inverted repeat:
the repeats may be composite/patchy. A single
reported minimap2 match indicates apparent uniqueness
at the alignment sensitivity used, not formal proof
of uniqueness at all mismatch thresholds.

**Next priority:** map precise extent of outer inverted
repeat arm via a larger 10–15 kb self-alignment
along 5.19–5.21 Mb to identify longest inverted
alignment blocks and endpoints. Independently
investigate long ONT molecule evidence spanning each
repeat-to-unique boundary. For structural integrity,
inspect original Flye GFA/path and any alternate
read-supported repeat connections. Do not require
any read to span the entire ~40kb repeat-separated region
given ONT read N50 ~13kb.

Suggested preliminary detailed self-alignment:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_trial_gap10_rotated.fasta"
CHR=NCPPB_2436_trial_gap10_rotated
samtools faidx "$REF" "$CHR:5185000-5212000" > "$OUT/terminal_left_arm_27kb.fasta"
minimap2 -x asm5 -c -N 20 "$REF" "$OUT/terminal_left_arm_27kb.fasta" \
  > "$OUT/terminal_left_arm_vs_gap10.paf"
awk -F '\t' 'BEGIN{OFS="\t"} {print "query",$3,$4,
  "target",$8+1,$9,"strand",$5,
  "aligned_bp",$4-$3,"identity",($11?$10/$11:0),"mapq",$12}' \
  "$OUT/terminal_left_arm_vs_gap10.paf"
```

Interpret with caution: query 27kb can contain blocks
that map elsewhere including unique self hits; reporting
only whole-query alignment may obscure exact repeat
endpoints. If informative, create a reproducible
boundary mapping script and use it with ONT bridging reads.
No NCBI replacement pending complete structural QC.

## Update: broad 27-kb self-alignment only reports perfect self-match; revise method

User extracted gap10 candidate interval **5,185,000–5,212,000
(27,001 bp)**, mapped this query against the *full*
5,328,449-bp gap10 chromosome using
`minimap2 -x asm5 -c -N 20`, and received **only
one PAF alignment**:
`query 0–27001 -> target 5185000–5212000 (+),
27,001 bp, 100% identity, MAPQ 60`.

**Crucial qualification:** This is not evidence *against*
the already-confirmed exact 1-kb inverted duplicated
anchors at ~5.197/5.237 Mb. When a long composite
query includes unique and repeat sections, its perfect
full-length self-match can suppress shorter alternate
chains. A single minimap2 self-hit does not establish
global uniqueness across every subinterval.

**Revised repeat-boundary test:** isolate the right-hand
region as the *only reference*, thus removing the
self-match competitor. Align the 27-kb left-hand query
to the right-arm reference; inspect the target
coordinates, orientation, percent matched and
all secondary/shorter matches. This is an assembly
self-comparison, not independent read confirmation.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_trial_gap10_rotated.fasta"
CHR=NCPPB_2436_trial_gap10_rotated
samtools faidx "$REF" "$CHR:5220000-5250000" \
  > "$OUT/terminal_right_arm_30kb.fasta"
minimap2 -x asm5 -c --secondary=yes -N 50 \
  "$OUT/terminal_right_arm_30kb.fasta" \
  "$OUT/terminal_left_arm_27kb.fasta" \
  > "$OUT/terminal_left_vs_right_arm.paf"
awk -F '\t' '{
  printf "Query(left,0based)=%d-%d Target(right,0based)=%d-%d Strand=%s Aligned=%d Identity=%.4f MAPQ=%d\n",
  $3,$4,$8,$9,$5,$4-$3,($11?$10/$11:0),$12
}' "$OUT/terminal_left_vs_right_arm.paf"
```

**Coordinate interpretation:** the PAF target coordinates
are **relative to** the extracted right-arm sequence
starting at candidate position **5,220,000 (1-based)**;
to convert a PAF 0-based target start `tstart` to
gap10 chromosome 1-based, add **5,220,000**. The
inclusive chromosome end equals **5,219,999 + tend**.
The PAF query coordinates are 0-based relative
to left-arm position 5,185,000. A reverse-strand
alignment is expected between parts of the arms,
but may be limited to scattered blocks.

Still outstanding: ONT read evidence across repeat
boundaries, alternative graph paths, and unaligned
188-bp omitted-prefix fragments; no deposit replacement.

## Update: direct left-vs-right alignment resolves ~13.7 kb inverted repeat

The user aligned extracted `terminal_left_arm_27kb.fasta` (gap10
candidate 1-based 5,185,000–5,212,000) against
`terminal_right_arm_30kb.fasta` (gap10 candidate
5,220,000–5,250,000), using
`minimap2 -x asm5 -c --secondary=yes -N 50`.
The **single reported reverse-strand alignment**:

```
Query=7822-21559 Target=8450-22188 Strand=- Aligned=13737 Identity=0.9996 MAPQ=60
```

The PAF query and target coordinates are 0-based half-open
relative to their respective extracted sequences. On the
5,328,449-bp candidate chromosome (1-based inclusive):
- **Left arm:** 5,192,822–5,206,558
  (13,737 query bp)
- **Right arm:** 5,228,450–5,242,187
  (13,738 target bp)
- **Relative orientation:** inverted (`-`).
- **Approximate alignment identity:** 99.96%, as calculated
  from matching bases / alignment block length in PAF.
- The 1-bp reference span difference is compatible with a
  small indel but CIGAR is needed to locate and interpret it.
  MAPQ 60 is *relative to the isolated right-arm reference*,
  not proof of sequence uniqueness in the full chromosome.

The inverted left-arm endpoint 5,206,558 immediately precedes
the retained homolog interval beginning 5,206,559 in prior
analysis. The inverted right-arm beginning at 5,228,450
lies immediately after the **10-bp inserted junction sequence**
at 5,228,440–5,228,449. These are intriguing exact
adjacencies. Avoid asserting a resolved Flye graph or
biological structural mechanism solely from this self-comparison.

**Priority next:** independent ONT structural evidence
at all **four** inverted-arm boundaries, 5,192,821/822,
5,206,558/559, 5,228,449/450, 5,242,187/188.
For each boundary, count primary ONT alignments covering
at least **1–2 kb of reference on each side**, group by
MAPQ, assess large deletions and clipping; critically,
determine whether the flanks anchor in distinct sequences
rather than repeated copies. For the two interior-facing
boundaries, investigate conflicting alternative split-read
adjacencies in the original ONT reads and Flye graph.
Retain the 188 omitted-prefix unaligned bases on roadmap.
Next candidate should be circular-aware polished only
after structural and graph checks; do not replace NCBI yet.

### Four-boundary ONT spanning audit script

Added [`scripts/audit_ncppb2436_repeat_boundaries.py`](../scripts/audit_ncppb2436_repeat_boundaries.py)
to count existing primary ONT alignment spans around
**the four inverted arm boundaries**, rather than
spans of arbitrarily chosen Illumina low-MAPQ hotspots.
Coordinates are 1-based left base of junction:
5,192,821; 5,206,558; 5,228,449; 5,242,187.
The script tests 2,000 bp of reference on each side
by default and reports MAPQ categories and CIGAR
deletion/skip screening.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/audit_ncppb2436_repeat_boundaries.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_repeat_boundaries.py \
  --bam "$OUT/ont_trial_gap10.bam" --flank 2000 |
  tee "$OUT/ont_inverted_arm_boundaries_flank2000.tsv"
```

**Important limitations:** Counting primary alignment
spans cannot establish which flanking sequences are
unique or exclude split/misaligned alternative
arrangements. Subsequent interpretation must inspect
the 10-bp junction evidence and compare alternative
ONT read alignments / Flye GFA. Local output TSV
is intentionally not included in the repository.

## Update: high-MAPQ ONT spans across all four inverted-repeat arm boundaries (25 Dec 2026)

The user ran `scripts/audit_ncppb2436_repeat_boundaries.py --flank 2000`
on the existing `ont_trial_gap10.bam` with the 5,328,449-bp
trial gap10 rotated reference. Each spanning primary ONT alignment
covers >=2,000 reference bases on both sides of its named
boundary. Results:

| Boundary | Left base of transition, 1-based | Overlapping primary | Spanning primary | Spanning MAPQ >=20 | Spanning with no >100-bp total deletions or reference skips |
|---|---:|---:|---:|---:|---:|
| left_outer | 5,192,821 | 118 | **50** | **50** | **46** |
| left_inner | 5,206,558 | 130 | **46** | **46** | **41** |
| right_inner_after_gap10 | 5,228,449 | 112 | **34** | **34** | **30** |
| right_outer | 5,242,187 | 105 | **39** | **39** | **33** |
| **Totals across four windows** | | | **169** | **169** | **150** |

All spanning records have MAPQ>=20; none of the spanning
records have MAPQ<20. These are counts across distinct
windows, **not guaranteed 169 unique DNA molecules**.
Spanning criteria are reference CIGAR coordinates,
not base-perfect sequence validation; the original
read-level 10bp insertion and independently supported
junction pileup remain the stronger junction sequence
evidence. No long read is required to bridge all
~49kb covered by the entire region.

Together with the 13,737-bp left-to-right reverse-strand
alignment (99.96% identity), this is compelling
evidence of local ONT alignment continuity at
both ends of both inverted arms. It does **not** alone
prove repeat copy number or disallow alternative
graph-supported genome structures.

Local output:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/ont_inverted_arm_boundaries_flank2000.tsv`.

**Priority shift:** Additional arbitrary flanking-span
screens are now lower priority. Return to the original
Flye assembly GFA/path and inspect repeat edges
2 (~13,723 bp) and 3 (~21,888 bp), previously
traversed as `-3,-2,1,2,3`; correlate the
~13.7kb inverted arm structure with those edges,
and assess plausible alternative traversals.
This is especially important because Flye marked
original chromosome `circ=N`. Original GFA
is on the Linux server under
`ncppb-dec-26/hybracter-hybrid/processing/`,
but exact local path should be located via a
`find` command; do not assume a filename.
Follow with ONT read-level alternative-path
evidence, the remaining 188 omitted-prefix
unaligned bases, circular-aware polishing
and full QC; no NCBI replacement yet.

## Update: original Flye graph files located on server

The user ran a `find` under `ncppb-dec-26/hybracter-hybrid/processing` and located the **original Hybracter Flye chromosome assembly files** at:

```
ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/assembly.fasta
ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/assembly_graph.gv
ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/assembly_info.txt
ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/assembly_graph.gfa
```

A **separate** `plassembler/NCPPB_2436/flye_output/` directory
also contains `assembly.fasta` and `assembly_info.txt`, but
do not conflate those with the main chromosome graph.

**Next action**: read original graph's `assembly_info.txt`,
GFA segment lengths/tags, oriented `L` links and any `P`
paths, and `assembly_graph.gv` to investigate whether
Flye's ~13,723-bp `edge_2` corresponds to the
13,737-bp near-identical inverted chromosome arms
at 5,192,822–5,206,558 and 5,228,450–5,242,187
in the rotated gap10 candidate. Previous original
Flye traversal: `-3,-2,1,2,3` and reported
`circ=N`. These interpretations are pending
direct inspection of graph output.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
GRAPH=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436
echo "=== Flye assembly information ==="
cat "$GRAPH/assembly_info.txt"
echo "=== GFA segments ==="
awk -F '\t' '$1=="S" {print $2, "sequence_length=" length($3), "tags=" $4, $5, $6}' "$GRAPH/assembly_graph.gfa"
echo "=== GFA links ==="
awk -F '\t' '$1=="L" {print}' "$GRAPH/assembly_graph.gfa"
echo "=== GFA paths, if present ==="
awk -F '\t' '$1=="P" {print}' "$GRAPH/assembly_graph.gfa"
echo "=== Graphviz structure ==="
head -60 "$GRAPH/assembly_graph.gv"
```

Careful: if the GFA contains `S` records with `*`
instead of sequence, `length($3)` is uninformative
and `LN:i:` metadata is the length source.
Do not update genome deposition until repeat graph
and read-level alternatives are assessed.

## Update: original Flye graph inspected directly (25 Dec 2026)

The user inspected the **main** Flye chromosome graph under
`ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/`
(`assembly_info.txt`, `assembly_graph.gfa`, `assembly_graph.gv`).

`assembly_info.txt`:
```
#seq_name length cov. circ. repeat mult. alt_group graph_path
contig_1 5344263 90 N N 1 * -3,-2,1,2,3
```

GFA segments (sequence lengths and GFA depth tags):
- `edge_1`: 5,279,094 bp, `dp:i:90`;
- `edge_2`: **13,723 bp**, `dp:i:142`;
- `edge_3`: 21,888 bp, `dp:i:71`.

Oriented GFA links:
```
L edge_1 + edge_2 + 0M RC:i:61
L edge_1 - edge_2 + 0M RC:i:51
L edge_2 + edge_3 + 0M RC:i:66
L edge_2 + edge_3 - 0M RC:i:60
```

GFA assembly path:
```
P contig_1 edge_3-,edge_2-,edge_1+,edge_2+,edge_3+ *
```

Graphviz also shows `edge_1` both orientations,
`edge_2` and `-edge_2`, and `edge_3` and
`-edge_3` around a small number of vertices.

**Interpretation:** Flye's `circ=N`, twice-traversed
short edges with opposite orientations, and ambiguous
links are entirely consistent with the terminal
repeat-resolution issue seen from ONT and Illumina.
`edge_2` at 13,723 bp is **just 14 bp shorter**
than the independently identified 13,737-bp inverted
alignment between the two arms of the gap10 reference,
but *similar lengths do not prove sequence identity*.
`edge_2` depth 142x versus large edge 90x
is repeat-compatible; avoid exact copy-number
conclusions from graph-depth ratios. The 21,888-bp
`edge_3` requires direct sequence placement too.
GFA links alone do not confirm a particular circular
traversal; prior 10bp junction support and exact
reconstructed structure are separate tests.

**Next direct, non-destructive test**: extract GFA
segment sequences into a local `Flye` FASTA;
map graph edges `edge_2` and `edge_3` to
the **gap10 rotated reference** with minimap2;
report genomic coordinates, identities and
orientation, paying attention to repeats and
multiple hits. No NCBI update.
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
GRAPH=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
awk -F '\t' '$1=="S" && ($2=="edge_2" || $2=="edge_3") {
  print ">" $2 "\n" $3
}' "$GRAPH/assembly_graph.gfa" > "$OUT/flye_repeat_edges_2_3.fasta"
minimap2 -x asm5 -c -N 20 --secondary=yes \
  "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
  "$OUT/flye_repeat_edges_2_3.fasta" \
  > "$OUT/flye_edges_2_3_vs_gap10.paf"
awk -F '\t' 'BEGIN{OFS="\t"} {
  print $1, "query",$3,$4, "target",$8+1,$9,
  "strand",$5, "aln",$4-$3,
  "identity",($11?$10/$11:0),"MAPQ",$12
}' "$OUT/flye_edges_2_3_vs_gap10.paf"
```

The GFA user output confirms segment sequences are
present (not `*`), so FASTA extraction is
appropriate. The aligner may show secondary/multiple
placements given near-identical copies and previous
quality differences; do not infer absence of copy from
only one reported alignment.

## Update: Flye edge sequences now placed directly on 5,328,449-bp gap10 candidate (25 Dec 2026)

The user extracted GFA segment sequences `edge_2` (13,723 bp) and
`edge_3` (21,888 bp) from the **main original Flye assembly graph**
and mapped them to the experimental rotated gap10 FASTA with
`minimap2 -x asm5 -c -N 20 --secondary=yes`.
Result PAF summary (target 1-based inclusive):

| Graph segment | Query alignment [0-based half open] | Target gap10 1-based interval | Strand | Aligned query | PAF identity | MAPQ |
|---|---|---|---|---|---|---|
| `edge_2` | 0–13723 | **5,192,828–5,206,551** | + | 13,723 / 13,723 | **0.9999** | 9 |
| `edge_2` | 0–13723 | **5,228,457–5,242,181** | - | 13,723 / 13,723 | **0.9996** | 0 |
| `edge_3` | 0–21888 | **5,206,552–5,228,439** | + | 21,888 / 21,888 | **1.0000** | 60 |

Interpretation: The graph's `edge_2` sequence **is conclusively
homologous to the inverted-repeat pair** previously discovered
at 5,192,822–5,206,558 and 5,228,450–5,242,187
(the differences in endpoints reflect graph segment length,
small differences/indels and alignment breakpoints).
The `edge_3` sequence perfectly aligns to the intervening
21,888bp sequence. In the candidate, `edge_3` ends
exactly at 5,228,439, immediately before the **10-bp
recovered junction bases GTGGCGCATA at 5,228,440–5,228,449**.
The reverse-strand `edge_2` alignment starts at
5,228,457, i.e. seven reference bases beyond the
inserted 10bp (5,228,450–5,228,456), in line with
previous 13,737/13,738bp full arm alignment extending
beyond the graph edges.

These data connect the original Flye graph structure
to the candidate's terminal inverted arm anatomy,
rather than inferring homology from similar lengths.
The observed path in the original Flye `assembly_info` remains
`-3,-2,1,2,3`, `circ=N`. Sequence placement is
**not** proof that a specific graph traversal is
the only biologically correct interpretation,
nor of a fully circularized/plasmid-free final chromosome.

**Next best test:** map the remaining large graph
`edge_1` (5,279,094 bp) onto the 5,328,449bp gap10
trial reference. This completes the sequence-level
correspondence between all three Flye graph segments
and allows us to identify any boundaries/gaps
not accounted for by the edge placements. Extract
from existing GFA without rerunning Flye:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
GRAPH=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
awk -F '\t' '$1=="S" && $2=="edge_1" {
  print ">edge_1\n" $3
}' "$GRAPH/assembly_graph.gfa" > "$OUT/flye_edge_1.fasta"
minimap2 -x asm5 -c "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
  "$OUT/flye_edge_1.fasta" > "$OUT/flye_edge_1_vs_gap10.paf"
awk -F '\t' '{
  printf "%s Query=%d-%d Target=%d-%d Strand=%s Identity=%.5f MAPQ=%d\n",
  $1,$3,$4,$8+1,$9,$5,($11?$10/$11:0),$12
}' "$OUT/flye_edge_1_vs_gap10.paf"
```

Save raw PAF locally; no NCBI replacement. Following
this, assess graph repeat multiplicity/alternate
adjacencies with long reads and the remaining
188bp omitted-prefix unaligned sequence, before
circular-aware repolishing and final QC.

## Update: large Flye graph edge maps contiguously across rotated gap10 FASTA boundary (25 Dec 2026)

The user extracted `edge_1` (5,279,094 bp) directly from the original
Flye `assembly_graph.gfa`, aligned it to
`NCPPB_2436_trial_gap10_rotated.fasta` (5,328,449 bp)
using `minimap2 -x asm5 -c`, and obtained exactly
two primary PAF alignment records:

```
edge_1 Query=86269-5279094 Target=1-5192827 Strand=+ Identity=0.99998 MAPQ=60
edge_1 Query=0-86269 Target=5242181-5328449 Strand=+ Identity=0.99998 MAPQ=60
```

PAF query intervals above are **0-based half open**; target
coordinates have been printed as **1-based inclusive**.
Together, they account for all **5,279,094 bp**
of edge_1, whose query wraps around the artificial
linear reference break (end 5,328,449 -> start 1).
No query part is missing; the query split is precisely
at base 86,269. This is a clean sequence-level
correspondence consistent with rotated circular
representation, **not independently confirmed
physical circular topology**.

Combined with prior graph edge mappings:
- edge_1: gap10 bases **5,242,181–5,328,449**
  and **1–5,192,827**;
- edge_2, first (+): **5,192,828–5,206,551**,
  13,723bp, PAF identity 0.9999;
- edge_3 (+): **5,206,552–5,228,439**,
  21,888bp, identity 1.0000;
- recovered 10 bp **5,228,440–5,228,449**
  (`GTGGCGCATA`);
- edge_2, second (-): **5,228,457–5,242,181**,
  13,723bp query length mapped to 13,725bp
  reference interval, identity 0.9996.
Note ~7 bases between end of insertion and edge_2
aligned start (5,228,450–5,228,456) and an
alignment overlap at base 5,242,181 between
edge_1 and reversed edge_2. These reflect
alignment/graph sequence representation and
must not be silently asserted to be exact graph
edge joins without a basewise comparison.

**Interpretation:** All three original Flye graph
segment sequences are now represented in the
gap10 candidate, and the dominant edge_1 spans
the candidate's linear breakpoint. The original
Flye path was `-3,-2,1,2,3`, `circ=N`;
the mapping makes the reconstruction intelligible
but does not prove uniqueness of the genomic
traversal. Independent raw ONT spanning evidence
is still needed at the candidate's current FASTA
breakpoint, in addition to prior independent
ONT/Illumina support for the repaired 10bp junction.
Further remaining work: examine alternative
graph-supported adjacencies/long reads, assess
the original 188 bp omitted-prefix-only query
segments, repolish circular-aware, and perform
submission-level QC. Do not replace NCBI record yet.

### Proposed independent breakpoint test

Construct a **synthetic 20kb breakpoint reference**
from the final 10kb and initial 10kb of the gap10
candidate, aligning raw ONT FASTQ to it and counting
long-read alignments spanning the midpoint with at
least 2kb on each side. Treat this as a *targeted
screen*, not independent validation of genome-wide
uniqueness: verify that the two unique 10kb anchors
do not have comparably good alignments elsewhere
in the candidate. Alternatively remap ONT reads
to a second full-chromosome rotation with the
breakpoint internal, which controls repeat mapping
against the whole genome. Prefer the second method
for definitive assessment.

## Update: 72 ONT read identifiers occur near both ends of the gap10 rotated FASTA

The user compared read identifiers from the first 5,000 bp and
last 5,000 bp of the **5,328,449-bp rotated gap10
candidate** in `ont_trial_gap10.bam`. Command used
`samtools view -F 0x100` (excluding secondary alignments
but **retaining supplementary alignments**), `sort -u`
and `comm -12`; **72 read IDs** were shared.

This is consistent with molecules spanning the candidate's
artificial FASTA linearisation boundary, but the shared
names may be represented by separate supplementary alignments,
and this initial screen does **not** prove single contiguous,
accurate long-read bridging.

Two reproducible scripts were added to the repo:
- [`scripts/rotate_single_fasta_for_junction_test.py`](../scripts/rotate_single_fasta_for_junction_test.py)
  — non-destructive single-contig rotation, reports where
  the old FASTA boundary maps in the new reference;
- [`scripts/audit_ont_arbitrary_junction.py`](../scripts/audit_ont_arbitrary_junction.py)
  — counts distinct ONT read IDs whose single **primary
  reference alignment** spans a configurable boundary
  plus 2 kb on each side, with MAPQ and CIGAR screens.

**Next experiment:** rotate at original candidate position
**2,500,001** (1-based). In the newly rotated 5,328,449bp
reference, the OLD FASTA boundary is between positions
**2,828,449 and 2,828,450**. Remap original filtered
ONT reads **against the entire chromosome** so the
join is internal and all competing loci remain available.
Outputs stay local (not Git tracked). Example:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/rotate_single_fasta_for_junction_test.py \
  --input "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
  --output "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --start1 2500001
minimap2 -t 8 -ax map-ont \
  "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2436_filt_trim.fastq.gz |
  samtools sort -@ 4 -o "$OUT/ont_gap10_rerotated_2500001.bam" -
samtools index "$OUT/ont_gap10_rerotated_2500001.bam"
python3 scripts/audit_ont_arbitrary_junction.py \
  --bam "$OUT/ont_gap10_rerotated_2500001.bam" \
  --contig NCPPB_2436_gap10_rerotated_2500001 \
  --boundary 2828449 --flank 2000
```

**Scientific safeguards:** A 2kb flank screen
is a first pass. Check high-confidence reads
against alternative arrangements and
base-level mismatch/indel patterns if supported.
This tests the old FASTA breakpoint, **not** the
already independently validated internal 10bp
junction. Cross-reference Flye edge_1 wrap mapping,
and do not assume that any full-length chromosome
rotation proves circularity. Original Flye `circ=N`.
Keep replacement/deposition paused pending
structural review, remaining 188 omitted-prefix
unaligned bases, final consensus polishing and QC.

## Update: independent ONT bridging of ORIGINAL FASTA breakpoint after second rotation (25 December 2026)

The user successfully:
1. Rotated the **5,328,449 bp** gap10 candidate so new position 1 corresponds to old position **2,500,001**, using `scripts/rotate_single_fasta_for_junction_test.py`.
2. The *old artificial FASTA breakpoint* is now internal, **between new positions 2,828,449 and 2,828,450**.
3. Remapped **48,322 filtered ONT sequences** from `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2436_filt_trim.fastq.gz` to the complete rerotated candidate using `minimap2 v2.31 -ax map-ont`, sorted/indexed the BAM.
4. Ran `scripts/audit_ont_arbitrary_junction.py --boundary 2828449 --flank 2000`.

Output:
```
Contig: NCPPB_2436_gap10_rerotated_2500001
Reference junction: between 2828449 and 2828450
Required spanning interval: 2826450-2830449, 2000 bp each side
Primary overlapping read identifiers: 109
Primary spanning read identifiers: 49
Spanning MAPQ0: 0
Spanning MAPQ1-19: 0
Spanning MAPQ20+: 49
Spanning without >100-bp total deletion or reference skip: 45
Spanning MAPQ20+ and without large deletion/skip: 45
```

Previous preliminary screen found **72 read identifiers** with records in the terminal 5kb of both ends of the *unrotated* candidate, but this could include supplementary alignments; new result is much stronger because **49 distinct primary alignments** individually cover >=2kb on both sides of the old artificial FASTA break, and **45** have no aggregate deletions >100bp or reference skips.

**Interpretation:** Strong independent long-read support for chromosome continuity at the old FASTA breakpoint, complementary to the extensive ONT and Illumina evidence for the separate corrected 10-bp `GTGGCGCATA` junction. Along with all three Flye graph edges placed in the candidate, this makes the circular representation highly plausible. But a primary alignment spanning the reference junction is still a reference-guided placement; we have not assessed base-level errors/indels within +/-100bp, possible alternate adjacencies, or phasing of repeats. No claim yet of submission-ready fully corrected consensus or exclusive unique assembly topology.

**Next targeted QC:** Examine `samtools mpileup` across a short (e.g. 101 bp) interval surrounding the old FASTA break in the new BAM; summarise reference allele consistency and high-quality indels, then move to circular-aware re-polishing and genome-wide QC. Also retain roadmap to test the 188 query bases omitted from original terminal prefix outside homology blocks and review potential alternative graph traversals.

Local files:
```
short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/NCPPB_2436_gap10_rerotated_2500001.fasta
short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/ont_gap10_rerotated_2500001.bam
```

### Nucleotide-level audit of old FASTA boundary

Added [`scripts/audit_ncppb2436_junction_pileup.py`](../scripts/audit_ncppb2436_junction_pileup.py),
a reproducible `samtools mpileup`-based report of
the base-level evidence in a configurable region spanning
an internal join. It reports, per reference base, pileup
depth, explicit reference matches, SNVs/ambiguous bases,
deletion placeholders, and the number of insertion/deletion
starting events, with specified MAPQ and base-quality
thresholds; local output is not committed. Example:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_junction_pileup.py \
  --reference "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --bam "$OUT/ont_gap10_rerotated_2500001.bam" \
  --contig NCPPB_2436_gap10_rerotated_2500001 \
  --boundary 2828449 --window 20 |
  tee "$OUT/ont_old_fasta_boundary_pileup_40bp.tsv"
```

This will produce 40 rows covering 20 bases on each
side, sufficient as a first QC screen. It is
not read-level phasing or an independently anchored
structural test; consider repeating with a wider
window and checking suspicious pileups with Illumina
afterwards. Prior 49 primary ONT reads spanning
2kb on each side already provide structural support.

## Update: base-level ONT pileup across the old FASTA breakpoint (25 Dec 2026)

The user ran `scripts/audit_ncppb2436_junction_pileup.py`
with `--window 20` at boundary **2,828,449/2,828,450**
of `NCPPB_2436_gap10_rerotated_2500001.fasta`;
filtered ONT BAM `ont_gap10_rerotated_2500001.bam`,
`samtools mpileup -q 20 -Q 10`. Local output:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/ont_old_fasta_boundary_pileup_40bp.tsv`.

**Results:** All 40 reference bases from
2,828,430 through 2,828,469 have pileup depth **64–67×**,
with no zero-coverage positions. **38/40 positions**
have zero mismatching bases; only **one mismatch
each** at **2,828,441** (C, 63/64 reference-matching)
and **2,828,448** (T, 64/65 reference-matching).
No insertion starts or deletion placeholders in this
window. **Three deletion-start observations** were
reported: one at **2,828,431** (T) and two at
**2,828,437** (G); the deletion lengths and precise
placement were not printed, and deletion placeholders
were zero within the displayed interval. The
immediately adjoining bases of the artificial join:
`2,828,449=G`: **65/65 reference matches**;
`2,828,450=A`: **66/66 reference matches**.
Coverage and matching remain smooth across the
join.

Paired with earlier **49 primary ONT molecules**
spanning 2kb on each side, all MAPQ>=20
(45 without >100 bp aggregate deletions or
reference skips), plus prior ONT and independent
Illumina evidence for the separate 10bp recovered
junction, these results provide **strong
independent evidence for both chromosome joins**.
All three original Flye GFA edges have been
mapped onto the 5,328,449 bp candidate, including
the major edge_1 wrapping around the FASTA
linearisation boundary. Biological circularity
is strongly supported, subject to usual
uncertainty in repeat-resolved graph paths.

**Assessment:** Candidate is sufficiently supported
structurally to move on to final consensus-polishing
and whole-genome QC planning; *not yet submission-ready*.
The 40bp pileup is a local ONT-based QC screen,
not genome-wide nucleotide certification or
a separate read-level haplotype analysis. Do not
interpret isolated mismatch and deletion-start
events as bona fide variants without inspection.

**Remaining critical work / priority order:**
1. Check **Illumina high-quality pileup** at the
   artificial old FASTA join in the rerotated
   candidate, to independently confirm local bases
   (the existing Illumina BAM against the earlier
   rotated candidate will not align across this
   artificially broken join). Use raw paired fastp
   reads aligned to the new rotated reference.
2. Assess the **188 bp of original omitted terminal
   prefix outside its homologous alignment blocks**,
   using exact 31-mers and raw-read support,
   to exclude an omitted authentic locus.
3. Perform **circular-aware consensus polishing**,
   preserving rotation and avoiding adding
   duplicated bases at the new terminal ends,
   then track nucleotide corrections and QC
   (both junctions, both repeat arms, genome-wide
   Illumina/ONT mapping, QUAST/CheckM, graph
   alternate-path assessment).
4. Only after quality review, decide whether
   the current NCBI deposition should be replaced.

Do **not** silently equate the 49 read spans with
49 distinct raw molecular library molecules in
the presence of potential raw-read duplicates,
although read identifiers themselves were deduplicated.

## Update: independent Illumina pileup confirms old FASTA breakpoint (25 December 2026)

The user mapped the **original fastp Illumina paired reads** to
`NCPPB_2436_gap10_rerotated_2500001.fasta` (5,328,449 bp)
with `minimap2 v2.31 -ax sr`, sorted/indexed
`illumina_gap10_rerotated_2500001.bam`, and ran
`scripts/audit_ncppb2436_junction_pileup.py` with the
same `--boundary 2828449 --window 20` as the previous
ONT test (`samtools mpileup` quality filters
MAPQ>=20, baseQ>=10).

**Result: an extraordinarily clean 40-bp interval**
from 2,828,430 to 2,828,469 (1-based, inclusive):
- Pileup coverage at every position: **173–185x**.
- At **all 40 positions**, `ref_matches == pileup_depth`,
  with **zero mismatches**, **zero deletion placeholders**,
  **zero insertion starts**, **zero deletion starts**.
- Immediately adjoining junction bases:
  **2,828,449 G = 177/177 exact matches**;
  **2,828,450 A = 175/175 exact matches**.
- The same junction previously had **49 distinct ONT
  primary alignments spanning at least 2kb either side**,
  all MAPQ>=20 (45 without >100-bp total deletion/skip),
  plus **ONT depth 64–67x** and 38/40 positions completely
  mismatch-free (one SNV-like ONT read observation at each
  of two positions).

**Assessment:** The **old FASTA end-to-start connection**
is now extremely well supported by independently generated
ONT and Illumina reads at the structure and nucleotide
levels. In this specific 40-bp window, no further
junction-correction is indicated. The separate
10bp reconstructed junction (`GTGGCGCATA`) was
independently tested previously with ONT/Illumina,
and original Flye graph edges `edge_1`, `edge_2`,
`edge_3` align comprehensively to candidate.
Biological circularity is strongly supported but
still reference-guided in parts, and a clear
final consensus QC package must precede changes
to any NCBI submission.

Local outputs:
```
short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/illumina_gap10_rerotated_2500001.bam
short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/illumina_old_fasta_boundary_pileup_40bp.tsv
```

**Next priority**: focus on remaining **188 bp of
original discarded 15,822-bp prefix not covered by
its three homologous alignment blocks**. These
are the original-prefix 0-based half-open intervals:
`[0,56)` (56bp), `[4522,4567)` (45bp),
`[5929,6016)` (87bp). Ask whether any unique
31-mers and any original ONT or Illumina reads
support these segments or their junction with
the retained sequence; unique 31-mer counts
over the entire omitted prefix previously showed
2,308/2,369 absent and all remaining 61 present
only once in Illumina reads, but the exact
coverage of these three small segments has
not been separately checked. If unsupported,
treat omitted sequence as artefactual; then
move to circular-aware final polishing and
whole-genome QC with a tracked consensus
difference report. Avoid repeatedly spending
effort on already validated joins.

## Update: 188bp unaligned original terminal prefix fragments have no full-length match to gap10 (25 Dec 2026)

The user extracted three parts of the original 15,822-bp Medaka2
prefix not covered by the earlier three PAF homologous blocks:
- original **1–56** (56 bp): `CACGCTCGTTGCGGCTGCGCTGAGGCCGGAGTGAGTATGACGCGGACGCTGGGTCA`;
- original **4,523–4,567** (45 bp): `ATCAGCGTGCGGATTCATGCGCACGCGTTTGCGCGGCTTCATCCA`;
- original **5,930–6,016** (87 bp): `GAGCCGTCCTGGTTCGGCGCACCGGCCTGGCTTTGCAGCTCGGCAGCCTGGAATCCGCCGTGCACGTGCGGCCGACGACCTGCATCG`.

For **all three**, exact forward and exact reverse-complement
full-length counts in `NCPPB_2436_trial_gap10_rotated.fasta`
were **zero**. This confirms no *exact contiguous* copy
of any full fragment exists in the corrected candidate.
It is NOT independent evidence that these fragments are
biologically absent; a divergent homolog, misassembly,
or authentic low-abundance/missing sequence remains possible.
Previously obtained Illumina 31-mer data across the
entire excluded prefix strongly favored absence:
2,308/2,369 prefix-specific canonical 31mers were unobserved;
none were present >=10 times (61 were observed once each).

Added [`scripts/audit_ncppb2436_unaligned_fragments.py`](../scripts/audit_ncppb2436_unaligned_fragments.py),
to produce **per-fragment** canonical exact Illumina 31-mer
support counts, excluding any k-mers present anywhere in
the corrected candidate and streaming original fastp paired reads.
The remaining critical question is raw-read support of
those three very short unique segments in the context of
adjacent sequences; absence/very low counts will provide
another helpful negative-control observation, albeit
overlapping 31-mers are not independent evidence.
Suggested reproducible next command:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
OLD=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
READS=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
python3 scripts/audit_ncppb2436_unaligned_fragments.py \
  --old "$OLD" \
  --candidate "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
  --r1 "$READS/NCPPB_2436_1.fastq.gz" \
  --r2 "$READS/NCPPB_2436_2.fastq.gz" \
  --out "$OUT/unaligned_188bp_illumina_31mer.tsv"
```

If fragment-specific evidence confirms lack of support,
shift to final polishing with a circular-aware
rotation/flanking procedure, checking both repaired
10bp join and old FASTA join, genome-wide mapping,
base-level discrepancies and complete QC. Do not
upload raw FASTQ, local trial assemblies, or BAM
into GitHub; do not replace NCBI yet.

## Update: final 188 bp of original prefix show zero diagnostic Illumina 31-mers (25 December 2026)

The user ran committed `scripts/audit_ncppb2436_unaligned_fragments.py`,
streaming both original fastp Illumina FASTQs (**5,467,969 reads
per mate; 10,935,938 read records total**) and comparing
canonical **31-mers entirely within each of the three short
unaligned fragments** against the entire 5,328,449-bp gap10
candidate. Results:

| Original Medaka2 prefix (1-based inclusive) | Length | Distinct canonical 31mers | Absent from gap10 candidate | Zero Illumina support | 1-2 | 3-9 | >=10 | Total occurrences |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1–56 | 56 bp | 26 | 26 | **26** | 0 | 0 | 0 | **0** |
| 4,523–4,567 | 45 bp | 15 | 15 | **15** | 0 | 0 | 0 | **0** |
| 5,930–6,016 | 87 bp | 57 | 57 | **57** | 0 | 0 | 0 | **0** |
| **Total** | **188 bp** | **98** | **98** | **98** | **0** | **0** | **0** | **0** |

All 98 distinct 31-mers specific to these fragments are
absent from **both** Illumina read sets; none occurs
even once. Every fragment previously also had **zero
exact full-length matches**, forward or reverse-complement,
to the gap10 candidate.

This specifically addresses the last 188bp not covered
by the three inverted homolog alignment blocks in the
old 15,822bp prefix and reinforces the previous whole-prefix
strand-invariant 31mer result (**2,308/2,369
prefix-only markers absent; remaining 61 had one
occurrence each; zero >=10**).
**Interpretation:** Extremely strong case that all
three residual fragments represent unsupported
assembly-specific sequence, not an authentic
missing locus. The 98 overlapping 31mers are
correlated, so cannot be treated as 98 independent
reads/mutations; exact kmer absence cannot rule
out every very divergent or very rare biological
sequence. Our conclusion relies on the
substantial combined homologous read support,
two independently verified chromosome junctions,
and full placement of Flye edges, not exact
kmer absence in isolation.

The **structural candidate is ready to ENTER
final consensus-polishing and whole-genome QC**.
This does **not** mean a final assembly has yet
been created, verified, or submitted. Do not
overwrite original polished stages or deposited
NCBI records while assessing corrections.

The local output is
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/unaligned_188bp_illumina_31mer.tsv`.

### Revised roadmap: polishing and release QC

1. **Inventory available polishing tools/versions and inputs**
   before deciding a reproducible non-destructive workflow:
   corrected gap10 FASTA (and alternative rotation),
   filtered ONT FASTQ, fastp Illumina paired reads,
   `medaka`, `polypolish`, `pypolca`
   (if installed), and existing Hybracter polishing
   method and outputs. Record software versions.
2. **Consensus polish**, using a copy under a new
   local `final_polishing/` subdirectory, retaining
   a candidate with both circular joins away from
   its artificial ends during each analysis. The
   previous Medaka2 consensus forms the majority
   of gap10 but the modified joins may need
   targeted circular-aware polishing. Avoid
   duplicated terminal bases, reference-rotation
   artefacts, repeat collapse, and unreviewed
   large structural changes.
3. **Difference audit** between trial and polished
   FASTAs: SNP/indel counts and coordinates,
   especially both junctions, both 13.7kb repeat
   arms and all low-Illumina-MAPQ repeat regions.
   Independently remap ONT and paired Illumina.
   Use explicit read and variant-quality filters;
   ambiguity in inverted repeats is not
   resolved by blindly accepting consensus
   substitutions.
4. **Whole-genome QC** (length, one chromosome,
   completeness/contamination, coverage/mappability,
   structural read consistency, concordance,
   problematic bases, circular topology flag,
   comparison against existing NCBI assembly).
5. Only **after** documented QC decide whether
   to replace the deposited assembly, recording
   accession/version and updated methods.

**Immediate next shell action (lightweight, no files altered):**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
for prog in medaka_consensus medaka polypolish pypolca bwa samtools minimap2; do
  printf '%-18s ' "$prog"
  command -v "$prog" || true
done
find ncppb-dec-26/hybracter-hybrid/processing/complete \
  -maxdepth 3 -path '*NCPPB_2436*' -print | head -40
```
This inventory avoids making an unsupported
assumption about locally available tools and
the appropriate final-polishing input stage.

## Update: available polishing stages and current environment inventory (25 December 2026)

The user ran `command -v` in active `genome-alignment`
environment and searched previously generated Hybracter
`processing/complete` files under the NCPPB 2436 sample.
Results:
- `medaka_consensus`, `medaka`, `polypolish`,
  `pypolca`: **not on PATH in currently activated
  genome-alignment environment**; they may exist
  in other Conda environments, not yet checked.
- `bwa`: `/usr/bin/bwa`.
- `samtools`: `/data/djs217/miniconda3/envs/genome-alignment/bin/samtools`.
- `minimap2`: `/data/djs217/miniconda3/envs/genome-alignment/bin/minimap2`.
- Existing NCPPB 2436 historical outputs at:
  `processing/complete/pypolca/NCPPB_2436/NCPPB_2436_corrected.fasta`,
  `NCPPB_2436.vcf`, `NCPPB_2436.report`, `logs/`;
  `processing/complete/medaka_rd_1/NCPPB_2436/consensus.fasta`;
  `processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta`
  (known original misassembled 5,344,261-bp reference);
  `processing/complete/polypolish/` files and
  `processing/complete/dnaapler/` outputs including
  `NCPPB_2436_reoriented.fasta` and logs.
- Initial `find ... | head -40` is only an
  **incomplete sample** of file paths; it does
  not establish all historical files or stage order.

**Recommendation:** Begin fresh polishing of the
structurally supported trial gap10 assembly,
without modifying any previous stages or
deposited records. The candidate was built from
Medaka2 consensus except for removal of the
unsupported terminal prefix, addition of the
10-bp junction, and rotation. It is reasonable
to evaluate Illumina-based polishing before
automatically repeating ONT-based Medaka, but
the actual workflow and masking/coordinate
handling must be chosen after reading existing
Pypolca report, VCF, historic logs and installed
environments. Ensure both joins are internal
to reference during mapping/polishing or use
validated circular-aware read alignment and
rotate back appropriately. Independently
review any SNP/indel calls within near-identical
inverted repeats; do not blindly accept changes
from ambiguously mapped short reads.

**Next lightweight read-only inventory:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
echo '=== Conda environments ==='
conda env list
echo '=== Hybracter Pypolca report ==='
cat ncppb-dec-26/hybracter-hybrid/processing/complete/pypolca/NCPPB_2436/NCPPB_2436.report
echo '=== Pypolca run log excerpts ==='
find ncppb-dec-26/hybracter-hybrid/processing/complete/pypolca/NCPPB_2436 \
  -type f -name '*.log' -print | head -8
echo '=== Available stage files ==='
find ncppb-dec-26/hybracter-hybrid/processing/complete \
  -type f -path '*NCPPB_2436*' \
  \( -name '*.fasta' -o -name '*.vcf' -o -name '*.report' \) \
  | head -65
```

No new polishing has yet been performed on
the corrected gap10 chromosome.

## Update: historical Pypolca report and Conda environment inventory (26 December 2026)

The user inspected available Conda environments and historical
Hybracter polishing products for NCPPB 2436.

**Environment inventory:** `genome-alignment` is active;
`hybracter_env` is installed, with **14 hashed
Snakemake-managed Conda env directories** beneath
`/data/djs217/miniconda3/envs/hybracter_env/lib/python3.11/site-packages/hybracter/workflow/conda/`.
Do not assume their package contents or executable names until
they have been checked. Prior `command -v` in
`genome-alignment` found `bwa`, `samtools`,
`minimap2` but not `pypolca`, `polypolish` or
`medaka_consensus`.

**Historical Pypolca report** from
`ncppb-dec-26/hybracter-hybrid/processing/complete/pypolca/NCPPB_2436/NCPPB_2436.report`:
```
Stats BEFORE polishing:
Substitution Errors Found: 1
Insertion/Deletion Errors Found: 0
Assembly Size: 5344271
Consensus Quality Before Polishing: 100.0
Consensus QV Before Polishing: 67.28
```
Crucially, this is the **old 5,344,271-bp input
assembly**, NOT the reconstructed 5,328,449-bp
candidate. Pypolca's reported one substitution,
zero indels and estimated QV 67.28 cannot simply
be assigned to the revised assembly or used to
validate structure. Previous polishing history
must be checked for exact orientation, one
substitution's allele and coordinates before any
carry-over.

Prior stage files found:
- `processing/complete/medaka_rd_1/NCPPB_2436/consensus.fasta`
- `processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta`
- `processing/complete/polypolish/NCPPB_2436.fasta`
- `processing/complete/pypolca/NCPPB_2436/NCPPB_2436_corrected.fasta`
- `processing/complete/pypolca/NCPPB_2436/NCPPB_2436.vcf`
- `processing/complete/pypolca/NCPPB_2436/pypolca_1797794962.5033302.log`
- two dnaapler reorientation FASTAs (including
  `NCPPB_2436_reoriented_chrom_and_plasmids.fasta`).
Do not confuse original pre-reconstruction
sequence with corrected gap10 input.

**Next step: read-only focused inventory.**
Inspect prior VCF, historical report/log start, stage
sequence lengths, and locate `pypolca` and
`polypolish` executable paths inside Conda environments.
Avoid rerunning complete ONT Medaka sequence polishing
unless diagnostics show value: major part of gap10
candidate already inherits historical Medaka2 base
consensus. Consider non-destructive fresh Pypolca
and/or Polypolish on a **rotated, circular-aware**
candidate using independent Illumina data,
auditing candidate differences manually, particularly
repeat family and both joins.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
BASE=ncppb-dec-26/hybracter-hybrid/processing/complete
echo '=== Historical Pypolca VCF variants ==='
grep -v '^##' "$BASE/pypolca/NCPPB_2436/NCPPB_2436.vcf" | head -20
echo '=== Historical Pypolca logfile (first 65 lines) ==='
sed -n '1,65p' "$BASE/pypolca/NCPPB_2436"/pypolca_*.log
echo '=== Stage lengths and counts ==='
for file in \
 "$BASE/medaka_rd_2/NCPPB_2436/consensus.fasta" \
 "$BASE/polypolish/NCPPB_2436.fasta" \
 "$BASE/pypolca/NCPPB_2436/NCPPB_2436_corrected.fasta"; do
  echo "FILE $file"
  awk '/^>/ {n++;next} {bp+=length($0)} END {print "contigs=" n, "bp=" bp}' "$file"
done
echo '=== Pypolca / Polypolish executables ==='
find /data/djs217/miniconda3/envs \
  \( -type f -o -type l \) \
  \( -name pypolca -o -name polypolish -o -name medaka_consensus \) \
  -print 2>/dev/null | head -35
```

No polished gap10 output has yet been generated.

## Update: all three polishing tools located without installation (26 December 2026)

The initial recursive `find` of all Conda package trees was too slow,
but a targeted search limited to environment `bin/` directories
successfully located:

| Executable | User's `trycycler_env` | Hybracter's Snakemake-managed Conda environment |
|---|---|---|
| `pypolca` | `/data/djs217/miniconda3/envs/trycycler_env/bin/pypolca` | `/data/djs217/miniconda3/envs/hybracter_env/lib/python3.11/site-packages/hybracter/workflow/conda/0fcc9ec241b3ce0e30038e5f40c171b9_/bin/pypolca` |
| `polypolish` | `/data/djs217/miniconda3/envs/trycycler_env/bin/polypolish` | `/data/djs217/miniconda3/envs/hybracter_env/lib/python3.11/site-packages/hybracter/workflow/conda/5d460770182e50ff6a7e28cac53691b9_/bin/polypolish` |
| `medaka_consensus` | `/data/djs217/miniconda3/envs/trycycler_env/bin/medaka_consensus` | `/data/djs217/miniconda3/envs/hybracter_env/lib/python3.11/site-packages/hybracter/workflow/conda/7aafc1085ca44eee01942c03ca74ecad_/bin/medaka_consensus` |

These paths were confirmed executable by `-x`; tool versions
and runtime dependencies of `trycycler_env` have NOT yet
been checked. **No new installation required.**

The earlier full Pypolca VCF included non-reference-genotype
calls at old positions **21,421 G>C** (high apparent alt support
but near-zero alt MAPQ) and **5,316,803 C>G** (low depth /
low MAPQ), whereas the historical report lists only
**one accepted substitution**. Therefore, historical VCF
rows must not be equated with actual consensus changes;
do not transfer these calls blindly to the trial gap10 candidate.

**Revised next action:** activate `trycycler_env` and
check Pypolca, Polypolish and Medaka versions and the
exact Pypolca CLI before choosing a reproducible
first polishing command. Use the **5,328,449-bp
re-rotated reference**
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/NCPPB_2436_gap10_rerotated_2500001.fasta`
so the original FASTA join and repaired 10bp junction
are interior, rather than the chromosome cut.
The next execution should write to a **fresh**
`final_polishing/` work directory, never overwrite
existing Hybracter outputs, and should retain
the Pypolca VCF/report and an unmodified input
FASTA for independent variant review. Use original
fastp paired Illumina FASTQ files as inputs.
Assess all proposed changes in low-mappability
repeats and both junction windows before adopting
a revised consensus.

Suggested lightweight check:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
echo '=== Executable paths ==='
command -v pypolca polypolish medaka_consensus
echo '=== Pypolca CLI ==='
pypolca --help | head -65
echo '=== Pypolca run options ==='
pypolca run --help | head -95
echo '=== Versions / availability ==='
polypolish --version
medaka_consensus --version
command -v bwa samtools freebayes
```
If `pypolca --help` or the `run --help` subcommand
does not fit the installed CLI, inspect command output
rather than guessing arguments. Historical Pypolca was
v0.3.1 and used `--careful True`, `--min_alt 4`,
`--min_ratio 3`, 8 threads and fastp reads.

## Update: polishing CLI and dependencies verified (26 December 2026)

The user activated `trycycler_env`. `pypolca --help`
and `pypolca run --help` worked. The available
`pypolca run` CLI is compatible with historical
Hybracter settings:
`-a/--assembly`, `-1/--reads1`, `-2/--reads2`,
`-t/--threads`, `-o/--output`,
`--careful` (= `--min_alt 4 --min_ratio 3`),
`-n/--no_polish` (generate VCF and assembly evaluation
without applying modifications), `-p/--prefix`.
Avoid `--force` so existing outputs cannot be overwritten.

Dependencies available in `trycycler_env/bin`:
`bwa`, `samtools`, `freebayes`.
`polypolish --version` reports **0.6.0**.
`medaka_consensus --version` is NOT a supported flag
and printed `Invalid option: --version`; the Python
`pkg_resources` deprecation warnings are not proof
of a failure.

**Recommended immediate next action: assessment-only Pypolca
on the full corrected chromosome** in its second rotation,
not the historical incorrect 5,344,271 bp Polypolish input.
Use original fastp paired reads and the same conservative
`--careful` thresholds as the old Hybracter pipeline.
Create an otherwise empty new local `final_polishing`
directory and **do not use `--force`**. The `--no_polish`
option produces VCF and assessment; **does not produce
a polished consensus**. Before any correction, examine
all variants' `GT`, `AO/RO`, `MQM/MQMR`,
`DP`, and genomic placement within the near-identical
inverted repeat arms or the two circular joins.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta"
READS=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
DEST="$OUT/final_polishing/pypolca_assessment"
test -s "$REF" || { echo "Missing input FASTA"; exit 1; }
test ! -e "$DEST" || { echo "Refusing to overwrite: $DEST"; exit 1; }
mkdir -p "$OUT/final_polishing"
pypolca run --assembly "$REF" \
  --reads1 "$READS/NCPPB_2436_1.fastq.gz" \
  --reads2 "$READS/NCPPB_2436_2.fastq.gz" \
  --threads 8 --output "$DEST" \
  --careful --no_polish --prefix NCPPB_2436_gap10
echo '=== Assessment summary ==='
cat "$DEST/NCPPB_2436_gap10.report"
echo '=== VCF non-reference genotypes / calls ==='
grep -v '^##' "$DEST/NCPPB_2436_gap10.vcf" | cut -f1-10 | head -25
```

Note: the final grep is exploratory; its output can
be long from `INFO` fields. For quick counts prefer
`grep -vc '^#' ...vcf` and explicitly parse genotype.
Pypolca input FASTA and original Hybracter outputs
must remain untouched. If `pypolca run` fails, inspect
the exception/log before any `--force` retry.

## Update: final gap10 Pypolca assessment finds ZERO consensus corrections (26 December 2026)

The user ran **Pypolca v0.3.1**, within `trycycler_env`,
on the **5,328,449 bp gap10 re-rotated chromosome**,
using original fastp paired Illumina reads, `--careful`
(`min_alt=4`, `min_ratio=3`), **`--no_polish`**,
eight threads, and a fresh isolated output directory:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/pypolca_assessment/`.

The run completed successfully, with alignment via BWA,
samtools sorting/indexing, and freebayes variant calling.
The Pypolca report/log states exactly:
```
Stats BEFORE polishing:
Substitution Errors Found: 0
Insertion/Deletion Errors Found: 0
Assembly Size: 5328449
Consensus Quality Before Polishing: 100.0
Consensus QV Before Polishing: 100.0
```

**Interpretation:** With the conservative thresholds,
Pypolca identifies **zero acceptable consensus edits**
to the reconstructed chromosome. `--no_polish` deliberately
did not generate a revised FASTA. The formal QV=100
is the tool's arithmetic/result convention when it
calls zero errors, **NOT experimentally verified,
error-free Q100 sequence accuracy**. This distinction
is important for manuscripts and NCBI metadata.

Taken alongside:
- two strongly read-supported chromosome joins;
- exact reconstruction and original Flye GFA correspondence;
- complete absence of 98 fragment-specific Illumina 31mers
  from the 188bp residual original prefix;
- broad original-prefix artefact kmer and coverage audit;
- complete remapping of original ONT and Illumina reads
  for join validation;

the corrected 5,328,449bp candidate is strongly
supported structurally and has no Pypolca-detected
Illumina-based consensus changes. **Avoid automatic
extra polishing:** Medaka, Polypolish or another
Pypolca round may introduce repeat-specific errors
when short reads cannot be uniquely assigned.
No deposited assembly replacement performed.

**Next: lightweight post-assessment checks**:
1. Confirm `NCPPB_2436_gap10.report`, total VCF
   records and non-reference (`GT` 1) genotype
   count. An unfiltered VCF can contain many variants
   not accepted as corrections; preserve these
   for targeted review, particularly inverted repeats.
2. Sequence integrity: one contig, exact
   5,328,449bp, no Ns, reference checksum;
   examine depth/coverage and mapping quality
   across all intervals with a modest reproducible
   QC summary. Compare reference circular boundary
   validation and repaired 10-bp join outputs
   already generated rather than remapping
   millions of reads unnecessarily.
3. Check completeness/contamination
   (e.g. CheckM2) and assembly-level statistics,
   then compare against original 5,344,261bp
   Medaka2 and original processed
   Pypolca 5,344,271bp assembly,
   documenting structural delta.
4. Decide orientation for deposition and ensure
   final FASTA record is properly circularized
   and no erroneous prefix/base duplication
   is reintroduced; preserve the 5,328,449bp
   validated trial in a read-only provenance
   record, not silently overwrite.
5. NCBI version/submission updates only after
   complete QC and author review.

Recommended read-only immediate commands:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
DEST="$OUT/final_polishing/pypolca_assessment"
echo '=== Pypolca report ==='
cat "$DEST/NCPPB_2436_gap10.report"
echo '=== Total called VCF records ==='
grep -c -v '^#' "$DEST/NCPPB_2436_gap10.vcf" || true
echo '=== VCF called genotypes ==='
awk -F '\t' '!/^#/ {split($10,a,":"); n[a[1]]++} END {for(g in n) print g,n[g]}' \
 "$DEST/NCPPB_2436_gap10.vcf" | sort
echo '=== FASTA sequence summary ==='
python3 - "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" <<'PY'
import sys,hashlib
records,parts=0,[]
for line in open(sys.argv[1]):
    if line.startswith('>'): records+=1
    elif line.strip(): parts.append(line.strip().upper())
seq=''.join(parts)
print('records',records,'bp',len(seq),'N',seq.count('N'),
      'sha256',hashlib.sha256(seq.encode()).hexdigest())
PY
```

## Update: final gap10 FASTA checksum and FreeBayes call-count discrepancy (26 December 2026)

The user inspected the **completed assessment-only Pypolca run**
and the exact FASTA used for this analysis.

Pypolca v0.3.1 report, input length 5,328,449 bp:
```
Substitution Errors Found: 0
Insertion/Deletion Errors Found: 0
Assembly Size: 5328449
Consensus Quality Before Polishing: 100.0
Consensus QV Before Polishing: 100.0
```

However, the unfiltered `NCPPB_2436_gap10.vcf`
has **140 FreeBayes candidate VCF records**:
**12 with `GT=0`** and **128 with `GT=1`**,
as extracted from sample field 10. These
genotypes are **not equivalent to 128 polished
corrections**, since the Pypolca report accepted
zero edits. But we should NOT dismiss all
128 as repeat mapping artefacts without inspecting
allele counts, mapping quality, and coordinates.
A strong `GT=1` call could be filtered under
Pypolca's `--careful` thresholds or for other
reasons; this requires an explicit evidence audit
before final sign-off.

Exact input FASTA integrity:
- **one** sequence record,
- **5,328,449 bp**,
- **zero Ns**,
- SHA256 of **uppercase concatenated nucleotide
  sequence** (not file bytes):
  `7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`.
- File:
  `short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/NCPPB_2436_gap10_rerotated_2500001.fasta`.

**Next step: explain this VCF/report distinction.**
Added
[`scripts/summarize_ncppb2436_pypolca_vcf.py`](../scripts/summarize_ncppb2436_pypolca_vcf.py)
to parse all FreeBayes records, produce a
local concise TSV with genotype, DP, AO, RO,
allele ratio, average alt/ref read mapping
qualities and regions. It maps coordinates from
second-rotated FASTA back to the original gap10
rotated candidate to flag two inverted arms,
both junctions, and original FASTA breakpoint.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
DEST="$OUT/final_polishing/pypolca_assessment"
python3 scripts/summarize_ncppb2436_pypolca_vcf.py \
  --vcf "$DEST/NCPPB_2436_gap10.vcf" \
  --out "$DEST/NCPPB_2436_gap10_vcf_review.tsv"
echo '=== GT1 records with highest alt/ref ratio ==='
awk -F '\t' 'NR>1 && $6=="1" {print}' \
  "$DEST/NCPPB_2436_gap10_vcf_review.tsv" |
  sort -t $'\t' -k10,10gr | head -15
```

This is diagnostic and read-only with respect
to the candidate FASTA and Pypolca output
(other than writing a new local summary TSV).
Depending on result, inspect raw VCF, Pypolca
acceptance criteria, and per-site short-read
and ONT support. Do not call the consensus final
until the large `GT=1` call count is explained.

## Critical correction: numerous strong Illumina variants found despite zero-error `--no_polish` report (26 Dec 2026)

The user ran `scripts/summarize_ncppb2436_pypolca_vcf.py`
on the **140 records** of the **Pypolca v0.3.1
`--no_polish`** FreeBayes VCF for the second-rotated
5,328,449bp gap10 candidate. Genotypes: 128 `GT=1`
and 12 `GT=0`. Observed region call counts:
left repeat arm 1, central 21.9kb edge_3 1,
right repeat arm 1, repaired 10bp itself 0,
old FASTA join +/-2kb 0, repaired join +/-2kb 0.

**Important correction to previous optimistic interpretation**:
The `--no_polish` report indicated 0 substitutions,
0 indels and arithmetic QV=100 but this clearly
**does not substantiate zero nucleotide errors**.
Numerous high-coverage, high-MAPQ, near-fixed
alternative allele calls in unique-looking loci
are present; e.g. second-rotated:
- 5,256,047 A>G: RO 1, AO 554, MQMR/MQM 60/60;
- 5,212,074 T>C: RO 1, AO 419, MQ 60/60;
- 836,216 A>G: RO 1, AO 308, MQ 60/60;
- 473,768 A>G: RO 1, AO 300, MQ 60/60;
- 2,668,038 A>G: RO 1, AO 282, MQ 60/60;
- 2,712,425 T>C: RO 1, AO 268, MQ 60/60,
  inside the `intervening_edge_3` sequence.

These calls are not readily dismissed as repeat
mapping artifacts and need formal consensus
assessment and review. Pypolca's `--no_polish`
may bypass actual consensus correction acceptance
and therefore mislead the count/QV; verify by
inspecting installed source or running a complete
fresh **separate** `pypolca run --careful`
on a copy of the candidate in a fresh output
directory, without `--force`. Do NOT silently
promote such a FASTA to final; compare exact
changes to original and inspect repeat/junction
positions first.

**Bug detected in VCF summary script:** original
AO/RO grouping counted just 18 `GT=1` variants
with ratio >=3 and 1 below 3, leaving 109
apparently unclassified. This arose because
`RO=0` was assigned `NA` (undefined ratio).
Corrected script now assigns `INF` for `RO=0,
AO>0` and includes these in the >=3 group.
Previous user output was **not a reliable
count of high-confidence ratio calls**.
Latest script commit `b1bdd663`.

**Next safe, low-compute diagnostic**, before
a second whole-read mapping:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
DEST="$OUT/final_polishing/pypolca_assessment"
python3 scripts/summarize_ncppb2436_pypolca_vcf.py \
  --vcf "$DEST/NCPPB_2436_gap10.vcf" \
  --out "$DEST/NCPPB_2436_gap10_vcf_review.tsv"
echo '=== Installed no-polish control flow ==='
python3 - <<'PY'
import inspect
import pypolca
from pathlib import Path
print('package:', Path(inspect.getfile(pypolca)).parent)
PY
grep -R -n -C 5 'no_polish' \
 /data/djs217/miniconda3/envs/trycycler_env/lib/python3.10/site-packages/pypolca \
 --include='*.py' | head -100
```

If source confirms skipping `fix_consensus_from_vcf`,
the old report's zero edits/QV is an artifact of
`--no_polish` rather than evidence against
the 128 strong FreeBayes calls. A full careful
run is then justified in a separate local directory,
followed by detailed edits review. Preserve validated
chromosome joins and the original reference checksum.

## Confirmed 26 Dec 2026: `--no_polish` zero corrections are an implementation artefact; fix syntax error

The user directly inspected Pypolca v0.3.1 source in
`trycycler_env/lib/python3.10/site-packages/pypolca/__init__.py`,
lines approximately 250–263:
```python
if no_polish is False:
    subs, indels = fix_consensus_from_vcf(
        assembly_temp, vcf, out_fasta, min_alt, min_ratio
    )
else:
    subs, indels = 0, 0
create_report(vcf, assembly_temp, report_file, subs, indels)
```

**Definitive correction:** earlier `--no_polish` report of zero
substitutions, zero indels and QV=100 is **not valid evidence of
absence of errors**. Pypolca *skips consensus evaluation and
correction counting* on that branch and supplies `subs,indels=0,0`
to its report calculation. The resulting VCF remains useful:
140 variant records, 128 `GT=1`; many have very high Illumina
support and high mapping qualities away from known repeats.
A fresh **normal careful Pypolca run** is now required;
its output FASTA must be audited before acceptance.

**Script bug and fix:** previous update introduced literal `\n`
characters into the Python source of
`scripts/summarize_ncppb2436_pypolca_vcf.py` at line 84,
causing `SyntaxError: unexpected character after line continuation character`.
Fixed in GitHub commit **`4d27d132`** by replacing those
with actual source line breaks, retaining `RO=0, AO>0`
as infinite alternative/reference ratio. Ensure
`python3 -m py_compile scripts/summarize_ncppb2436_pypolca_vcf.py`
passes after `git pull` before rerunning. The
former flawed 18 count for AO/RO>=3 was incomplete
because zero-reference observations were not classified.

**Next non-destructive polishing run:** use the exact
5,328,449bp second-rotated candidate (sequence SHA256
`7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`);
separate fresh output directory, original Illumina
fastp pairs, Pypolca v0.3.1 `--careful` and 8 threads,
**without `--no_polish` and without `--force`**.
After it finishes, report accepted substitutions,
indels, new assembly length, corrected FASTA,
VCF and exact sequence changes, **especially** at
validated 10bp and old FASTA joins and both
13.7kb inverted repeat arms. Original input
and previous assessment must be preserved unchanged.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/summarize_ncppb2436_pypolca_vcf.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta"
READS=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
DEST="$OUT/final_polishing/pypolca_careful_run1"
test ! -e "$DEST" || { echo "Refusing to overwrite $DEST"; return 1 2>/dev/null || exit 1; }
pypolca run --assembly "$REF" \
  --reads1 "$READS/NCPPB_2436_1.fastq.gz" \
  --reads2 "$READS/NCPPB_2436_2.fastq.gz" \
  --threads 8 --output "$DEST" --careful \
  --prefix NCPPB_2436_gap10
cat "$DEST/NCPPB_2436_gap10.report"
```

Do not replace any NCBI accession until a complete
sequence-change and QC review. 

## Update: actual conservative Pypolca run accepted 127 SNP corrections (26 December 2026)

The user successfully completed normal (`--no_polish False`)
**Pypolca v0.3.1** using the original paired Illumina
fastp reads, `--careful` (`min_alt=4`, `min_ratio=3`),
8 threads and the unchanged re-rotated **5,328,449-bp**
gap10 chromosome as input. Crucially the fresh output is
in the separate work directory
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/pypolca_careful_run1/`.

Reported:
```
Stats BEFORE polishing:
Substitution Errors Found: 127
Insertion/Deletion Errors Found: 0
Assembly Size: 5328449
Consensus Quality Before Polishing: 100.0
Consensus QV Before Polishing: 46.23
```

Output FASTA:
`pypolca_careful_run1/NCPPB_2436_gap10_corrected.fasta`.
VCF:
`pypolca_careful_run1/NCPPB_2436_gap10.vcf`.
Input reference and earlier assessment remain unmodified.
**This resolves the earlier apparent 0-versus-128
discrepancy:** `--no_polish` bypassed correction
counting entirely. The normal run accepted 127
substitution fixes; the previous VCF had 128 `GT=1`
records, though full record-by-record equivalence
has not been established. Reported **QV=46.23
describes pre-correction sequence, not measured
post-polish accuracy**. Do not infer correctness
of every correction solely from the report.

Added [`scripts/audit_ncppb2436_pypolca_changes.py`](../scripts/audit_ncppb2436_pypolca_changes.py)
to compare original vs corrected exact nucleotide
sequences, count the edit types, record both
sequence SHA256 checksums, report per-edit
positions in second-rotated and earlier gap10
coordinates, and flag edits in either 13.7kb
inverted repeat arm, the central Flye edge_3
segment, the reconstructed 10bp junction, or
within 2kb of either chromosome join. It
requires **unchanged equal lengths** and will
abort safely if Pypolca introduced indels;
then use proper whole-genome alignment instead.

Immediate reproducible next action:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/audit_ncppb2436_pypolca_changes.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
DEST="$OUT/final_polishing/pypolca_careful_run1"
python3 scripts/audit_ncppb2436_pypolca_changes.py \
  --before "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --after "$DEST/NCPPB_2436_gap10_corrected.fasta" \
  --out "$DEST/NCPPB_2436_gap10_accepted_edits.tsv"
echo '=== Changes in arms and join windows ==='
awk -F '\t' 'NR==1 || $5!="elsewhere" {print}' \
 "$DEST/NCPPB_2436_gap10_accepted_edits.tsv" | head -60
```

Then decide whether targeted per-site Illumina/ONT
inspection or another polishing/validation pass
is warranted. Do not publish or replace NCBI
assembly until polishing changes and structural
join validations are independently checked.

## Update: exact sequence comparison verifies all 127 Pypolca edits, 26 December 2026

The user successfully ran committed
`scripts/audit_ncppb2436_pypolca_changes.py`
after `git pull --ff-only` and Python syntax check.
The **before** FASTA was the 5,328,449-bp second-rotated
gap10 candidate; **after** FASTA was the first careful
Pypolca v0.3.1 output. Both have **one identical
header**, **5,328,449 bases**, and **zero Ns**.
Independent position-by-position comparison verified
**exactly 127 substitutions and no length change**,
fully agreeing with Pypolca's normal-run report
(127 substitutions, zero indels).

- Before uppercase-base SHA256:
  `7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`.
- After uppercase-base SHA256:
  `41038493cb47dd768cf03665740436dfe78f7ee4c07a48da07a2747257c696bc`.
- Substitution classes: **82 A>G**, **44 T>C**,
  **1 G>C**. The pronounced 126/127 A>G/T>C
  pattern warrants documentation, though its
  mechanistic origin is not yet established.
- Regions: **125 elsewhere**, **one in
  `intervening_edge_3`**, **one in
  `right_inverted_arm`**.
- **No edits in either repaired 10bp sequence or
  either 2kb junction flank**, based on the
  script's annotation. Neither circular-join
  sequence was changed by this polishing run.

Two complex-region edits requiring particular
attention (coordinates are 1-based):
| Pypolca-corrected position, second-rotated | Earlier gap10 position | Before > after | Region |
|---:|---:|---|---|
| 2,712,425 | 5,212,425 | T>C | Between repeat arms, Flye edge_3 |
| 2,734,038 | 5,234,038 | G>C | Right inverted-repeat arm |

Local audit file:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/pypolca_careful_run1/NCPPB_2436_gap10_accepted_edits.tsv`.

**Interpretation:** We now have strong independent
evidence that the first Pypolca result is exactly
127 single-nucleotide changes, without introducing
any base-count or junction changes. The copy-specific
validity of the **G>C change inside a near-identical
inverted repeat** still needs specific checking;
a short-read substitution there could reflect
multi-mapping. Also examine Illumina/ONT evidence
for the `edge_3` T>C (likely unique context)
and any unexpectedly strand-biased SNPs. Do not
call final assembly fully verified or submit to
NCBI until targeted repeat call and whole-genome
QC are complete.

**Next targeted read-only check on existing Pypolca
VCF, no read remapping required:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
DEST="$OUT/final_polishing/pypolca_careful_run1"
echo '=== Two complex-region SNP VCF records ==='
awk -F '\t' '$2==2712425 || $2==2734038 {print}' \
 "$DEST/NCPPB_2436_gap10.vcf"
echo '=== Other variant calls in the repeat family and intervening region ==='
awk -F '\t' 'BEGIN{OFS="\t"} !/^#/ && $2>=2692822 && $2<=2742187 \
 {print $2,$4,$5,$8,$10}' \
 "$DEST/NCPPB_2436_gap10.vcf"
```
NB: the second command's numeric interval is
deliberately a **broad region in the second
rotation** (offset 2,500,000) covering original
left repeat, intervening edge, and right repeat.
Use exact positions of two accepted variants
for primary analysis; inspect strand balance,
read MAPQ, depth and ONT evidence if ambiguous.

After this, perform final QC, including CheckM2,
assembly completeness/contamination, mapping
and circular-join confirmation on the **polished**
FASTA (not only unpolished FASTA).

## Targeted Pypolca SNP review (26 December 2026): central strong; right repeat ambiguous

The user extracted FreeBayes read support for the only two
accepted Pypolca substitutions inside the reconstructed
inverted-repeat/intervening region (second rotation,
coordinates 1-based):

| Position in second rotation | earlier gap10 coordinate | Call | DP | RO | AO | Mean ref MAPQ | Mean alt MAPQ |
|---:|---:|---|---:|---:|---:|---:|---:|
| 2,712,425 | 5,212,425 | T>C | 269 | 1 | 268 | 60 | **60** |
| 2,734,038 | 5,234,038 | G>C | 105 | 16 | 81 | 7.8125 | **0.666667** |

**Interpretation:**
- The **T>C** within the `edge_3` intervening sequence
  has highly persuasive Illumina support from 268
  alternate reads at mean MAPQ60, so likely
  a valid correction.
- The **G>C** in the right inverted repeat has an
  apparently high alternate allele count, but
  almost all alternate-supporting reads are
  non-unique (mean MAPQ ~0.67). The reference
  allele also has low mean MAPQ ~7.81.
  **This call cannot resolve the true copy-specific
  nucleotide state; do not blindly accept G>C**
  nor automatically revert it to G without further
  phasing/independent support. It could represent
  cross-mapping to the nearly identical inverted
  left arm rather than an error.
- Therefore the Pypolca-polished assembly with
  all 127 substitutions is **provisional**.
  Original reconstructed unpolished assembly
  remains safely retained with checksum
  `7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`;
  provisional polished checksum
  `41038493cb47dd768cf03665740436dfe78f7ee4c07a48da07a2747257c696bc`.
- No changed bases within 2 kb of either
  reconstructed join; structural evidence
  remains strong.

**Next: locate existing mapped ONT BAM and inspect
repeat-copy-specific evidence**, favoring individual
long reads with unique flank anchoring or long-range
haplotype phasing. Read-depth alone and ONT
pileup without repeat-copy discrimination may
also be ambiguous. Before proposing a G/C
decision, verify that the old mapping BAM
actually matches second-rotated candidate and
determine whether it contains reads anchored
across either inverted repeat's unique flank
to site 2,734,038. An initial lightweight
read-only check:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
echo '=== Available ONT mapping and index ==='
ls -lh "$OUT"/*rerotated*.bam* 2>/dev/null
echo '=== BAM reference name/length ==='
samtools idxstats "$OUT/ont_gap10_rerotated_2500001.bam" | head
echo '=== ONT alignments at disputed right-arm position ==='
samtools view -c "$OUT/ont_gap10_rerotated_2500001.bam" \
  'NCPPB_2436_gap10_rerotated_2500001:2734038-2734038'
```
If the BAM/index is absent or target reference
name differs, do not guess; inspect `samtools view -H`.
The next analysis should use the existing
ONT alignments to distinguish right vs left
repeat copy, ideally with reads spanning
unique sequence and the questioned site.

## ONT evidence inventory at ambiguous repeat-arm SNP (26 December 2026)

The user verified **existing indexed ONT BAM**
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/ont_gap10_rerotated_2500001.bam`
(305 MB, 148 KB BAI) and independently mapped
Illumina BAM (446 MB with 21 KB BAI), both from
25 December 2026. `samtools idxstats` confirms
ONT reference name
`NCPPB_2436_gap10_rerotated_2500001`
and length **5,328,449 bp**. There are **128
ONT alignment records** overlapping position
**2,734,038** (the G>C correction in the right
inverted arm). Count includes any supplementary
and secondary records not explicitly excluded;
not equivalent to 128 uniquely assigned
independent molecules. The previous Illumina
VCF at this site has AO=81, RO=16, alt mean
MAPQ=0.6667, ref mean MAPQ=7.8125: clearly
ambiguous repeat assignment.

**Next targeted diagnostic, no new mapping:** 
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
BAM="$OUT/ont_gap10_rerotated_2500001.bam"
REF="$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta"
SITE=NCPPB_2436_gap10_rerotated_2500001:2734038-2734038

echo '=== Primary aligned ONT records at site (exclude secondary/supplementary) ==='
samtools view -c -F 0x900 "$BAM" "$SITE"
echo '=== High-MAPQ primary ONT alignments ==='
samtools view -c -F 0x900 -q 20 "$BAM" "$SITE"
echo '=== Per-read/reference base evidence (all vs MAPQ>=20) ==='
samtools mpileup -r "$SITE" -f "$REF" -Q 10 -q 0 "$BAM"
samtools mpileup -r "$SITE" -f "$REF" -Q 10 -q 20 "$BAM"
```
Note: `samtools mpileup` reference-base
match characters `.,` and explicit nucleotide
mismatches require parsing; `mpileup` by
default applies its own flag/BAQ depth filters.
These pileups are a preliminary assay only,
not copy-specific phasing. The right-arm SNP
site is 5,588bp beyond the inner repeat boundary
(at gap10 5,228,450; second rotation
2,728,450) and 8,149bp before the outer
repeat boundary (gap10 5,242,187; second
rotation 2,742,187). A convincing allele call
should use ONT reads reaching across one repeat
boundary and into at least ~2kb of unique
flanking sequence with consistent map positions
and alleles. Consider direct CIGAR-based per-read
site interrogation/unique-flank anchoring with
a reproducible script if pileup is ambiguous.

## ONT pileup overwhelmingly supports original G at questionable right inverted-arm Pypolca SNP (26 Dec 2026)

The user investigated the questionable Pypolca
`G>C` at second-rotated reference
`NCPPB_2436_gap10_rerotated_2500001:2734038`
(previous gap10 ref 5,234,038) using the
**existing ONT alignment BAM**, which was mapped
against the **pre-Pypolca reference carrying G**.

- 128 alignment records intersect the position,
  of which **74 primary** after excluding
  secondary/supplementary (`samtools view -F 0x900`).
- **48** primary alignments have MAPQ>=20.
- `samtools mpileup -r SITE -f REF -Q 10 -q 0`
  emitted depth **66** and **all 66 pileup bases
  were `.`/`,`**, i.e. **G matches**, **zero C**.
- `samtools mpileup -r SITE -f REF -Q 10 -q 20`
  emitted depth **43**, again **all 43
  `.`/`,` are G**, **zero C**.
  Pileup's depth depends on its default flag,
  mapping/base quality and alignment filters;
  counts should not be equated directly
  with 74/48 primary alignment totals.
- In contrast, Illumina Pypolca FreeBayes had
  **RO=16 G, AO=81 C, mean MAPQ of G reads 7.81,
  mean MAPQ of C reads only 0.67**.
  Hence Illumina C calls are nearly all
  ambiguously mapped repeat reads.
- Strongly **favor keeping G** at this site and
  treating the Pypolca G>C as a probable
  **mis-correction caused by repeat cross-mapping**.
  Other 126 accepted Pypolca substitutions are
  not implicated by this specific conflict
  (82 A>G and 44 T>C). Do not assume all
  other changes have been independently
  confirmed simply from this test.

**Remaining qualification:** Even 43 ONT MAPQ>=20
pileup observations on a highly similar inverted
repeat may not establish copy-specific origin
unless their alignments are anchored to unique
sequence outside the relevant arm. G is
strongly favored, but verify copies by
extracting and categorizing individual long
reads that span right arm and one of its
unique flanks, inspecting per-molecule allele.

Coordinate relationships on second-rotated
candidate:
- right inverted arm: **2,728,450–2,742,187**
- queried base: **2,734,038**, ~5,588bp
  from inner edge and ~8,149bp from outer edge.
- inner unique/intervening sequence is to
  the **left**, at <=2,728,449; outer unique
  sequence is to the **right**, >=2,742,188.
  For a site-specific repeat-copy assignment,
  demand e.g. >=1kb unambiguous aligned flank
  beyond either boundary within the same
  primary alignment, then examine G/C in
  that long read. Existing ONT BAM and
  reference are suitable for this read-only test.
- **Do not modify** original/corrected FASTA yet;
  retain both recorded sequence SHA256 hashes
  and audit record until phase-aware confirmation.

Potential immediate check:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
BAM="$OUT/ont_gap10_rerotated_2500001.bam"
SITE=NCPPB_2436_gap10_rerotated_2500001:2734038-2734038
echo '=== ONT primary MAPQ>=20 at site with alignment reaching unique right-arm flank ==='
samtools view -F 0x900 -q 20 "$BAM" "$SITE" |
awk -F '\t' '
function reflen(cig, x, s, z) {
  s=0
  while (match(cig, /[0-9]+[MDN=X]/)) {
    x=substr(cig,RSTART,RLENGTH)
    s += substr(x,1,length(x)-1)+0
    cig=substr(cig,RSTART+RLENGTH)
  }
  return s
}
{left=$4; right=left+reflen($6)-1;
 if(left<=2727449 || right>=2743188) {
   print $1,$4,right,$5,$6
   n++
 }
}
END{print "flank-anchored candidates:",n+0}'
```
This awk test checks alignment span only; it
does **not** itself inspect the read's G/C base
or prove unique flanking mapping. A more
rigorous targeted script should map CIGAR
read coordinates and tally allele from
read sequence, and distinguish individual
reads by name. It is a promising lightweight
triage before any FASTA editing.

## ONT repeat flank-anchored molecules found; next CIGAR-aware allele audit (26 Dec 2026)

User ran a read-only `samtools view -F 0x900 -q 20`
site query at the disputed right-arm Pypolca
`G>C` site **2,734,038** (second-rotated gap10),
plus an AWK script checking reference alignment
extension beyond the right inverted repeat
(2,728,450–2,742,187). It identified **39
high-MAPQ (all MAPQ60) primary alignment records**
spanning the site and extending by approximately
1kb into a flanking region (original AWK thresholds
`left<=2727449 || right>=2743188`). Several
long molecules span the whole repeat and adjacent
intervening sequence, while some extend beyond
the outer right boundary. This is encouraging
for copy-specific assignment, but **the
previous AWK test did not actually read a base
from the ONT molecules**; cannot yet claim
the 39 flank-anchored reads are all G.

Added [`scripts/audit_ncppb2436_ont_flank_anchored_snp.py`](../scripts/audit_ncppb2436_ont_flank_anchored_snp.py)
in GitHub commit `9de422ae`:
- reads existing BAM using `samtools view`,
  excluding secondary and supplementary alignments
  and filtering MAPQ>=20;
- requires an alignment spanning the questioned site
  and >=1kb across either right-repeat boundary;
- calculates aligned reference position and ONT
  query base using CIGAR operations, with base quality
  filter >=10;
- deduplicates read IDs, prints each read name, flank,
  span, strand, MAPQ, baseQ, G/C allele and summary;
- does NOT remap reads or alter any FASTA/BAM;
- assumes standard reference-oriented SAM SEQ
  and one continuous alignment with suitable flanks;
  span alone isn't complete proof of unique
  anchor homology, so inspect discordant evidence.
The new script's >=1000bp flank test has at most
a **1-base threshold difference** from the
earlier AWK script, so the count could differ
very slightly from 39.

**Next command:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/audit_ncppb2436_ont_flank_anchored_snp.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_ont_flank_anchored_snp.py \
  --bam "$OUT/ont_gap10_rerotated_2500001.bam" \
  > "$OUT/ont_repeat_right_2734038_flank_anchored.tsv"
tail -22 "$OUT/ont_repeat_right_2734038_flank_anchored.tsv"
```
For display, optionally `head -10` to
show individual reads. If all high-quality
anchored observations independently support G,
create a third **reviewed** corrected FASTA by
reverting ONLY the repeat-arm Pypolca C back
to G at 2,734,038, preserving the other 126
changes (and an exact checksum/VCF/edit audit).
Never modify the first Pypolca result in place,
and verify junctions on the reviewed assembly
before final genome QC and potential NCBI update.

## Resolved copy-specific ONT SNP; prepare 126-substitution reviewed consensus (26 December 2026)

User ran `scripts/audit_ncppb2436_ont_flank_anchored_snp.py`
on the existing ONT BAM for the unpolished second-rotated
gap10 chromosome, target position **2,734,038**,
where the original reference is **G** and Pypolca
changed it to **C**.

Exact output:
```
anchor_left: 22
anchor_left/right: 7
anchor_right: 10
anchored_reads: 39
base_DEL: 1
base_G: 38
low_bq_or_no_base: 5
not_anchored: 9
pass_G: 34
```
All **39 selected primary alignments are MAPQ60**,
each aligning across the target and reaching at least
~1kb past a repeat boundary; seven span both flanks.
Among them **34 G** calls have ONT baseQ>=10,
**4 more G** calls have baseQ<10, **one** shows an
individual-read deletion, and **zero support C**.
The preceding untargeted pileup similarly gave
66/66 G (43/43 G among filtered MAPQ>=20 bases).
The apparent short-read C variant was dominated by
reads with nearly no unique mapping assignment
(mean alternate MAPQ **0.666667**; G mean MAPQ
7.8125). We now have convincing **copy-anchored**
evidence against accepting the Pypolca repeat
**G>C** substitution at this locus.

**Decision:** restore the original **G** on the
**Pypolca-corrected** sequence and retain the
other **126** substitutions (**82 A>G; 44 T>C**).
This is a justified manual curation, not an
additional automated polishing round. Preserve
all three versions and explicitly report the
repeat-site exception in provenance. Important:
the historical G base is now strongly corroborated,
rather than accepted merely because it was in the
older assembly. Do not claim this independently
confirms every other Pypolca edit.

Added
[`scripts/create_ncppb2436_reviewed_consensus.py`](../scripts/create_ncppb2436_reviewed_consensus.py)
(commit `b5472c4e`): no dependencies, accepts the
unpolished reference and first careful Pypolca FASTA,
validates their uppercase-sequence SHA256 hashes
(`7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`;
`41038493cb47dd768cf03665740436dfe78f7ee4c07a48da07a2747257c696bc`),
checks length one contig no Ns, verifies original G,
Pypolca C and exactly 127 prior differences,
writes a **new** FASTA only if the output path
does not exist, then checks there are **exactly
126 differences** (82 A>G and 44 T>C) from
the unpolished reference and prints a checksum
for the new reviewed sequence.

Next user action:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/create_ncppb2436_reviewed_consensus.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/create_ncppb2436_reviewed_consensus.py \
  --before "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --polished "$OUT/final_polishing/pypolca_careful_run1/NCPPB_2436_gap10_corrected.fasta" \
  --output "$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
```
No existing sequences overwritten; this is a
**new reviewed candidate**, not an immediately
submit-ready assembly. After creating it,
verify checksum and physical circular junction
consistency using previous ONT/Illumina evidence
or fresh short targeted checks, then whole-genome
assembly QC (checkM2/completeness/contamination,
read mapping coverage, comparison against old
deposited assembly). Decide final FASTA
orientation/header and NCBI replacement only after
all QC is documented.

## Reviewed 126-SNP NCPPB 2436 FASTA successfully generated and checksum verified (26 December 2026)

The user successfully ran `scripts/create_ncppb2436_reviewed_consensus.py`
from the latest repository revision after Python syntax compilation.

**New preferred but not yet release-QC-approved candidate:**
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta`.

Script confirmed:
- **1 contig**, **5,328,449 bp**, **0 Ns**.
- Original disputed SNP, at second-rotated coordinate **2,734,038**,
  was restored from C to **G** based on copy-anchored ONT data:
  34 G with baseQ>=10, four lower-quality G, one deletion, zero C
  among 39 MAPQ60 flank-anchored molecules.
- Pypolca modifications retained: **126 substitutions**, comprising
  **82 A>G** and **44 T>C**.
- Input unpolished uppercase-sequence SHA256:
  `7247349855ac5ebce5e58a07af4137cca07ec9e823f21c3e21a4f9c5f4b4caa5`.
- Pypolca initial 127-SNP output uppercase-sequence SHA256:
  `41038493cb47dd768cf03665740436dfe78f7ee4c07a48da07a2747257c696bc`.
- **Reviewed 126-SNP uppercase-sequence SHA256:
  `05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`**.
- No overwrite of either original input or the original Pypolca output.
  The script's checksum preconditions explicitly rule out silent
  use of another reference or a differently polished sequence.
- The earlier exact comparison showed that **neither the repaired
  10bp join nor the original FASTA end/start join had any Pypolca
  edits within 2kb**, so both local junction sequences are unchanged
  by the 126 retained substitutions. Existing independently generated
  ONT/Illumina support for both junctions remains applicable to those
  exact sequences. Whole-genome QC still pending.

**Scientific status:** The reviewed FASTA is the preferred
non-final candidate. Do **not** report Pypolca `--no_polish` QV100 as
a measured post-polish QV or make the NCBI replacement yet.

**Next QC steps:**
1. Independently calculate whole-genome composition/length/record
   count, check exact 10bp and both adjacency sequences if needed,
   and ensure checksum from reviewed FASTA remains stable.
2. CheckM2 completeness/contamination in available
   `checkm2-validated` environment; record version, model/database
   path and output, with reference caveats appropriate to Xanthomonas.
3. Read mapping QC to the **reviewed** FASTA
   (coverage, mapping quality, ambiguous inverted repeats,
   structural read support, verify circular junctions).
   Note: exact local junction sequence is unchanged by polishing,
   therefore existing junction support transfers, but coordinate
   integrity should still be confirmed.
4. Compare reviewed assembly length and genomic structure against
   original Medaka2/Pypolca assemblies and available annotation,
   assess consistency with expected genome content and type-strain
   taxonomy, decide final reference orientation and header.
5. Only then plan NCBI assembly replacement,
   documenting accession/version, sequence checksum,
   structural correction and polishing differences.

**Immediate simple QC environment check (non-destructive):**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate checkm2-validated
command -v checkm2
checkm2 --version
checkm2 predict --help | head -80
```
If CheckM2 database configuration is unclear, inspect
`checkm2 database --help` before launching any analysis.
Keep checked result tables in a new, clearly named
`final_qc/` directory below local report path and never
put raw BAM/FASTQ/assemblies into GitHub.

## CheckM2 v1.1.0 environment confirmed for final reviewed assembly QC (26 Dec 2026)

User verified:
- Env `conda activate checkm2-validated`.
- Executable `/data/djs217/miniconda3/envs/checkm2-validated/bin/checkm2`.
- Version **1.1.0**.
- `checkm2 predict --help` confirms
  `--input` may be a list of MAG/assembly files or
  a folder, `--output-directory` required,
  `--threads`, `--database_path` available,
  and database discovery via configured internal
  CheckM2 path or `CHECKM2DB`.
  Default extension `.fna` is documented for
  directories; direct single FASTA path can
  be provided, even though our reviewed file ends
  with `.fasta`.
- Do **not** use `--force` on QC output,
  `--resume` unless justified, or
  `--remove_intermediates` by default.

Proposed next commands (confirm DB config first):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate checkm2-validated
checkm2 database --help
checkm2 database --current
printf 'CHECKM2DB=%s\n' "${CHECKM2DB:-<unset>}"
```
If `--current` isn't a supported option,
inspect `checkm2 database --help` and use
the documented introspection command. An
installed executable alone does not confirm
that the CheckM2 database is usable.

When database path validated, run on the
**reviewed** 126-SNP sequence (never unpolished or
127-SNP provisional sequence) with 8 threads
and a new distinct output directory, then record
CheckM2 v1.1.0, database identity, completeness,
contamination, gene predictions, selected model,
and output QC files.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate checkm2-validated
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
QC="$OUT/final_qc/checkm2_reviewed_126subs"
test -s "$REF" || { echo "Missing FASTA $REF"; exit 1; }
if [ -e "$QC" ]; then
  echo "Refusing to overwrite $QC"
else
  checkm2 predict --input "$REF" --output-directory "$QC" --threads 8
fi
```
The output file is commonly named
`quality_report.tsv`; locate it by
`find "$QC" -maxdepth 2 -type f` if
CheckM2 creates a different structure.
CheckM2 assesses completeness and contamination
of assembled bacterial genomes; it **does not
validate chromosome circularity, repeat
copy accuracy, or single-base polishing**,
which require the independent read support and
other finishing QC already documented.

## Reviewed 126-SNP chromosome passes CheckM2 v1.1.0 QC (26 Dec 2026)

User executed `checkm2 predict` successfully in conda
environment `checkm2-validated` on the **reviewed** sequence
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta`
(uppercase sequence SHA256:
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`).

Command:
```bash
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
QC="$OUT/final_qc/checkm2_reviewed_126subs"
checkm2 predict --input "$REF" --output-directory "$QC" --threads 8
```
CheckM2 reports successful completion, DIAMOND
annotation, ML predictions; one genome analyzed
using **CheckM2 v1.1.0** and eight threads.
`CHECKM2DB` was **unset**, but the configured
internal DB was evidently found and used.
To document provenance, next capture its exact
location via `checkm2 database --current`;
no need to redownload.

From `$QC/quality_report.tsv`:
| Metric | Value |
|---|---|
| Name | NCPPB_2436_gap10_reviewed_126subs |
| Completeness | **100.0%** |
| Contamination | **0.03%** |
| Completeness model used | **Neural Network (Specific Model)** |
| Translation table | 11 |
| Coding density | **0.854** |
| Contig N50 | **5,328,449 bp** |
| Average gene length | **338.74097191261706** (reported by CheckM2) |
| Genome size | **5,328,449 bp** |
| GC content | **0.65** |
| Total coding sequences | **4,486** |
| Total contigs | **1** |
| Maximum contig length | **5,328,449 bp** |
| Additional notes | None |

The pasted TSV header displayed as
`GC_ContentTotal_Coding_Sequences` without
visible delimiter due to formatting, but its
values clearly correspond to GC content
0.65 and 4,486 total CDS.

**Interpretation:** Excellent CheckM2 estimated
completeness and low contamination support a
near-complete high-quality bacterial assembly.
These estimates **do not** independently verify
circular topology, joined-region support or
copy-specific SNPs; previously documented ONT
and Illumina evidence addresses those points.
Avoid stating that the 0.03% estimate proves
literal contamination or that 100.0% means
error-free sequence. Do not finalize accession
replacement solely on CheckM2 output.

**Next actions:**
- `checkm2 database --current` (database provenance).
- Run focused structural/read-coverage QC on the
  **reviewed 126-SNP FASTA**, including genome-wide
  ONT/Illumina mapping statistics, coverage distribution,
  and copy-repeat/junction neighborhoods. The 126 SNPs
  retained did not alter either validated junction or
  its 2kb flanks, so earlier junction evidence applies
  to the same sequence locally, but document final
  coordinates and preferably independent mapping
  statistics to final FASTA.
- Compare the reviewed candidate against historical
  original Medaka2/Pypolca genome(s), confirm exact
  deletion/10bp reconstruction and chromosome
  orientation, and consider annotation consistency.
- Decide final release/header/origin convention, then
  proceed with NCBI update only after all QC and
  accession/submission status are verified.

## Genome-wide ONT/Illumina coverage and CheckM2 database provenance (26 Dec 2026)

The user ran `samtools coverage` on the **existing BAMs mapped
to the *pre-polishing* second-rotated gap10 reference**
(length 5,328,449 bp), not to the final reviewed
126-substitution FASTA. Results:

| Metric | ONT | Illumina |
|---|---:|---:|
| BAM | `ont_gap10_rerotated_2500001.bam` | `illumina_gap10_rerotated_2500001.bam` |
| `numreads` | 48,804 | 10,963,449 |
| `covbases` | **5,328,449** | **5,328,443** |
| `coverage` | **100%** | **99.9999%** |
| `meandepth` | **89.8339x** | **284.151x** |
| `meanbaseq` | 43.9 | 40.3 |
| `meanmapq` | 59.8 | 55.4 |

Thus **all** positions were covered by ONT; Illumina
has **only six zero-coverage reference bases**
under `samtools coverage` defaults. Locate these six
positions rather than treating the global mean as
proof of uniformity. These BAMs have the same length
and coordinate orientation as reviewed consensus;
all 126 retained polishing edits are substitutions,
so positions are transferable. But mapping-to-reviewed
alignment statistics would require remapping.

User also confirmed `checkm2 database --current`
in `checkm2-validated`:

`/data/djs217/databases/CheckM2_database/uniref100.KO.1.dmnd`

CheckM2 v1.1.0, 8 threads, 100.0%
completeness, 0.03% contamination, reviewed
5,328,449bp genome, one contig, 0 Ns,
sequence SHA256:
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.

**Next targeted, lightweight task**: identify the
six Illumina uncovered base coordinates with
`samtools depth -aa` and inspect ONT pileup
at those coordinates. Note the `samtools
coverage` default definition and `samtools
depth` may differ for some anomalous CIGAR/flag
cases; verify results and provide local
sequence/coverage context. Commands:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
ILL="$OUT/illumina_gap10_rerotated_2500001.bam"
ONT="$OUT/ont_gap10_rerotated_2500001.bam"
ZERO="$OUT/final_qc/illumina_zero_depth_positions.tsv"
mkdir -p "$OUT/final_qc"
samtools depth -aa "$ILL" |
  awk '$3==0 {print $1 "\t" $2 "\t" $3}' > "$ZERO"
echo "Illumina zero-depth sites:"; cat "$ZERO"
echo "Count:"; wc -l < "$ZERO"
while IFS=$'\t' read -r chr pos depth; do
    echo "=== $chr:$pos ONT/Illumina depth ==="
    samtools depth -aa -r "$chr:$pos-$pos" "$ONT" "$ILL"
done < "$ZERO"
```
These are prepolish mapping depths, not a base-resolved
read-backed validation of the final consensus;
CheckM2 likewise does not validate circularity or
near-identical inverted repeat copy identity.
Do not submit NCBI replacement until final
assembly provenance, structural QC and orientation
are documented.

## Illumina zero-depth positions are all within the right inverted-repeat arm (26 December 2026)

User inspected `samtools depth -aa` for
`illumina_gap10_rerotated_2500001.bam`, the
pre-Pypolca re-rotated gap10 reference.
**Exactly six bases have zero Illumina depth**,
and they all lie in the **right inverted
repeat** (second-rotated ref positions
2,728,450–2,742,187), rather than being
dispersed across the chromosome:

| Second-rotated position | Illumina depth | ONT depth |
|---:|---:|---:|
| 2,729,087 | 0 | 78 |
| 2,731,814 | 0 | 70 |
| 2,731,815 | 0 | 70 |
| 2,731,816 | 0 | 70 |
| 2,732,253 | 0 | 77 |
| 2,732,254 | 0 | 77 |

The ONT depths are from
`samtools depth -aa -r chr:pos-pos` on the
existing ONT BAM; these values correspond to
the **pre-polishing** reference. The gap is
in Illumina *mapped reference-base coverage*,
not necessarily a lack of raw Illumina reads:
multi-mapping, short-read alignments with
deletions/soft-clipping, and the per-tool
coverage definitions need to be distinguished.
The closely related repeat-copy issue was
already identified at 2,734,038, where
copy-anchored ONT strongly favors G rather
than the low-MAPQ Illumina-supported C call.

**Interpretation:** ONT covers every base
(including all six sites at 70–78x) and Illumina
covers all other ~5.33 million reference bases.
The six zero-depth positions being restricted
to a near-identical inverted repeat is
compatible with ambiguous alignment, but
not yet proof of its specific cause; nor
does ONT *depth* alone prove the exact sequence
at these six positions.

**Next: targeted read-only base-level pileup.**
Use `samtools mpileup -f` on the original
re-rotated reference, ideally at each of the
six positions and with both `-q 0` and
`-q 20` to test unique ONT support.
Record mapping/base quality thresholds and
look for reference matches `.,`,
nonreference nucleotides, and indel
patterns. Keep output small by querying the
six specific positions separately.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta"
ONT="$OUT/ont_gap10_rerotated_2500001.bam"
ILL="$OUT/illumina_gap10_rerotated_2500001.bam"
ZERO="$OUT/final_qc/illumina_zero_depth_positions.tsv"
while IFS=$'\t' read -r chrom pos zero; do
    echo "=== Site $pos: ONT MAPQ>=20, baseQ>=10 ==="
    samtools mpileup -r "$chrom:$pos-$pos" -f "$REF" \
       -Q 10 -q 20 "$ONT"
    echo "=== Illumina all mapping qualities, baseQ>=0 ==="
    samtools mpileup -r "$chrom:$pos-$pos" -f "$REF" \
       -Q 0 -q 0 "$ILL"
done < "$ZERO"
```
This will distinguish strong ONT base agreement
from site-specific indel/low-quality behaviour;
a zero-depth Illumina mpileup does not
necessarily mean no reads overlapped the region
if CIGAR deletions or filtering are involved.
Before NCBI release, maintain clear provenance
for the reviewed 126-SNP FASTA (SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`)
and complete remaining structural/annotation/
assembly replacement checks.

## IMPORTANT: high-MAPQ ONT mismatches at 3/6 Illumina-zero-depth repeat positions (26 Dec 2026)

User ran `samtools mpileup` on all six Illumina
zero-depth positions using ONT BAM aligned to
the **pre-polishing** second-rotated gap10 reference,
`-Q 10 -q 20 -f REF`. Illumina BAM pileups
(`-Q 0 -q 0`) emitted **no records at any of
the six**.

| position | reference | ONT mpileup depth | ONT pattern |
|---:|:---:|---:|---|
| 2,729,087 | T | 51 | **predominantly C**, a minority T/reference matches, other bases and a `-2ga` deletion |
| 2,731,814 | G | 41 | **reference-matching G** |
| 2,731,815 | T | 44 | **reference-matching T** |
| 2,731,816 | T | 42 | **predominantly C**, minority T/reference, some G/A |
| 2,732,253 | T | 44 | **reference-matching T** |
| 2,732,254 | T | 43 | **predominantly C**, minority T/reference, occasional G and `+1c` insertion |

**Interpretation:** There is genuine consensus uncertainty
at **three positions (2,729,087, 2,731,816,
2,732,254)**. High-MAPQ ONT mismatches cannot
be dismissed solely as low-quality Illumina
mapping; nor can ONT majority C automatically
override T because these sites are inside a
13.7kb inverted repeat and may involve local
indel/homopolymer alignment artifacts and
repeat-copy ambiguity. The sites are distinct
from the earlier resolved copy-supported
`G` at 2,734,038. They occur on the unchanged
reviewed 126-SNP FASTA because none of those
six positions received a Pypolca change.
Illumina mapping showed zero coverage there;
absence of mapped bases does not establish
raw short-read absence.

**Status: hold on final NCBI assembly release**
until allele/phasing/sequence contexts for the
three sites are reviewed. Preserve existing
reviewed FASTA with checksum
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`
and don't silently change these bases.

**Immediate lightweight, non-destructive next test**:
inspect each 31–41bp local reference sequence
and raw ONT pileup in +/-10bp context, examining
indel events and consecutive mismatch patterns
for a plausible 1bp alignment shift. Also inspect
corresponding positions in opposite inverted arm
via reverse-complement alignment before deciding
copy-specific bases. The exact origin of the
Illumina 0-depth segments should be inspected
using local short-read alignment CIGARs.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta"
ONT="$OUT/ont_gap10_rerotated_2500001.bam"
ILL="$OUT/illumina_gap10_rerotated_2500001.bam"
CHR=NCPPB_2436_gap10_rerotated_2500001
for pos in 2729087 2731816 2732254; do
  start=$((pos-12)); end=$((pos+12))
  echo "=== Site $pos: reference ±12 bp ==="
  samtools faidx "$REF" "$CHR:$start-$end"
  echo "=== ONT local pileup (first 25 columns) ==="
  samtools mpileup -r "$CHR:$start-$end" -f "$REF" \
    -Q 10 -q 20 "$ONT" |
    cut -f1-5
  echo "=== Illumina read alignments crossing nearby neighborhood ==="
  samtools view -c "$ILL" "$CHR:$start-$end"
done
```
These are local diagnostics, not yet a complete
copy-anchored haplotype assay. If discrepancies
persist, extend the existing
`scripts/audit_ncppb2436_ont_flank_anchored_snp.py`
for multi-position base/indel calls anchored
by unique flanks (with both repeat copies as
controls), and compare 31-mers and mapping
of Illumina raw reads. Finally repeat
reviewed-candidate integrity checks after any
justified manual correction, then resume
final assembly QC.

## Recurrent ONT discrepancy motif at three repeat positions (26 December 2026)

The user expanded `samtools mpileup -Q 10 -q 20`
to +/-12bp on each of the three sites in the
right inverted-repeat arm with ONT-majority C
but reference T. This reveals a striking **shared
sequence context, not three isolated calls**:

| Site | Reference motif (site at 2nd T) | Predominant ONT alignment |
|---:|---|---|
| 2,729,087 | TTGAC | TCAAC |
| 2,731,816 | TTGAC | TCAAC |
| 2,732,254 | TTGAC | TCAAC |

At **all three**, reference T is frequently
aligned as ONT **C** and the immediately adjacent
reference G as ONT **A**, while most flanking
bases match. Examples:
- 2,729,087 T has many C observations; 2,729,088 G has many A.
- 2,731,816 T has many C; 2,731,817 G has a subset of A.
- 2,732,254 T has many C; 2,732,255 G has many A.
- Corresponding +/-12bp reference windows:
  `TCAGATCCCAGTTGACAGTGTCCCG`,
  `CGCCCCACTGGTTGACTGCGCGAAA`,
  `CCCGGGTCGGGTTGACAAAGCCGTG`.

This correlated `TTGA -> TCAA` substitution pattern
at repeated contexts suggests **systematic ONT
sequence-context/basecalling or alignment errors**,
or alternatively true repeated sequence divergence
between highly similar arms. We must not assume
which without orthogonal evidence; **do not change
these sites** based on ONT pileup majorities alone.

Despite **zero Illumina aligned-base depth** at
all six previously listed coordinates, there
are nearby Illumina alignment records:
- **30** overlapping 2,729,075–2,729,099,
- **18** overlapping 2,731,804–2,731,828,
- **17** overlapping 2,732,242–2,732,266.
This may reflect CIGAR deletions/soft clipping,
multi-mapping, or other short-read alignment
behaviour. The specific reason has not yet
been established. The reference is the
pre-polishing chromosome; these three motifs
were untouched by the 126 retained SNPs.

**Next diagnostic:** inspect Illumina alignment
CIGARs and flags around all three motifs, first
without remapping or changing the candidate:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
ILL="$OUT/illumina_gap10_rerotated_2500001.bam"
CHR=NCPPB_2436_gap10_rerotated_2500001
for pos in 2729087 2731816 2732254; do
  echo "=== $pos Illumina alignment flags/MAPQ/CIGARs (within +/-12bp) ==="
  samtools view "$ILL" "$CHR:$((pos-12))-$((pos+12))" |
    awk -F '\t' 'BEGIN{OFS="\t"} {print $1,$2,$4,$5,$6}' |
    head -45
done
```
Be alert that `samtools view` reports
alignments *overlapping the +/-12bp interval*,
which may not themselves span the exact site,
and to the difference between genomic zero
depth in `samtools depth` and raw read overlap.
The three recurrent ONT motifs may be systematic
sequencing errors even with high MAPQ, because
MAPQ is placement confidence not nucleotide
accuracy. Pursue a CIGAR-aware per-molecule
allele comparison or opposite-repeat arm
control if Illumina CIGARs remain ambiguous.

Reviewed preferred candidate remains
`NCPPB_2436_gap10_reviewed_126subs.fasta`
sequence SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`;
**QC still open**, do not replace NCBI
record until this repeat-consensus ambiguity
and final genome provenance are resolved.

## Illumina CIGARs explain zero-depth motif gaps; all local mappings are MAPQ 0 (26 Dec 2026)

User inspected `samtools view` ±12bp windows
for the three T>C ONT-dominant
`TTGA` sites in the right inverted repeat
of the unpolished second-rotated gap10 chromosome.
Results:
- At **2,729,087**, most adjacent Illumina
  alignments terminate by ~**2,729,075**
  or begin at **2,729,088** (the nearest
  read starts one base after queried site).
- At **2,731,816**, adjacent Illumina
  alignments terminate by ~**2,731,812**
  or begin **2,731,817**.
- At **2,732,254**, adjacent Illumina
  alignments terminate by **2,732,252**
  or begin **2,732,255**.
- **All displayed Illumina alignments have MAPQ 0.**
  Predominant CIGARs are `150M` and truncated
  `M` segments, with some clipping;
  no displayed read spans a queried zero-depth
  base via a deletion operation.
- This directly explains the `samtools depth -aa`
  zero coverage at the affected bases: mapped
  short reads preferentially end before or start
  after these short, repeated contexts. Do not
  mistake nearby `samtools view` overlapping
  interval counts (30, 18, 17) as site-specific
  aligned-base depth.
- MAPQ 0 reflects *placement ambiguity*, not
  necessarily low sequencing quality; an
  unambiguous nucleotide inference from these
  alignments alone is impossible.

The same **reference TTGA / ONT-majority TCAA**
pattern occurs at 2,729,087, 2,731,816 and
2,732,254. It is still unresolved whether
the true copy-specific motif is TTGA or TCAA.
High ONT MAPQ indicates long-range alignment
placement but does not rule out ONT
sequence-context/basecalling errors.
**Do not change the three sites or the
reviewed 126-substitution FASTA yet**.

**Suggested next targeted, orthogonal check**:
inspect the **raw Illumina reads** without relying
on MAPQ0 BWA alignments, using exact 31–41bp
reference and alternative k-mers for all three
motifs, then compare corresponding k-mers
from the *opposite inverted-repeat arm*.
Both k-mer prevalence and positional repeat
copy specificity matter: abundant reads
for a short motif may derive exclusively from
the opposite near-identical arm. Use a
unique-flank-spanning read if possible;
otherwise report unresolved rather than
force-editing. The existing `scripts/`
contains `audit_ncppb2436_unaligned_fragments.py`
for k-mer counting patterns; adapt/reuse
rather than launching more whole-read mapping.

Also compare the corresponding repeat-copy
reference sequences and ONT flank-anchored
alleles at each of the three sites, using
CIGAR-aware `scripts/audit_ncppb2436_ont_flank_anchored_snp.py`
with user-supplied `--pos`; it can already
distinguish both arms for positions within the
right-arm interval. If 31mer variant support
is repetitive/uninformative, note this
explicitly rather than inferring three edits.

Until then, candidate remains
`NCPPB_2436_gap10_reviewed_126subs.fasta`,
5,328,449bp, SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.

## Copy-anchored ONT results at recurrent TTGA motif sites: MIXED alleles (26 Dec 2026)

The user ran the existing `scripts/audit_ncppb2436_ont_flank_anchored_snp.py`
on the ONT BAM aligned to the **pre-polish** second-rotated gap10 reference
at right inverted-repeat positions 2,729,087, 2,731,816, and 2,732,254.
Default filters: MAPQ>=20, >=1kb aligned extension beyond at least one
right-repeat boundary, nucleotide baseQ>=10.
Exact summarized results:

| Site (ref T) | Anchored reads | Anchor left | Left/right | Right | base T (all) | base C (all) | pass T (BQ>=10) | pass C | Other pass | low BQ/no base | Not anchored |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| 2,729,087 | 59 | 48 | 7 | 4 | 23 | 33 | **13** | **27** | A=1 | 18 | 10 |
| 2,731,816 | 42 | 29 | 7 | 6 | 20 | 17 | **15** | **17** | G=2, A=1 | 7 | 8 |
| 2,732,254 | 44 | 29 | 7 | 8 | 23 | 18 | **18** | **17** | G=1 | 8 | 8 |

Interpretation:
- **NOT** unanimous C, unlike the original G allele at disputed Pypolca repeat SNP
  2,734,038 (34 passing G, 0 C in 39 flank-anchored alignments).
- At 2,729,087, C exceeds T (27 vs 13); at 2,731,816 and 2,732,254
  T/C are approximately balanced. No clear defensible consensus replacement
  from these independent single-site summaries alone.
- Need investigate **per-read joint bases** at each `TTGA` motif's
  second T and following G, asking whether `TCAA` is a coherent paired
  variant rather than an ONT context/indel alignment artefact.
- Stratify by **left/right/both** anchored molecules, base quality,
  read direction and unique-flank extent, and compare the analogous
  motifs in the opposite inverted repeat. The single-site script's
  anchoring rule uses alignment extent and does not independently verify
  unique flank alignment by local sequence identity. Repeat-associated
  MAPQ60 can coexist with ONT context-dependent base errors.
- Raw Illumina BAM shows MAPQ0 short-read placement and no aligned-base
  depth at the six positions; nearby alignments do not establish the
  nucleotide. Avoid inferring lack of raw data.
- **No FASTA change is currently justified.** Keep preferred reviewed
  126-SNP chromosome exactly as constructed, 5,328,449bp,
  uppercase-sequence SHA256
  `05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
  Do not submit a replacement until this repeat-motif consensus
  ambiguity is adequately addressed or transparently bounded.

Near-term practical command to examine joint-motif and anchoring effects:
write/reuse a CIGAR-aware, read-only parser of the same BAM to report
per-ONT-read 4bp reference-placed haplotype, quality,
strand and left/right/both anchoring at each of the three motif sites.
We need an exact per-read breakdown rather than further aggregate pileups.

### Reproducible joint ONT motif audit script added (26 Dec 2026)

Added [`scripts/audit_ncppb2436_ont_motif_haplotypes.py`](../scripts/audit_ncppb2436_ont_motif_haplotypes.py)
(commit `770309cd`). This imports the existing
CIGAR-aware per-site helper and uses `samtools view`
on each reference motif to examine the **same
flank-anchored ONT molecule at adjacent T/G sites**.
It records the reference-aligned four-base
haplotype and base qualities, groups left-only,
right-only, and both-flank anchors, and summarizes
high-quality variable-site pairs:
`TG` supports reference `TTGA`;
`CA` supports alternative `TCAA`.
Other combinations/low-quality/deletion calls
are kept separate. The input BAM is read-only;
TSV output must not exist yet.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/audit_ncppb2436_ont_motif_haplotypes.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_ncppb2436_ont_motif_haplotypes.py \
  --bam "$OUT/ont_gap10_rerotated_2500001.bam" \
  --out "$OUT/final_qc/ont_three_TTGA_motif_haplotypes.tsv"
```

This is more informative than another single-site
pileup, but even a strongly coupled `CA` motif
could represent a reproducible ONT sequence-context
error, so must be compared with raw Illumina
k-mers and/or opposite repeat arm before applying
sequence changes. Preserve reviewed FASTA unchanged.

## ONT per-molecule 4bp motif haplotypes: reference TG often exceeds CA; mixed CG prevalent (26 Dec 2026)

The user ran
`scripts/audit_ncppb2436_ont_motif_haplotypes.py`
successfully against the existing ONT BAM,
producing the local per-read table
`final_qc/ont_three_TTGA_motif_haplotypes.tsv`
in `trial_junction_2026_12_25`.

The script identifies the reference `TTGA` as
the variable-position pair `TG`, the hypothesized
`TCAA` as `CA`, and also scores mixed pairs
(e.g. `CG`) with baseQ>=10 at *both* variable sites.
Mappings are primary, MAPQ>=20, and the same
molecule aligns at least 1kb into one or both
flanks of the **right inverted repeat**.

| reference site | `TG` (reference) | `CA` (proposed alternative) | `CG` (mixed) | other high-quality | uncallable | anchored total |
|---:|---:|---:|---:|---:|---:|---:|
| 2,729,087 | **11** | 6 | **16** | AG 1, CT 1, TC 1, TT 1 | 22 | 59 |
| 2,731,816 | **15** | 3 | **14** | AG 1, GA 1, GG 1 | 7 | 42 |
| 2,732,254 | **17** | 9 | **7** | GA 1, TC 1 | 9 | 44 |

Anchoring groups from user's output:
- 2,729,087: left 48, both 7, right 4;
- 2,731,816: left 29, both 7, right 6;
- 2,732,254: left 29, both 7, right 8.
The `CG` pairs are largely on left-anchored
molecules; the right-anchored sample size is small.
`TG` exceeds `CA` at all three positions,
and `CG` is especially abundant at the first two,
so the ONT data **do not provide a coherent
copy-specific replacement `TTGA -> TCAA`**.
This pattern is compatible with systematic
ONT context/alignment errors, but its cause
is not established, and the presence of
some `CA` reads does not prove a genuine
alternative in this copy. Avoid characterizing
this as three confirmed consensus errors.

**Current decision:** retain all three reference
`TTGA` motifs without changes; the preferred
candidate remains the reviewed, 126-SNP,
5,328,449bp, single-contig, no-N FASTA,
sequence SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
CheckM2 v1.1.0: 100.0% estimated completeness,
0.03% contamination; ONT reference coverage 100%,
Illumina 99.9999% and zero-depth bases restricted
to the right inverted repeat. Previously validated
join-region read support remains applicable.

**Most informative orthogonal follow-up**:
inspect exact high-quality 21/31-mer support
for the `TTGA`, `TCGA` (mixed `CG`),
`TCAA`, and `TTAA` haplotypes using **original
fastp Illumina reads** (not MAPQ0 short-read
alignments), within each motif's flanking
sequence. Both strands must be counted,
with reverse complement canonicalization
and clear warning that shared k-mers in
near-identical repeat copies cannot
distinguish the two copies. Compare patterns
with corresponding opposite-arm motifs if
possible. Keep the candidate unchanged unless
orthogonal evidence compellingly supports a
copy-specific correction.

If raw read k-mers are not copy-specific,
record the uncertainty and move to final
provenance/release decision rather than
endlessly repeating pileups; a single
remaining repeat-associated uncertain motif
need not invalidate the genome's well-supported
structure. Do not claim demonstrated base-perfect
accuracy in these repeat contexts.

### Raw Illumina motif k-mer check now scripted (26 Dec 2026)

Added [`scripts/count_ncppb2436_repeat_motif_illumina_kmers.py`](../scripts/count_ncppb2436_repeat_motif_illumina_kmers.py),
commit `2d90cad0`. This independently searches **both
fastp Illumina FASTQ.gz mates**, rather than the MAPQ0
BWA alignments, for exact reference-centred 31mers
encoding the variable pairs: `TG` (ref `TTGA`),
`CG` (ONT frequent mixed pair), `CA`
(proposed alternative `TCAA`), and `TA`.
Each is queried on **both strands**, across each of
the three original re-rotated gap10 loci.
The script also reports **full-chromosome
exact k-mer copy counts across both strands**:
read support to k-mers found multiple times
is not attributable uniquely to a repeat arm.
It writes a local TSV and refuses overwrite.
Read-record counts are not independent DNA
molecules, and absent k-mers may reflect SNPs
or nearby read mismatch; they are evidence,
not a proof of exact local assembly state.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/count_ncppb2436_repeat_motif_illumina_kmers.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
READS=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
python3 scripts/count_ncppb2436_repeat_motif_illumina_kmers.py \
  --fasta "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --reads1 "$READS/NCPPB_2436_1.fastq.gz" \
  --reads2 "$READS/NCPPB_2436_2.fastq.gz" \
  --output "$OUT/final_qc/illumina_TTGA_motif_k31.tsv"
```

The reference has the same sequence at these
three loci as the reviewed 126-SNP candidate;
we are using the prepolished reference to match
the earlier exact coordinate provenance.
Interpret alongside ONT motif haplotypes,
not in isolation. Do not edit reviewed FASTA
unless sequence-context and repeat-copy-specific
evidence materially justify it.

## Raw Illumina 31-mer audit: no reads matching reference TG motifs, abundant non-copy-specific CG (26 Dec 2026)

User successfully ran
`scripts/count_ncppb2436_repeat_motif_illumina_kmers.py`
against fastp reads at
`ncppb-dec-26/hybracter-hybrid/processing/qc/fastp/NCPPB_2436_{1,2}.fastq.gz`
(5,467,969 read records each mate, 10,935,938 total)
with the pre-Pypolca rerotated gap10 chromosome
as `--fasta`. The source and reviewed 126-SNP
chromosome have the same bases at these three
motif sites.

The script interrogates both strands for the **exact
reference-centred 31-mer** containing adjacent
variable bases `TG` (reference `TTGA`),
`CG` (frequent mixed ONT alignment),
`CA` (proposed `TCAA`) or `TA`.
It reports existing occurrences of each exact
31-mer in the complete reference assembly.

| site | `TG`: genome / Illumina records | `CG`: genome / Illumina records | `CA`: genome / reads | `TA`: genome / reads |
|---:|---:|---:|---:|---:|
| 2,729,087 | **1 / 0** | **4 / 1197** | 0 / 0 | 0 / 0 |
| 2,731,816 | **1 / 0** | **3 / 832** | 0 / 0 | 0 / 0 |
| 2,732,254 | **2 / 0** | **2 / 879** | 0 / 0 | 0 / 0 |

Local output:
`trial_junction_2026_12_25/final_qc/illumina_TTGA_motif_k31.tsv`.

**Critical nuance:** zero Illumina reads carrying
three *exact* reference-centred TG 31-mers
is new, concerning, orthogonal evidence.
But each alternative `CG` 31-mer **already
occurs 2–4 times elsewhere in this genome**:
its 832–1197 Illumina supporting records
could be entirely derived from other copies,
with NO direct allele evidence at the
investigated right-arm site. Similarly,
all `CA` and `TA` motifs have zero
read records and zero genome occurrences;
the data presently favour CG **somewhere** in
the family of near-identical repeats, not
unambiguously a TG->CG substitution in this copy.
ONT motif haplotypes remained mixed TG/CG/CA
even when aligned through unique repeat flanks,
and ONT basecalling context errors remain possible.

**Revised status:** Rather than treating
these three motifs as minor safely dismissed
ONT artefacts, mark them **unresolved
copy-specific sequence disagreements**.
Keep the checksum-verified reviewed 126-SNP
FASTA untouched; no additional edits justified yet.
Do not call the chromosome base-perfect or
submit an NCBI replacement before documenting
an appropriately bounded resolution.

**Next discriminating diagnostic:** rerun the
same raw Illumina k-mer tool using `--k 71`
(longer, more copy-specific flanks); this avoids
repeated read mapping and reports new reference
genome copy counts. Run once, compare **whether
the TG/CG exact 71-mers have unique genomic
occurrences** and whether any Illumina reads
match. Given 150bp short reads, 71bp exact
matches are feasible, but read errors,
flanking variants and extreme repeat identity
can still prevent copy assignment.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
READS=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
python3 scripts/count_ncppb2436_repeat_motif_illumina_kmers.py \
  --k 71 \
  --fasta "$OUT/NCPPB_2436_gap10_rerotated_2500001.fasta" \
  --reads1 "$READS/NCPPB_2436_1.fastq.gz" \
  --reads2 "$READS/NCPPB_2436_2.fastq.gz" \
  --output "$OUT/final_qc/illumina_TTGA_motif_k71.tsv"
```
The original k-mer script's last printed help
line currently says "31mer" even when
`--k` is changed; count method and TSV
values use the actual supplied k length.

Potential next actions if k=71 also repeats:
check `--k 101`, compare opposite-arm
reference motif positions and copy-specific
flank-anchored ONT locally re-aligned motifs,
then decide whether remaining uncertainty
is technically resolvable with available data.

## Raw Illumina 71-mer assay: no unique discrimination of the three right-arm motif sites (26 Dec 2026)

User reran the existing read-only k-mer script on the same
**5,467,969 fastp read records per Illumina mate**, but
using `--k 71`, producing local
`final_qc/illumina_TTGA_motif_k71.tsv`.
The script's closing message still prints the word
"31mer" (hard-coded explanatory wording); actual
variant construction and matching used the requested
**71bp**. Results:

| site | reference `TG` exact 71mer: genome copies / read records | mixed `CG`: genome copies / read records | `CA` | `TA` |
|---:|---:|---:|---:|---:|
| 2,729,087 | **1 / 0** | **4 / 798** | 0 / 0 | 0 / 0 |
| 2,731,816 | **1 / 0** | **3 / 527** | 0 / 0 | 0 / 0 |
| 2,732,254 | **2 / 0** | **2 / 564** | 0 / 0 | 0 / 0 |

Thus all three reference `TG` exact 71mers
are absent in these raw Illumina reads, while
the `CG` versions remain abundant but **not
copy-specific** (2–4 occurrences in original
chromosome sequence). These reads may derive
wholly from other repeat copies; the genome-copy
figures reflect occurrences in the unmodified
reference, not unique evidence at the sites.
The lower read numbers compared with 31bp are
expected for longer exact string matching and
do not indicate loss of locus coverage.

**Status:** The data cannot justify a `TG->CG`
or `TG->CA` change at the three queried
right-arm positions. ONT flank-anchored reads
are mixed, and no short-read variant has been
assigned unambiguously to the relevant copy.
Retain the curated 126-substitution FASTA
and checksum exactly as they stand:
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
Document this as residual copy-specific
uncertainty in a highly repetitive region, not
a known sequence error. Do not describe this
as completely resolved at nucleotide level.

**Decision point / possible bounded last test:** a
single `--k 121` scan (with 150bp Illumina reads)
can check whether a wider flank provides a unique
variant k-mer. If `CG` remains multi-copy at 121bp,
do not automatically repeat still larger k-mer tests
or indefinitely chase inconclusive evidence.
Instead locate copy-specific markers in the
repeats or consider targeted long-read
re-basecalling/high-accuracy sequencing if
base-perfect resolution is essential.
Independent closing tasks: final reviewed
reference structural/coverage validation,
record chromosome circularity assessment,
sequence header/rotation and NCBI submission
provenance.

## Bounded final raw Illumina k-mer experiment (k=121): repeat ambiguity remains (26 Dec 2026)

The user ran `scripts/count_ncppb2436_repeat_motif_illumina_kmers.py --k 121` successfully on the same pair of fastp files (5,467,969 reads per mate), against the pre-Pypolca second-rotated reference, and saved output to
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_qc/illumina_TTGA_motif_k121.tsv`.

Exact 121-mer findings (whole genome reference occurrences / raw Illumina read records with exact match on either orientation):

| right-repeat position | reference `TG` | mixed `CG` | `CA` | `TA` |
|---:|---:|---:|---:|---:|
| 2,729,087 | **1 / 0** | **4 / 295** | 0 / 0 | 0 / 0 |
| 2,731,816 | **1 / 0** | **3 / 162** | 0 / 0 | 0 / 0 |
| 2,732,254 | **2 / 0** | **2 / 217** | 0 / 0 | 0 / 0 |

Consistent with k=31 and k=71:
- **No exact raw Illumina `TG`-containing 31/71/121mer** at the queried positions.
- Exact `CG`-containing k-mers occur in hundreds of reads for k=121, **but remain 2–4-copy identical elsewhere in the reconstructed genome**, including 121bp context, and therefore do **not** assign `CG` to the queried repeat copy.
- Longer exact matches reduce total read records but do not improve copy-specificity.
- `CA` and `TA` are not supported as exact reference-centred k-mers at the tested lengths.
- The tool currently has a hard-coded final reminder saying "31mer" regardless of `--k`; the calculation itself respects `--k 121`. Do not mislabel the output as k=31.

**Decision: stop repeating k-mer length tests.** The existing short reads cannot directly distinguish these repeat copies using the tested motif-centred contexts. The ONT molecule-level motifs remain mixed `TG/CG/CA`; a confident copy-specific allele call would require additional independent evidence, e.g. copy-phased long-read local consensus, different read technology/basecaller, or copy-unique markers outside a single short-read span. Preserve this as **residual repeat-associated base uncertainty**, not as a confirmed assembly error or a conclusively demonstrated ONT error.

**Do not alter the reviewed 126-substitution assembly**:
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta`,
1 contig, 5,328,449bp, 0 Ns, uppercase-sequence SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
The carefully curated G at 2,734,038 is a separate, strongly supported copy-anchored call and is unchanged.

**Next release-oriented tasks** (without another k-mer scan):
1. Final structural confirmation for reviewed candidate: verify both circular junctions and anchored 13.7kb inverted-repeat boundaries, noting no Pypolca edits within 2kb of junctions. Record exact read evidence and topology confidence.
2. Confirm sequence FASTA header and rotation/origin conventions and exact reviewed checksum; compare with existing NCBI assembly and identify accession/version status and whether an update request is necessary.
3. Record CheckM2 100.0/0.03, version/database, ONT 100% (~89.8x), Illumina 99.9999% (~284x), and caveat that coverage was mapped to prepolished same-coordinate sequence.
4. Document three unresolved repeated motifs without speculative nucleotide corrections. When deciding release, balance this bounded limitation against the much larger proven improvement in assembly structure.

## Generalisable lessons from Illumina polishing (26 Dec 2026)

A concise, standalone discussion of the benefits, failure modes, read-mapping ambiguity in inverted repeats, the rejected G>C Pypolca change and recommendations for future bacterial assembly projects is in [NCPPB_2436_ILLUMINA_POLISHING_LESSONS.md](NCPPB_2436_ILLUMINA_POLISHING_LESSONS.md). The reviewed 126-SNP sequence is unchanged; this is documentation only.

## Final reviewed FASTA identity and composition audit passed (26 Dec 2026)

User performed a non-destructive terminal audit of
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta`.

Observed:
- Exactly **one FASTA record**, header
  `>NCPPB_2436_gap10_rerotated_2500001` (experimental,
  not submission-ready identifier).
- `seqkit stats -a`: **5,328,449 bp**, one
  chromosome-sized contig, **0 gap bases**,
  **65.09% GC**, N50 5,328,449.
- Independent sequence-only SHA256 of concatenated
  uppercase bases **exactly matches**
  `05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
  This confirms the validated 126-substitution
  reviewed candidate was not unexpectedly modified.
- Existing `samtools faidx` command created/updated
  the normal FASTA index `.fai`; it did not edit
  the FASTA.
- The prior shell snippet mistakenly used
  `head -100` on the entire sequence after
  `tr -d '\n'`, emitting ~5.3MB instead of
  100 nucleotides. Use `head -c 100` or
  `samtools faidx "$REF" "chrom:1-100"`
  for bounded output. A true circular boundary
  spans reference end-to-start; two flanks are
  useful, not evidence in themselves.

**Current status**: FASTA integrity and identity
checks complete. Preserve this exact FASTA
unchanged; only create a separately named
submission candidate with a stable NCBI-compatible
identifier, and consider chromosome orientation/
origin independently from sequence polishing.
Check existing BioProject/BioSample/assembly
accession and identify whether this will be
a version update. Do not submit or replace
NCBI records without an explicit release
decision. Structural evidence is separately
documented; `circ=N` in Flye graph cannot
alone settle the topology, even though
read-backed junctions strongly favor a
circular hypothesis.

Suggested bounded terminal command:
```bash
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
samtools faidx "$REF" "NCPPB_2436_gap10_rerotated_2500001:1-100"
samtools faidx "$REF" "NCPPB_2436_gap10_rerotated_2500001:5328350-5328449"
```
These 100bp windows will establish precise
current sequence-end context. Any later
rotation changes FASTA sequence-only checksum
even though biological circular molecule
remains the same; record old/new coordinate
transform and sequence hashes for reproducibility.

## Bounded terminal sequences retrieved from reviewed FASTA (26 Dec 2026)

User used `samtools faidx` with the
checksum-verified reviewed FASTA and current
header `NCPPB_2436_gap10_rerotated_2500001`.
Both queries succeeded:

- Positions **1–100** (wrapped at 80bp):
  `GAGGCATGTTTTGTGCATCGGTCAACACTGCTCTCTTTGGATACCGTGCAGCGATCTTTCCGACTCTCAGAGCGTGTCTTGAAGCGGCCTGCTACGCACA`.
- Positions **5,328,350–5,328,449**:
  `AGCGCGGTAAGGCGATGCGCTGAGCTGGATGCCTTCATTGAGAAGTCAGCAGCAGCTCGTTTGCAAGTGCCCGTTGCGGCCCTTCTGCGGTTGAGTGCCA`.

These describe the present **arbitrary re-rotation
boundary**. Simply displaying sequence ends
does **not** demonstrate circularity, which
depends on previous read-level adjacency evidence
at both original and reconstructed joins and
on appropriate junction/copy-number validation.
No reason yet to change the current rotation.
Changing rotation would change linear sequence
checksum and coordinates despite preserving
the circular sequence; if chosen later, record
the exact transform.

Next: stable final header, NCBI accession and
BioProject/BioSample lookup for NCPPB 2436.
An exploratory public web search has **not yet
confirmed a specific NCPPB 2436 assembly accession**.
Do not confuse similarly numbered strains
(e.g. NCPPB 2439) or assume the broader NCPPB
BioProject `PRJNA774146` contains this isolate.
Use exact NCBI accession or local submission
receipts to distinguish an accession *update*
from a *new assembly*.

## Use Hybracter's exact chromosome origin convention: Dnaapler (26 Dec 2026)

User correctly pointed out that the existing Hybracter
pipeline already reorients completed bacterial chromosomes.
Verified against the upstream [Hybracter](https://hybracter.readthedocs.io/en/stable/)
and [Dnaapler](https://dnaapler.readthedocs.io/en/latest/)
documentation: **Hybracter runs `dnaapler chromosome`**
on its circular chromosome candidates, identifying
`dnaA` and rotating and (if needed) reverse-complementing
the chromosome to begin with the `dnaA` start codon
on the forward strand. This is the reproducible,
Hybracter-consistent convention; it is preferable
to keeping an arbitrary 2,500,001bp re-rotation.
The dnaA gene is a standard coordinate landmark,
though not necessarily the exact `oriC` boundary.

**Important nuance for NCPPB 2436**: Dnaapler
**reorients** a circular sequence but does not
independently validate its circular topology.
Flye originally reported `circ=N`, so we
are using substantial separate ONT spanning
and Illumina evidence for two corrected joins
to justify testing the completed circular
candidate. Continue documenting that topology
interpretation; no NCBI release yet.

User-facing proposed command:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate hybracter_env
command -v dnaapler
dnaapler --version
dnaapler chromosome --help

OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
ORIENT="$OUT/final_qc/dnaapler_dnaa_reviewed_126subs"
if [ -e "$ORIENT" ]; then
  echo "Output exists, refusing overwrite: $ORIENT"
else
  dnaapler chromosome -i "$REF" -o "$ORIENT" \
    -p NCPPB_2436 -t 8
fi
```
Always check command availability and flags in
the installed version first. Do not add
`--force` or any fallback auto-orientation
without reviewing results. The output directory
must be new; reviewed input remains immutable
(sequence-only SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`).

**After running**, examine Dnaapler's chosen
`dnaA` hit, strand, coordinates and orientation
summary. Verify the new output is exactly a
circular permutation of the original sequence
or its reverse complement, *not merely the
same length*, and record the precise coordinate
transform and two sequence-only SHA256 values.
Only then prepare a separately named
submission FASTA and assess corresponding
NCBI BioSample/accession metadata. A reorientation
is not a new polishing change and does not
resolve the outstanding three repeat motifs.

## Dnaapler not directly available in hybracter_env: locate Snakemake-managed installation (26 Dec 2026)

User tried:
`conda activate hybracter_env`;
`command -v dnaapler`;
`dnaapler --version`;
`dnaapler chromosome --help`;
and the reorientation command on the reviewed FASTA.
Every Dnaapler invocation returned **`dnaapler: command not found`**.
Therefore **no Dnaapler reorientation occurred** and
there is **no new chromosome sequence**.
The output directory creation was not performed
by the missing command.

Important correction to prior advice: Hybracter
installs individual rule dependencies in separate
**Snakemake-managed Conda environments**, so
`dnaapler` is **not necessarily on PATH inside
`hybracter_env`**. See
https://hybracter.readthedocs.io/en/stable/install/.
Don't assume a Hybracter main environment includes
every workflow executable.

**Next server step** (read-only discovery):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate hybracter_env
echo "=== Named Conda environments ==="
conda env list | grep -Ei 'dnaapler|hybracter|snakemake' || true
echo "=== Existing Snakemake-managed Dnaapler executables ==="
for root in "$HOME/.conda" "$HOME/.snakemake" \
  "$HOME/PROJECTS/02_assembling-bacterial-genomes/.snakemake" \
  "$HOME/PROJECTS/02_assembling-bacterial-genomes/ncppb-dec-26/.snakemake"; do
  if [ -d "$root" ]; then
    find "$root" -maxdepth 5 -type f -name dnaapler -print
  fi
done
```
If `dnaapler` is not installed in a reusable
environment, install it into a **fresh** Conda
environment (not `hybracter_env` or
`trycycler_env`):
`conda create -n dnaapler-ncppb2436 -c conda-forge -c bioconda dnaapler`.
The Dnaapler CLI may differ by version:
check `dnaapler --help`,
`dnaapler chromosome --help`, then use
the installed version's documented flags.
No need to rerun full Hybracter or change
the polished consensus.

After reorientation: check it is exactly a
cyclic rotation or reverse-complement cyclic
rotation of the original **5,328,449bp** reviewed
sequence; validate selected dnaA gene and
strand and log the precise transform and new
hash. Still do not submit/update NCBI
automatically.

## Dedicated Dnaapler v1.4.0 installed successfully (26 Dec 2026)

User's installation log confirms successful conda transaction:
`conda create -n dnaapler-ncppb2436 -c conda-forge -c bioconda dnaapler`.
Environment:
`/data/djs217/miniconda3/envs/dnaapler-ncppb2436`;
Dnaapler **1.4.0** (Bioconda),
MMseqs2 20.ae60e, Pyrodigal 3.7.1,
Biopython 1.88, Python 3.13.18.
Prior `conda env list` also found several
Snakemake-managed environments under
`/data/djs217/miniconda3/envs/hybracter_env/lib/python3.11/site-packages/hybracter/workflow/conda/`,
which were outside our initial executable search.
The separate Dnaapler env now provides a
controlled, reproducible path without touching
the main Hybracter environment.

**Next:** activate new env, verify CLI/version
and run `dnaapler chromosome` on exactly the
reviewed 126-SNP FASTA in a **new** output
directory, without `--force`:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate dnaapler-ncppb2436
command -v dnaapler
dnaapler --version
dnaapler chromosome --help | head -70
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF="$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta"
ORIENT="$OUT/final_qc/dnaapler_dnaa_reviewed_126subs"
test -s "$REF" || { echo "Missing reviewed FASTA"; exit 1; }
if [ -e "$ORIENT" ]; then
  echo "Refusing to overwrite $ORIENT"
else
  dnaapler chromosome -i "$REF" -o "$ORIENT" -p NCPPB_2436 -t 8
fi
```
Dnaapler output expected:
`$ORIENT/NCPPB_2436_reoriented.fasta`,
plus log/search results. Inspect log for exact
`dnaA` hit and orientation decisions.
Follow-up script should **verify cyclic
identity** (or reverse-complement cyclic
identity) of the reoriented sequence to
the reviewed input; same length and same
GC/CheckM2 are insufficient. Capture new
sequence-only SHA256 and coordinate transform
before choosing a submission FASTA. No NCBI
action yet.

## Dnaapler v1.4.0 successfully reoriented reviewed chromosome at dnaA (26 December 2026)

User ran in the dedicated `dnaapler-ncppb2436` Conda environment:

```bash
dnaapler chromosome \
  -i "$OUT/final_polishing/NCPPB_2436_gap10_reviewed_126subs.fasta" \
  -o "$OUT/final_qc/dnaapler_dnaa_reviewed_126subs" \
  -p NCPPB_2436 -t 8
```

Run completed successfully (9.15 seconds) with
Dnaapler **v1.4.0**, MMseqs2 **20.ae60e**,
Pyrodigal **v3.7.1**, eight threads,
E-value threshold 1e-10, **autocomplete none**
(no fallback reorientation).
Dnaapler's log says:

- **dnaA starts at 1-based coordinate 5,015,613** in the reviewed
  5,328,449bp input, on **forward (+) strand**.
- Best hit `sp~Q8PRG2~DNAA_XANAC`: length
  **442 amino acids**, aligned across **442/442 = 100%**,
  with **436/442 = 98.64%** identical.
- "Re-orienting", then "dnaapler has finished".
- New file:
  `$OUT/final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta`.
- Other files: `NCPPB_2436_MMseqs2_output.txt`,
  `dnaapler_1798278286.5972705.log` and
  `logs/mmseqs easy-search_*.out/.err`.

The expected forward rotation is old
positions **5,015,613–5,328,449** followed
by old **1–5,015,612**; the first segment is
**312,837 bp**. Dnaapler's reported forward
orientation should not require reverse
complementation. This is a biological
convention (dnaA start), not an independently
measured oriC nucleotide coordinate.

**Critical final check outstanding:** assert
entire reoriented 5,328,449bp sequence equals
the exact expected cyclic permutation
`old[5015612:]+old[:5015612]`, not merely
same length. Check a single FASTA record,
zero Ns, both old/new sequence-only SHA256s,
and print bounded first bases and header.
Preserve the original reviewed FASTA and
its exact SHA256
`05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
The Dnaapler output has a different sequence
checksum due to rotation, but must represent
**the same biological circular molecule**.

Until explicit full-sequence equality check
succeeds, call the output **Dnaapler generated,
awaiting identity validation**, not submission-ready.
Also do not confuse reliable dnaA detection with
proof of circular topology, which relies on
earlier read-level analysis; NCBI accession
status must still be checked.

## PASS: Dnaapler reorientation is an exact forward circular permutation (26 Dec 2026)

User independently verified the Dnaapler-generated
`final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta`
against the unchanged reviewed 126-SNP FASTA using
Biopython `SeqIO.read`, SHA256 hashing of uppercase
concatenated sequences, and a full-length exact
string equality assertion.

**All assertions PASSED**:
- Original and reoriented FASTA both one record and **5,328,449bp**.
- The original reviewed sequence hash remains
  `05ad6e7d56db40461b96554200b21cd2f6c0f4bfd63ccba445dd40f9d077c3d7`.
- The **Dnaapler-oriented sequence-only SHA256** is
  **`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`**.
- Full-sequence equality:
  `new == old[5015612:] + old[:5015612]` → **True**.
- Dnaapler's `dnaA` start at previous 1-based
  position **5,015,613** becomes new position 1
  on the **forward** strand. No reverse complement
  and **no nucleotide changes or indels**.
- Reoriented first 30bp:
  `ATGGATGCTTGGCCCCGCTGTCTGGAACGT`.
- Source FASTA header and Dnaapler output header
  are **both**
  `NCPPB_2436_gap10_rerotated_2500001`:
  **Dnaapler did not rename the record**.

**This completes the origin-orientation and identity
validation.** Biological circular topology is
supported by earlier junction evidence, not
by this permutation check alone. Dnaapler origin
is dnaA at + strand, not necessarily exact oriC
start.

**Next controlled finishing steps:**
1. Preserve the original reviewed and Dnaapler
   reoriented FASTAs **without modification**.
2. When NCBI accession/BioSample context is
   established, create a **third, submission
   representation** of the reoriented sequence
   with a stable, NCBI-compatible sequence identifier,
   verifying the sequence-only hash remains
   `83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
   Header changes alter the full FASTA file checksum,
   **not the sequence-only hash**.
3. Check whether NCPPB 2436 already has an
   existing NCBI assembly and exact accession
   version, BioSample and BioProject or pending
   submission receipt. Do not assume a matching
   accession from strain naming alone.
4. Prepare a concise assembly provenance and
   report: corrected 15,822bp prefix, supported
   10bp join, 126 Pypolca SNPs retained, one
   copy-specific G>C SNP reverted on ONT
   evidence, three unresolved repeat motifs,
   CheckM2 100.0%/0.03%, ONT/Illumina mapping
   coverage, dnaA reorientation and both hashes.
5. No NCBI sequence replacement/submission
   unless user explicitly approves the final
   record and accession method.

## NCPPB 2436 is a pathotype strain: important NCBI metadata cross-check (26 Dec 2026)

Published primary reference:
Cesbron et al. / Fischer-Le Saux et al., *Aggressive Emerging Pathovars of Xanthomonas arboricola Represent Widespread Epidemic Clones Distinct from Poorly Pathogenic Strains, as Revealed by Multilocus Sequence Typing*, *Applied and Environmental Microbiology* (2015), https://pmc.ncbi.nlm.nih.gov/articles/PMC4551192/ . The authors explicitly identify the pathotype of **Xanthomonas arboricola pv. arracaciae**:
**CFBP 7407^PT = NCPPB 2436^PT = ICMP 3158^PT = LMG 536^PT = Pereira SBF-913^PT**.
Older sources use the basonym **X. campestris pv. arracaciae**. The strain was associated with *Arracacia xanthorrhiza* in Brazil (1969 in that paper). These alternative identifiers and earlier taxonomic names should be included in any NCBI search and strain metadata review; do not infer current species identity solely from historical naming without checking the genome-based GTDB-Tk/ANI results.

**Accession verification status:** No **verified** NCPPB 2436 Assembly accession or corresponding BioSample/SRA records have yet been established from current user-provided local NCBI receipt files or public search. Avoid fabricating one or confusing a deposited assembly for a different Xanthomonas pathotype with this one.

**Immediate practical terminal action** (metadata only, no sequence changes):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
echo "=== Local NCPPB 2436 NCBI/submission references ==="
rg -n -i --glob '*.tsv' --glob '*.csv' --glob '*.md' --glob '*.txt' \
  'NCPPB[_ -]?2436|CFBP[_ -]?7407|ICMP[_ -]?3158|LMG[_ -]?536|arracaciae' \
  ncppb-dec-26 short-read-first polishing-analysis 2>/dev/null |
  head -100
```
If `rg` is unavailable, use
`grep -RniE` with restricted metadata paths.
Also check the relevant local prepared NCBI
submission bundles and NCBI account portal for
pending BioSample/Genome submission records.
An exact accession and BioSample linkage is
essential before choosing a replacement versus
new genome submission.

**Next planned release operation** after record
check: produce separate submission FASTA from
the verified Dnaapler output, retaining identical
sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`,
and change only FASTA header as required.
Do not submit without explicit approval.

## Important accession lead: earlier genome of equivalent strain CFBP 7407 under WGS MIGU (26 Dec 2026)

User ran a scoped ripgrep for NCPPB 2436 and equivalent strain identifiers across `ncppb-dec-26`, `short-read-first`, and `polishing-analysis` restricted to Markdown/TSV/CSV/text. **No hits**. This is negative evidence only for the searched file types/locations; it does not rule out existing BioSample/SRA, other directory layouts, emails, or earlier external submissions.

**New externally documented prior genome:** a published Xanthomonas arboricola reference table lists the pathotype **CFBP 7407 (= NCPPB 2436)** draft genome at WGS accession **`NZ_MIGU00000000`** (RefSeq representative accession presentation); genome database listings identify individual sequences **`MIGU01000003`, `MIGU01000030`, `MIGU01000052`** as *Xanthomonas arboricola pv. arracaciae* CFBP 7407. These are **pre-existing draft sequence data from an equivalent collection strain**, not proof of any direct submission by the current researcher and not the same physical sequencing batch.

Sources:
- https://digitalcollection.zhaw.ch/server/api/core/bitstreams/7687a624-df0d-4fb4-b611-1811288aad27/content
- https://trna.ie.niigata-u.ac.jp/cgi-bin/trnadb/whole_detail.cgi?SID=26102768
- https://pmc.ncbi.nlm.nih.gov/articles/PMC4551192/ (strain equivalence CFBP 7407^PT = NCPPB 2436^PT)

**Check before deciding update vs new submission:**
1. Query NCBI nucleotide WGS for `MIGU00000000` (likely version 01) and inspect linked *Assembly* `GCA_...`, BioSample `SAMN...`, BioProject `PRJNA...`, submitter and provenance.
2. Check internal Exeter current submission receipts for *NCPPB 2436* using complete file types and metadata naming; no hits in the narrow prior search does not imply never submitted.
3. If older WGS belongs to **other submitters**, do not ask NCBI to replace their assembly. Release the new dnaA-oriented reviewed chromosome as a **distinct assembly linked to its own specimen/BioSample**, with assembly notes acknowledging the older equivalent strain.
4. Only consider accession version updates for records that belong to this sequencing/submission stream and are under user's authorised submitter control.

Reviewed dnaA-oriented chromosome is unchanged:
`final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta`,
5,328,449bp, sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
No submission performed.

## NCBI Entrez returned an existing Assembly UID for CFBP 7407 (26 Dec 2026)

User executed two live NCBI E-utilities `esearch` calls
from the server:

- `db=assembly&term="CFBP 7407"[All Fields]`
  returned **count=1, NCBI Assembly UID `1574461`**.
- `db=nuccore&term=MIGU00000000[Accession]`
  returned **count=233** nucleotide hits (a WGS
  set of member records, **not** 233 genome
  assemblies); 20 UIDs displayed in the
  default `retmax` result list.

This establishes **one exact CFBP 7407
Assembly hit** but does not yet identify its
public `GCA_` accession, BioSample,
BioProject, submitter or assembly status.
An Assembly UID such as `1574461` is a
database internal identifier, not a GenBank
assembly accession.

**Next:** use `esummary.fcgi?db=assembly&id=1574461&retmode=json`
from the user's server, summarizing only the
relevant fields rather than printing the full
record; inspect `accession`,
`assemblyacc`, `assemblyname`, BioSample,
BioProject, `submitter`, RefSeq counterpart,
status/release date. If fields are nested,
inspect the JSON structure rather than
assuming absent metadata.

Since the existing WGS appears to be an
earlier draft of the equivalent collection
strain CFBP 7407, any assembly update would
require appropriate submitter authority.
Otherwise, submit this newly generated
NCPPB 2436 chromosome under its own genuine
sample provenance and link its **own** reads
and assembly to the appropriate BioSample.
Avoid creating duplicate BioSamples for the
same newly sequenced material.

Our Dnaapler-reviewed output remains unchanged:
5,328,449bp, dnaA-forward,
sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.

## NCBI historical equivalent-strain assembly accession and ownership VERIFIED (26 Dec 2026)

The user retrieved live Entrez Assembly `esummary`
(`db=assembly&id=1574461&retmode=json`)
for **CFBP 7407** = **NCPPB 2436**.
Full authoritative return:

- **GenBank assembly: `GCA_002940565.1`**
- **RefSeq assembly: `GCF_002940565.1`**
- Name **`XaraCFBP7407`**
- NCBI Assembly UID **`1574461`**
- WGS **`MIGU01`**
- Submitter **INRA**, **not our Exeter sequencing group**.
- GenBank release **2018-02-23**,
  RefSeq release **2018-02-27**.
- Assembly level/status **Contig**, **232 contigs**,
  contig N50 **62,305 bp**, total assembly
  length **5,164,426 bp** (ungapped).
- Species *Xanthomonas arboricola*;
  organism annotated *Xanthomonas arboricola pv. arracaciae*.
- Culture collection `CFBP:7407`,
  strain `CFBP 7407`, pathovar `arracaciae`.
- BioSample **`SAMN05590123`**,
  GenBank BioProject **`PRJNA339371`**,
  RefSeq project **`PRJNA224116`**
  (RefSeq project is not the original submitter's
  primary GenBank project).
- GenBank and RefSeq assembly records reported
  `similarity: identical`, no anomaly/exclusion flags.

Compare with **our candidate** from independently
sequenced NCPPB 2436 material:
single dnaA-oriented reviewed chromosome
**5,328,449 bp**, 1 contig,
SHA256 uppercase sequence
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
Our reconstructed genome is **164,023 bp longer**
than the INRA draft (~3.18% of the historical
assembly length). This difference could reflect
gaps or fragmentation-associated missing sequence,
repeats, assembly quality, strain/culture divergence,
or contamination/structural misassembly.
**Do not automatically interpret the excess as
missing sequence recovered**, without a direct
genome comparison.

**Key submission conclusion:**
Since `GCA_002940565.1` was submitted by
**INRA**, **do not attempt to replace/version
their assembly**. Prepare an independent
GenBank assembly submission for the new
Exeter NCPPB 2436 sequencing, linked to
the appropriate **new or already registered
BioSample from our own sequencing batch**
and to its existing suitable BioProject (to be
identified via our own submission metadata).
Do **not** reuse INRA's BioSample
`SAMN05590123` as if it referred to our
extracted DNA or sequencing batch; reference
the older accession as a comparative dataset.
No NCBI submission has been performed.

**Next recommended scientific validation:**
Download historical `GCA_002940565.1` reference
and perform high-level whole-genome comparison,
ideally FastANI plus a draft-to-complete alignment
(MUMmer/minimap2) with mapped fraction, repeat and
unmapped sequence summary. This will help establish
whether the 164kb difference reflects historical
missing sequence, biological divergence, or an
assembly artefact. This is valuable QC, not a
reason to continue speculative repeat polishing.

**Next administrative action:** examine Exeter
submission receipts, BioProject/BioSample tables,
and NCPPB 2436 metadata beyond the earlier narrow
text search. Establish correct strain ID and
registered BioSample before naming final submission
FASTA or choosing a GenBank upload package.

## Historical INRA draft downloaded and gzip-validated, ready for whole-genome comparison (26 Dec 2026)

User downloaded
`short-read-first/local-reports/NCPPB_2436/reference_comparisons/GCA_002940565.1_genomic.fna.gz`
from NCBI FTP and verified it with `gzip -t`.
`seqkit stats -a` confirmed:
**232 contigs, 5,164,426 bp total, min 200 bp,
maximum 225,274 bp, N50 62,305 bp, GC 65.21%,
26 ambiguous N bases**. These agree with NCBI
Assembly `GCA_002940565.1` metadata.

The reviewed, Dnaapler-oriented chromosome
is 1 contig, 5,328,449bp, GC ~65.09%, 0 Ns,
sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
New assembly is **164,023 bp longer**, but
no specific source of the difference has yet
been demonstrated.

**Next: whole-genome minimap2 comparison.**
Added
[`scripts/summarize_ncppb2436_historical_paf.py`](../scripts/summarize_ncppb2436_historical_paf.py)
to summarize pairwise alignment format (PAF) using
**union of aligned query/target spans**, including
all FASTA contigs (even unaligned ones) in
coverage denominators. This provides
non-redundant approximate aligned fractions and
lists poorly aligned historical contigs. It
does **not** estimate ANI or prove base-level
correctness; overlaps/repeats must still be
interpreted carefully. All inputs are read-only,
outputs are stored locally.

Proposed user command (check minimap2 in
`trycycler_env` first):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
command -v minimap2
python3 -m py_compile scripts/summarize_ncppb2436_historical_paf.py
REFDIR=short-read-first/local-reports/NCPPB_2436/reference_comparisons
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
OLD="$REFDIR/GCA_002940565.1_genomic.fna.gz"
NEW="$OUT/final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta"
PAF="$REFDIR/CFBP7407_draft_vs_NCPPB2436_reviewed_asm10.paf"
if [ -e "$PAF" ]; then
  echo "Refusing overwrite $PAF"
else
  minimap2 -x asm10 --secondary=no -t 8 "$NEW" "$OLD" > "$PAF"
fi
python3 scripts/summarize_ncppb2436_historical_paf.py \
  --paf "$PAF" --query-fasta "$OLD" --target-fasta "$NEW"
```
If minimap2 isn't on the PATH,
check another previously-used Conda environment
instead of modifying `dnaapler-ncppb2436`
or installing tools into base. PAF may have
several supplementary splits per contig;
the script unions intervals to avoid
double-counting coverage.

Interpret the results before claiming that
the 164kb reflects recovered missing repeats
or other real genomic content. The older
assembly was submitted by INRA, so do not
overwrite it; planned new NCPPB2436 submission
must use our own validated BioSample/metadata.

## INRA 232-contig draft versus dnaA-oriented reviewed NCPPB 2436: minimap2 comparison (26 Dec 2026)

User ran `minimap2 -x asm10 --secondary=no -t 8 NEW.fasta OLD.fna.gz` (version **2.24-r1122**) and
`scripts/summarize_ncppb2436_historical_paf.py` on the PAF. Reference/target is the **new** single-contig
Dnaapler-oriented 5,328,449-bp chromosome; query is the **historical** INRA CFBP 7407 `GCA_002940565.1`
(232 contigs, 5,164,426 bp). Output:
`short-read-first/local-reports/NCPPB_2436/reference_comparisons/CFBP7407_draft_vs_NCPPB2436_reviewed_asm10.paf`.

**Observed results:**
- **246** PAF alignments for **232/232** draft contigs; **zero** entirely unmapped draft contigs.
- **Historical draft union aligned span:** **5,159,257 / 5,164,426 bp = 99.900%**; historical draft bases outside alignment spans: **5,169 bp**. Mostly minor unaligned portions of short (200–250bp) contigs.
- **New chromosome union aligned span:** **5,154,939 / 5,328,449 bp = 96.744%**; new positions not spanned by alignment: **173,510 bp**.
- PAF total reported `nmatch/alnlen`: **5,156,756 / 5,162,031 = ~99.90%** over the reported alignments. **This is a minimap2 alignment-level matching fraction, not formal ANI**; repeated/overlapping local alignments, mismatches and indels need proper handling.
- Genome assembly length difference: **164,023 bp** (new minus historical), not identical to the **173,510bp** new unaligned span. Do not infer that all such bases represent genuinely novel/recovered material.

**Interpretation:** Very high alignment coverage for the older INRA draft and near identity of its aligned sequence provide strong independent support for our reconstructed NCPPB 2436 chromosome and the common collection-strain provenance. The large **173.5kb** uncovered new-genome span needs interval localization and repeat/junction checks; it may include sequence missing from the short-read draft, strain-specific divergence, repeat collapse/expansion, or unusual assembly events. Do not label it "recovered sequence" without locating it.

Updated [`scripts/summarize_ncppb2436_historical_paf.py`](../scripts/summarize_ncppb2436_historical_paf.py) to emit the **20 largest uncovered intervals** on the new target in **1-based inclusive coordinates**, including the sum-consistency assertion. The script already uses union of intervals on each sequence and full FASTA denominator including zero-hit contigs; corrected a stale footer that misleadingly claimed otherwise. Rerun only the existing summary (no remapping required):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/summarize_ncppb2436_historical_paf.py
REFDIR=short-read-first/local-reports/NCPPB_2436/reference_comparisons
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/summarize_ncppb2436_historical_paf.py \
 --paf "$REFDIR/CFBP7407_draft_vs_NCPPB2436_reviewed_asm10.paf" \
 --query-fasta "$REFDIR/GCA_002940565.1_genomic.fna.gz" \
 --target-fasta "$OUT/final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta" \
 --top 5 --top-gaps 20
```

**Critical coordinate distinction:** the PAF reports **dnaA-oriented NEW chromosome coordinates**, not the earlier second-rotated gap10 reference coordinates. To compare any identified gap with earlier ~13.7kb inverted-repeat positions or validated junctions, transform using old (1-based) = ((new_position - 1 + 5,015,612) mod 5,328,449) + 1. No FASTA changes or NCBI submission yet.

## Historical draft unmatched sequence is distributed; several largest gaps coincide with the inverted repeats (26 Dec 2026)

User reran the existing union-of-PAF-span summary on
the 2018 INRA CFBP 7407 draft versus the Dnaapler
dnaA-oriented reviewed 5,328,449bp NCPPB 2436 chromosome.

- **183** disjoint uncovered target intervals totaling
  **173,510 bp** (3.256% of new chromosome).
- Largest individual gap is **6,812 bp** at new
  1,842,683–1,849,494; second **5,583 bp**
  at 130,056–135,638; third **5,137 bp**
  at 3,049,840–3,054,976.
- The unmatched target span is geographically
  **distributed**; the top intervals are only
  ~1.3–6.8kb, not a single large insertion.
  This is compatible with old draft assembly
  fragmentation and/or absent or multi-mapped
  repeats, but not proof of biological absence.
- A prominent set of gaps at **new 3.015–3.055 Mb**
  map directly into the **near-identical
  13,737bp inverted-repeat arms** already
  studied using ONT/Illumina:
  | Dnaapler gap | Old pre-Dnaapler coordinates | Annotation |
  |---|---|---|
  | 3,015,753–3,019,348 (3,596bp) | 2,702,916–2,706,511 | left repeat |
  | 3,041,334–3,044,765 (3,432bp) | 2,728,497–2,731,928 | right repeat |
  | 3,046,452–3,049,261 (2,810bp) | 2,733,615–2,736,424 | right repeat |
  | 3,049,840–3,054,976 (5,137bp) | 2,737,003–2,742,139 | right repeat |

Coordinate conversion:
`old = ((new - 1 + 5015612) % 5328449) + 1`.
All four top gaps are entirely within the two
inverted-repeat arms and total **14,975 bp**.
The old arm boundaries were
**2,692,822–2,706,558** (left) and
**2,728,450–2,742,187** (right) in the
old second-rotated sequence. In new dnaA-oriented
coordinates these are
**3,005,659–3,019,395** and
**3,041,287–3,055,024** respectively;
intervening old region
2,706,559–2,728,449 is new
3,019,396–3,041,286.

This is an important independent consistency
check: the older fragmented draft lacks long
alignment spans *precisely in regions we already
identified as troublesome for short-read
mapping and repeat-copy resolution.* Do not
overstate: the full 173.5kb is not yet explained
by repeat arms, and `--secondary=no` can
cause unmapped target spans even when homologous
repeat sequence exists elsewhere in draft.

Added
[`scripts/audit_ncppb2436_historical_repeat_gaps.py`](../scripts/audit_ncppb2436_historical_repeat_gaps.py)
(commit `5556420a`) to calculate exact
union-uncovered intersection with both repeat
arms and the intervening region in the
**dnaA-oriented** reference, avoiding
coordinate mix-ups. It is read-only and
uses the existing PAF; includes a length/
union consistency assertion.

**Next terminal command:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/audit_ncppb2436_historical_repeat_gaps.py
PAF=short-read-first/local-reports/NCPPB_2436/reference_comparisons/CFBP7407_draft_vs_NCPPB2436_reviewed_asm10.paf
python3 scripts/audit_ncppb2436_historical_repeat_gaps.py --paf "$PAF"
```
Review the exact repeat-region fraction and remaining
unmatched span elsewhere. Then avoid endless
QC extensions and move to final distinct NCBI
submission provenance/metadata, preserving the
dnaA-oriented sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.

## Final historical draft repeat-overlap audit result (26 Dec 2026)

User successfully ran
`scripts/audit_ncppb2436_historical_repeat_gaps.py`
on the pre-existing `minimap2 -x asm10 --secondary=no`
draft-to-reviewed PAf file. The target is the
Dnaapler **dnaA-oriented** 5,328,449 bp chromosome;
record name retains the experimental pre-Dnaapler
FASTA identifier, but **coordinates ARE dnaA-oriented**.

**Results (PAF alignment-span unions, not DNA absence):**

| Region | Older second-rotated coordinates | New dnaA coordinates | Length | New bp outside draft alignment spans | Unmatched fraction |
|---|---|---|---:|---:|---:|
| Left inverted repeat | 2,692,822–2,706,558 | 3,005,659–3,019,395 | 13,737 | **5,155** | **37.53%** |
| Intervening region | 2,706,559–2,728,449 | 3,019,396–3,041,286 | 21,891 | **0** | 0% |
| Right inverted repeat | 2,728,450–2,742,187 | 3,041,287–3,055,024 | 13,738 | **12,671** | **92.23%** |
| Both inverted repeat arms | | | 27,475 | **17,826** | 64.88% of repeat-arm bases |
| Outside entire two-arm + intervening region | | | | **155,684** | |
| All chromosome | | | 5,328,449 | **173,510 bp in 183 gaps** | |

**17,826/173,510 = 10.27%** of all unmatched
alignment spans are inside the inverted repeats;
**155,684bp (89.73%)** are outside the whole
two-arm/intervening structure.

Largest repeat-overlap unaligned PAF intervals:
- dnaA 3,049,840–3,054,976: 5,137bp right repeat
- dnaA 3,015,753–3,019,348: 3,596bp left repeat
- dnaA 3,041,334–3,044,765: 3,432bp right repeat
- dnaA 3,046,452–3,049,261: 2,810bp right repeat
- dnaA 3,044,981–3,046,272: 1,292bp right repeat.

**Interpretation and limitations:** Large aligned-span
gaps within both near-identical 13.7kb repeats
are consistent with unresolved/multi-copy short-read
draft sequence and with earlier ONT-anchored repeat
analysis. However `--secondary=no` suppresses
repeat alternative mappings, so **92.23% unmatched
in the right arm is not equivalent to proof that the
INRA assembly lacks this sequence**. The entire
intervening 21.9kb is spanned by older alignments,
but the alignment spans alone do not validate its
position/orientation. The repeats account for
**only 10.27%** of total new unmatched span;
avoid claiming that they explain the 164kb genome
length difference. The other 155.7kb is distributed
in smaller PAF gaps and may reflect fragmented
draft contigs, missed duplicated regions, alignment
thresholds or real assembly/strain differences.
A precise biological interpretation requires a
more specialized exhaustive alignment/dotplot,
but this bounded QC is sufficient to document the
comparison without further speculative editing.

**Decision:** close repeat-kmer and historical
draft gap diagnostics for the present finishing
workflow; do not edit the reviewed consensus.
Confirmed final candidate remains dnaA-oriented
single-contig NCPPB 2436, 5,328,449bp, 0 Ns,
sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
Next focus: local Exeter BioSample and BioProject
provenance, final chromosome identifier and
submission-ready FASTA packaging. The older
INRA CFBP 7407 `GCA_002940565.1` must remain
a distinct historical reference.

## Local provenance search found Hybracter final outputs, including plasmid FASTA (26 Dec 2026)

User ran a `find ncppb-dec-26` filename search for
`*2436*`, `*biosample*`, `*submission*` or
`*metadata*` excluding paths under `processing/`.
This showed many *NCPPB_2436* Hybracter logs,
QC summaries and assembly files, but **no clear
BioSample or NCBI submission receipt** among the
printed first 80 matches. This is not proof
that no submission exists because the command
used `head -80`, filters path patterns and
excludes `processing/`.

Important assembled outputs newly highlighted:
- `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_final.fasta`
- `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_chromosome.fasta`
- `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_plasmid.fasta`
- `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_summary.tsv`
- `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_per_contig_stats.tsv`
- `ncppb-dec-26/hybracter-hybrid/supplementary_results/plassembler_individual_summaries/NCPPB_2436_plassembler_summary.tsv`
- `ncppb-dec-26/hybracter-hybrid/stderr/dnaapler/NCPPB_2436.log` and `NCPPB_2436_pre_chrom.log`.

**Important QC check before NCBI submission**:
verify whether `NCPPB_2436_plasmid.fasta` is
empty or has one/more real sequences, rather
than presuming that the reviewed 5,328,449-bp
chromosome is necessarily the entire isolate
assembly. Compare with Hybracter summary and
Plassembler summary. A named plasmid output may
be an empty standard placeholder, so the
filename alone proves nothing.

Proposed low-cost command:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
BASE=ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete
for f in NCPPB_2436_chromosome.fasta NCPPB_2436_plasmid.fasta NCPPB_2436_final.fasta; do
  echo "=== $f ==="
  ls -lh "$BASE/$f"
  seqkit stats -a "$BASE/$f"
  grep -c '^>' "$BASE/$f" || true
done
echo '=== Original Hybracter summary ==='
cat "$BASE/NCPPB_2436_summary.tsv"
echo '=== Plassembler summary ==='
cat ncppb-dec-26/hybracter-hybrid/supplementary_results/plassembler_individual_summaries/NCPPB_2436_plassembler_summary.tsv
```
Do not replace or alter the reviewed Dnaapler
chromosome as a result of filename search alone.
If a real plasmid exists, evaluate its
sequence/read support and include it separately
in the final release package as appropriate.
Continue NCBI BioSample search independently.

## Final replicon inventory: Hybracter found no plasmid; 15,822bp length discrepancy reconciles exactly (26 Dec 2026)

The user inspected these original Hybracter outputs from
`ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/`:

| Source | Records | Total length | Notes |
|---|---:|---:|---|
| `NCPPB_2436_chromosome.fasta` | 1 | **5,344,271bp** | GC 65.09%; original Hybracter automated output |
| `NCPPB_2436_plasmid.fasta` | **0** | **0bp** | zero-byte file; no plasmid sequence recovered |
| `NCPPB_2436_final.fasta` | 1 | **5,344,271bp** | GC 65.09%; same summary length as original chromosome |
| Reviewed, Dnaapler dnaA-oriented FASTA | 1 | **5,328,449bp** | 0 Ns; sequence SHA256 `83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450` |

Hybracter's `NCPPB_2436_summary.tsv` reported
`Complete=True`, `Total_assembly_length=5344271`,
`Number_of_contigs=1`,
`Most_accurate_polishing_round=pypolca`,
`Longest_contig_length=5344271`,
`Longest_contig_coverage=90`,
`Number_circular_plasmids=0`.
Plassembler's individual summary TSV was empty.

**Key cross-check:** **5,344,271 - 5,328,449 = exactly 15,822bp**,
the length of the unsupported terminal extension
diagnosed and removed during independent structural
review. This supports numerical reconciliation
between original Hybracter FASTA and reviewed
chromosome; the exact original-versus-reviewed
whole-sequence transformation is documented
elsewhere and cannot be proven solely by this
length difference. The initial Medaka2 reference
was 5,344,261bp and the separately reconstructed
10bp join explains the 10bp difference to the
Hybracter final output, but avoid conflating
those versions.

**Submission inventory:** one candidate chromosome
(5,328,449bp); **no recovered plasmid
replicons**. Do not interpret the empty plasmid
file as proof that extrachromosomal DNA cannot
exist. No plasmid FASTA should be included
in the NCBI assembly package. The historical
INRA CFBP7407 genome `GCA_002940565.1`
is a distinct older assembly (232 contigs)
and should not be overwritten.

**Next:** establish Exeter's own BioSample/BioProject
and whether SRA data already submitted; then
produce a header-normalised, separate
submission FASTA by copying the Dnaapler-oriented
**unchanged nucleotide sequence**, check the
same sequence-only SHA256, and document circular
topology and source. Do not silently submit
or replace records.

## CRITICAL: Our NCPPB 2436 BioSample ALREADY REGISTERED — no new registration needed (26 Dec 2026)

The user's `find` command exposed the repository-root
metadata file
`ncbi_biosample_registrations_2026-12-22.tsv`.
On inspecting it directly through the GitHub repository,
there is a **fully matching entry**:

```
submission_id: SUB16732187
bioproject_accession: PRJNA1437458
biosample_accession: SAMN66384703
sample_name: 2436
spuid: 2436
isolate_or_strain: NCPPB 2436
organism: Xanthomonas arboricola pv. arracaciae
taxid: 487851
local_project_candidate: ncppb-dec-26
local_sample_candidate: NCPPB_2436
facility_label_candidate: NCPPB_2436
local_match_evidence: strain and facility label match
project_evidence: BioSample attachment
confirmation_date: 2026-12-22
status: biosample_registered_public_visibility_unverified
```

**Important correction:** Earlier narrow `rg` searches
missed this registration, and we were about to
search for a BioSample that already exists. The
repository is the authoritative local registration
ledger; do not re-register this DNA sample.
The local ledger entry explicitly confirms the
isolate identity, organism and BioProject linkage.

**Use for *our newly sequenced* isolate:**
BioProject **PRJNA1437458**, BioSample
**SAMN66384703**. This is distinct from the
2018 INRA-equivalent CFBP 7407
`GCA_002940565.1` /
BioSample `SAMN05590123` /
GenBank BioProject `PRJNA339371`.
The historical entry is a comparative reference
and must not be overwritten.

**Still verify before assembly submission:**
- Does a genome/WGS submission for
  NCPPB 2436 already exist in local NCBI portal
  receipts, `ncbi_submission_status.tsv`,
  or NCBI live records? A registered BioSample
  does **not** imply an assembly was submitted.
- Is the SRA raw read submission already
  associated with `SAMN66384703`? Check the
  SRA project and portal receipt; do not
  register duplicate runs.
- Confirm current public visibility of the
  BioSample and correct NCBI organism assignment
  before release.

**Final candidate** is the separately preserved,
Dnaapler 1.4.0 dnaA-oriented reviewed
NCPPB 2436 chromosome, 5,328,449 bp
(one contig, no detected plasmids),
sequence-only SHA256
`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`.
Once assembly submission status is reconciled,
create a third, stable-header submission FASTA
with the **identical sequence-only hash**
and link it to `SAMN66384703`/
`PRJNA1437458`; no nucleotide changes or
NCBI upload should occur without verification.

## Local submission ledgers checked for NCPPB 2436 (26 Dec 2026)

User searched `ncbi_submission_status.tsv`,
`assembly_submission_summary.tsv`,
`submitted-assemblies/submission_manifest.tsv`,
`ncbi_biosample_registrations_2026-12-22.tsv`,
`isolate_biosamples.tsv` and
`ncbi_biosample_registrations_2026-12-23.tsv`
for `NCPPB[_ -]?2436|SAMN66384703|SUB16732187`
(or `2436|SAMN66384703`).

**Only matches were in the 2026-12-22 BioSample
registration table.** The exact NCPPB 2436 row:
`SUB16732187 PRJNA1437458 SAMN66384703 2436 2436 NCPPB 2436 Xanthomonas arboricola pv. arracaciae 487851 ncppb-dec-26 NCPPB_2436 NCPPB_2436 strain and facility label match BioSample attachment 2026-12-22 biosample_registered_public_visibility_unverified`.

`SUB16732187` occurs on **multiple different
strain rows** (17 in the user-supplied excerpt)
and is the **shared BioSample submission batch ID**,
not a genome assembly submission accession.
No NCPPB2436 genome submission or SRA accession
was found **in the checked local status/manifest
tables**. This is negative local ledger evidence,
not proof no assembly/SRA record exists at NCBI.

**Next**: search *live NCBI* records using the
**exact BioSample accession `SAMN66384703`**
in `assembly` and `sra` (and check BioSample
visibility), then consult NCBI submission portal
for drafts/pending submissions, which may not
yet be publicly searchable. A zero Assembly
search result alone is not a guarantee no
pending submission exists.
```bash
for db in biosample assembly sra; do
  echo "=== $db: SAMN66384703 ==="
  curl -fsSLG \
    --data-urlencode "db=$db" \
    --data-urlencode 'term=SAMN66384703[All Fields]' \
    --data-urlencode 'retmode=json' \
    https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi |
    python3 -c 'import json,sys; d=json.load(sys.stdin)["esearchresult"]; print("count:",d["count"],"UIDs:",d["idlist"])'
done
```

The independent INRA assembly `GCA_002940565.1`
and its BioSample `SAMN05590123` must not
be altered. The newly sequenced reviewed
NCPPB 2436 candidate belongs to
`PRJNA1437458`/`SAMN66384703`.

## CORRECTION FROM SUBMITTER: Hybracter v1 ASSEMBLY AND RAW READS ALREADY SUBMITTED (26 Dec 2026)

**Direct user confirmation, authoritative over earlier negative public/local searches:**
> "I already submitted the assembly and the reads. This should be documented in the report. I submitted the version of the assembly generated by Hybracter. I think I will need to wait until NCBI release this and then I can submit version.2, which will be the version that we spent so long on resolving."

This **supersedes** earlier provisional statements
that NCPPB 2436 had no genome/SRA submission.
The negative `grep` of limited local status
files did **not** prove non-submission; the user
has now explicitly confirmed both genome and
raw read submissions. Do **not** advise them to
register BioSamples or submit raw reads again.

### Version tracking and source of truth

| | Submitted Hybracter version (v1) | Improved reviewed candidate (intended v2) |
|---|---|---|
| Status | **Already submitted to NCBI**, exact genome SUB/accession and release date still to recover | **Not yet submitted** |
| FASTA | `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_final.fasta` (and `NCPPB_2436_chromosome.fasta`) | `short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta` |
| Size | **5,344,271 bp**, one contig; original Hybracter v0.12 pipeline, chose Pypolca as most accurate | **5,328,449 bp**, one contig, no Ns, no plasmid, *dnaA* oriented |
| Difference | v1 includes **unsupported terminal extension of 15,822 bp**, established from independent sequencing evidence | v2 removes unsupported sequence, validates both joins, retains 126 reviewed Illumina-derived SNPs and restores copy-anchored G at old coordinate 2,734,038 |
| SHA256 | not yet verified as the exact NCBI submitted upload (must recover receipt or downloaded submission sequence) | uppercase sequence SHA256 `83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450` |
| Intended NCBI relationship | First submission under our BioProject/BioSample | **Update/next accession version of our OWN existing assembly, not a second independent assembly** |

Stable sample identifiers: **BioProject PRJNA1437458, BioSample SAMN66384703**,
BioSample registration submission batch **SUB16732187**
(***not*** the genome submission ID).
The raw Illumina and ONT reads were **already submitted**,
but SRA submission number(s) and SRR accessions are
not yet recovered. The historical *other submitter*
INRA CFBP 7407 draft `GCA_002940565.1`,
BioSample `SAMN05590123`, remains a separate
reference and is **not** the version-1 genome to update.

### Timing and NCBI procedure: DO NOT ASSUME public release is required

According to official NCBI
[Updating Information on GenBank Genome Records](https://www.ncbi.nlm.nih.gov/genbank/wgs_update/),
a new assembly can update an existing genome
in the Genome Submission Portal by identifying
it as an **update**, supplying the prior genome
accession and the same BioProject/BioSample.
For genomes now represented by one complete chromosome,
NCBI specifically instructs selecting
**option 1** on the Files tab.
[NCBI submission status documentation](https://submit.ncbi.nlm.nih.gov/about/genome/)
notes that a genome can be Processing with
or without an accession before it becomes public,
and portal status does not always reflect
post-submission corrections.
The user expects to submit after NCBI release,
but **there is no established general requirement
to wait for public release**. Instead, check
the Genome submission portal's exact SUB ID,
accession (if assigned), stage and planned release,
and ask `genomes@ncbi.nlm.nih.gov` whether
the updated assembly can replace the submitted
unreleased v1 or should be uploaded as a
subsequent accession version after processing.
Any change should use the **existing** sample
and project, and no duplicate independent
genome submission should be initiated.
NCBI Assembly accession versioning normally
increments from `.1` to `.2` on a sequence
update, but **do not invent a .2 accession or
promise this exact versioning** before NCBI
assigns the sequence/accession route.
Assembling a correction need not imply a
new SRA submission because the raw reads
are unchanged and already deposited.

### Immediate next actions

1. Recover the precise **genome SUB ID and NCBI
   status/accession** from the user's Genome portal,
   submission email or upload archive/receipt,
   plus SRA submission/accession for provenance.
   These are not present in the local checked
   tables, not proof of absence.
2. Record whether the submitted Hybracter FASTA
   downloaded from the portal matches
   `NCPPB_2436_final.fasta` exactly (checksum);
   source path/version alone does not establish
   exact uploaded bytes.
3. Contact NCBI Genome submissions support with
   original SUB/accession and BioSample, explain
   **unsupported 15,822bp sequence** and
   updated 5,328,449bp complete circular
   reviewed consensus, and request guidance
   for updating **before release** versus
   submission of next version following release.
4. Prepare v2 as a separate stable-header FASTA
   without modifying nucleotide sequence; preserve
   Dnaapler output hash and a detailed methods/QC
   comparison in this repo.
5. Do not alter/update NCBI records until
   the exact original submission and support
   route are verified.

This is an important course correction.
Older handover entries proposing a **new independent**
submission are now superseded by the user's
explicit confirmation of an existing assembly
submission from the same sequencing programme.

## DEFINITIVE RELEASE POLICY FROM SUBMITTER: preserve public Hybracter release 1, then publish curated release 2 (26 Dec 2026)

The user has **explicitly chosen** a two-stage publication policy:
> "I prefer to release version 1 first since this reflects the actual output from Hybracter and should be publicly available. The version 2 had undergone substantial manual curation and should be publicly available as release 2."

**This decision supersedes any earlier suggestion to contact NCBI to replace/correct the submitted Hybracter sequence *before* initial public release. Do NOT push or recommend pre-release substitution.**

### Immutable, distinct reproducibility artifacts

| | Release 1 — unmodified automated pipeline output | Release 2 — manually curated update |
|---|---|---|
| Scientific purpose | Publicly archive the actual standard Hybracter output, even though later manual QC established a correction | Publicly archive independently justified manual finishing, curation and improved origin orientation |
| Nucleotide source | `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2436_final.fasta` (verify exact uploaded FASTA from NCBI receipt if needed) | `short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/final_qc/dnaapler_dnaa_reviewed_126subs/NCPPB_2436_reoriented.fasta` |
| Length | **5,344,271 bp** | **5,328,449 bp** |
| Replicons | 1 chromosome, 0 detected plasmids | 1 chromosome, 0 detected plasmids |
| Differences / interpretation | Original Hybracter pipeline output as actually submitted, with later-recognised unsupported 15,822bp terminal region | Corrected unsupported terminal sequence, read-supported reconstructed joins, 126 accepted Pypolca substitutions, G restored at repeat-specific SNP, dnaA-forward origin reorientation |
| Release status | **Genome assembly and raw reads already submitted**, awaiting initial release; preserve original unchanged | **Not yet submitted**; submit as a **subsequent update** only after version 1 becomes publicly available |
| Sequence-only SHA256 | capture/confirm original submitted sequence hash from the original FASTA or portal copy | **`83d1251bf40c66aff2c11818c96b8ba2b85b097fc71f9f26632e70529e568450`** |
| BioProject/BioSample | **PRJNA1437458 / SAMN66384703** | **Reuse PRJNA1437458 / SAMN66384703**; do not submit reads again |

**Policy and rationale:** This is an intentional **versioned scientific provenance** decision, not a failure to update promptly. Public release 1 documents the automated Hybracter pipeline as run and submitted. Public release 2 documents manual sequence evaluation, structural reconstruction, repeat-aware polishing decisions, and Dnaapler reorientation. Their differences and QC evidence should remain traceable in the repository and in the NCBI assembly update description.

### Administrative actions

1. **Do not replace/cancel/revise Hybracter v1 during pre-release processing.** Monitor release/assignment of the exact NCBI genome submission, Genome accession and available SRA accession links.
2. As soon as v1 is **publicly released**, record its exact `GCA_...` WGS/Assembly accession, any `GCF_...` RefSeq counterpart, upload sequence checksum and release date.
3. Submit the 5,328,449bp reviewed dnaA-oriented candidate **as an update of our own v1 genome**, referencing the assigned v1 accession; follow NCBI's update instructions so the submission becomes the next version (normally `.2`, but **do not invent/guarantee the precise assigned identifier**). Do not make a separate unrelated BioSample/assembly accession if an update is available.
4. Include concise assembly provenance/description explaining manual review, the unsupported 15,822bp terminal sequence correction, independently validated junctions, repeat-aware handling of Pypolca calls, limited unresolved repeat motifs, and origin orientation. Preserve version 1 and version 2 metadata and scripts in GitHub.
5. The 2018 INRA CFBP 7407 assembly `GCA_002940565.1` is a **different submitter's historical assembly** and must **not** be mistaken for our version 1. Don't change it.

**Do not present pending v2 as already released.** Future project summaries and roadmaps must respect **v1 public first, manually curated v2 second**.
