# Polishing comparison summary

Reported difference blocks are NOT individual error corrections.
Missing data are not zeros; stage sums are NOT net edits.

## ncppb-dec-26

| Stage | Parsed samples | Blocks | Missing or unparsed |
|---|---:|---:|---:|
| medaka_1 | 22 | 511 | 1 |
| medaka_2 | 23 | 260 | 0 |
| polypolish | 23 | 758 | 0 |
| pypolca | 23 | 7 | 0 |

## si-dec-2026

| Stage | Parsed samples | Blocks | Missing or unparsed |
|---|---:|---:|---:|
| medaka_1 | 23 | 315 | 0 |
| medaka_2 | 23 | 11 | 0 |
| polypolish | 23 | 35 | 0 |
| pypolca | 23 | 16 | 0 |


## Net Illumina polishing differences: NCPPB 2436 validated example

The Medaka round 2 consensus (5,344,261 bp) and Pypolca output
(5,344,271 bp) align in a single complete forward-strand minimap2
2.31-r1302 `-x asm5 -c --cs=short --secondary=no` alignment.
The `cs` operations, checked against both PAF spans, give **234
substitutions, 24 insertion events (47 bases), 20 deletion events
(37 bases)**: **278 net variant events affecting 318 bases**, or
59.50 changed bases per Mb of the Medaka assembly. The final sequence
is 10 bp longer. The earlier reported Polypolish 300 and Pypolca 1
difference blocks are stage-level summaries and are not interchangeable
with this direct net comparison.

The first-pass conservative script
`scripts/measure_net_illumina_polishing.py` automates this direct
comparison for NCPPB assemblies where both sequences are retained.
Run locally from the repository root with `minimap2` installed:

```bash
python3 scripts/measure_net_illumina_polishing.py --sample NCPPB_2436
python3 scripts/measure_net_illumina_polishing.py
```

Results are written by default to ignored
`short-read-first/local-reports/net_illumina_polishing.tsv`.
The script explicitly marks missing or complex/multicontig alignments
for review; do not interpret missing values as zero. Do not automatically
commit local FASTAs or intermediate alignments. Comparisons quantify
**sequence changes**, not independently established improvements in
accuracy. Validation against the source reads and investigation of
sequencing covariates remain outstanding.

## December 25 NCPPB net-comparison batch: first pass and multicontig extension

First local execution of `scripts/measure_net_illumina_polishing.py`
compared Medaka round 2 versus final Pypolca for 23 NCPPB
assemblies: **13** passed the original single-contig, full-length
alignment requirement and **10** were conservatively marked
`review: multiple_contigs_requires_individual_matching`. This is a
software limitation, *not* evidence of an assembly failure or zero edits.
Reported net **changed bases** from the 13 validated, full-length
comparisons were:

| NCPPB isolate | Changed bases |
|---|---:|
| 2436 | 318 |
| 761 | 66 |
| 2182 | 17 |
| 667 | 8 |
| 4343 | 6 |
| 571 | 5 |
| 1833 | 3 |
| 2445 | 2 |
| 2592 | 2 |
| 4405 | 2 |
| 1786 | 1 |
| 994 | 1 |
| 3374 | 0 |

The script has now been extended to accept multiple contigs **only
when** every pre- and post-polishing contig has a unique, full-length
PAF alignment; contig order and reverse-complementation may differ.
It rejects partial/split/missing/duplicate alignments and leaves such
samples under review. Run the updated script locally, then examine its
full output; this multicontig extension has **not yet been executed**
against the server FASTAs. In particular, circular rotations and
structural differences may require separate alignment logic.

```bash
git pull --ff-only
conda activate genome-alignment
python3 scripts/measure_net_illumina_polishing.py
column -t -s $'\t' short-read-first/local-reports/net_illumina_polishing.tsv
```

The numbers are net sequence differences between stages, not
validated increases in accuracy. The resulting local TSV is ignored by
Git until scientifically checked and explicitly approved for inclusion.

## December 25 follow-up: 22/23 NCPPB net comparisons measured

The user executed the revised full-length one-to-one multicontig comparison on
the local server. **22 of 23** completed successfully. The sole exception was
**NCPPB 2388**, where the Medaka and final Pypolca assemblies each contain
**16 contigs** but minimap2 produced **15 alignments**. This is an unresolved
matching problem, not evidence that its Illumina polishing made no changes.
Diagnose missing/duplicate/short/reordered contigs before attempting any
numerical summary for 2388; do not relax the full-alignment checks blindly.

The directly observed **changed-base** counts, transcribed from the terminal
output, are archived at
[`ncppb_net_illumina_polishing_observed_2026-12-25.tsv`](ncppb_net_illumina_polishing_observed_2026-12-25.tsv).
These 22 results sum to **713 changed bases**, median **3** per genome.
The largest counts are NCPPB 2436 (**318**), NCPPB 2755 (**142**),
NCPPB 2982 (**112**), and NCPPB 761 (**66**). The first three total
572/713 (~80%). These are changed **bases**, not necessarily individual
variant events, and not established error corrections.

Exploratory Spearman correlations, using the 22 available NCPPB records
in `ont_vs_polishing.tsv`, ONT depth estimated as
`ont_filtered_bp / assembly_bp` (not the capped `ont_long_coverage`),
and observed **net changed bases**:

| Relationship | Spearman rho |
|---|---:|
| Approximate ONT depth vs changed bases | -0.197 |
| ONT read N50 vs changed bases | -0.344 |
| Depth vs changed bases, omitting NCPPB 2436 | -0.185 |
| Read N50 vs changed bases, omitting NCPPB 2436 | -0.245 |

These are **descriptive exploratory estimates**, not tests of causality
or statistical significance; the sample is small, counts are skewed,
and sequencing yield is approximately standardized across the project.
They are not independent validation that polishing improved accuracy.
Keep project effects, read length, quality, repeats, and genome length
in view when extending analysis to other batches. We have not yet
independently regenerated the full local TSV or run the updated script
against the Slovenian server assemblies.

Suggested diagnostic for 2388 from repository root:

```bash
BASE=ncppb-dec-26/hybracter-hybrid/processing/complete
PRE="$BASE/medaka_rd_2/NCPPB_2388/consensus.fasta"
POST="$BASE/pypolca/NCPPB_2388/NCPPB_2388_corrected.fasta"
OUT=short-read-first/local-reports/NCPPB_2388
mkdir -p "$OUT"
minimap2 -x asm5 -c --cs=short --secondary=no -t 4 "$PRE" "$POST" \
  > "$OUT/medaka2_vs_pypolca.paf"
echo "=== Pre-polishing contigs ==="
grep '^>' "$PRE"
echo "=== Final contigs ==="
grep '^>' "$POST"
echo "=== PAF contig matches ==="
awk -F '\t' '{print $1,$2,$3,$4,$5,$6,$7,$8,$9}' \
  "$OUT/medaka2_vs_pypolca.paf"
```

Next priorities: resolve the unmapped NCPPB 2388 contig, examine the
22 validated event-level output in the local TSV, replicate compatible
net sequence measurements for Slovenian isolates, and assess accuracy
with evidence independent of the reads used for polishing.

## NCPPB 2388: repeat-mediated alignment ambiguity diagnosed

The user inspected the Medaka 2 and Pypolca FASTAs: both contain 16
contigs with matching identifiers. Minimap2 reports 15 PAF alignments.
In particular, the **5,579-bp final contig `7`** was aligned to
positions **51,422–57,001 of pre-polishing contig `1`**, even though
pre-polishing contig `7` exists. The full contig `1` also aligns.
This is consistent with a duplicated/repeated sequence confusing
the minimap2 target selection; sequence identity of contig `7`
between stages is **not established by the PAF alone**.

To resolve this safely, the script now first identifies contigs whose
names and **entire nucleotide sequences** are identical between the
two FASTAs and excludes them from further alignment. It then aligns
only the remaining, changed contigs, requiring unique end-to-end
matches and complete accounting of both assemblies. This avoids
spuriously mapping a verified unchanged repeated contig to a different
locus. The revised method does not assume that `7` is identical:
if it differs, it remains in the alignment and must still pass all
checks. This update is **not yet verified against the user's local
NCPPB 2388 FASTAs**.

From the repository root run:

```bash
git pull --ff-only
conda activate genome-alignment
python3 scripts/measure_net_illumina_polishing.py --sample NCPPB_2388
python3 scripts/measure_net_illumina_polishing.py
```

The batch command overwrites the prior ignored local output; retain
the published 22-sample observed summary for provenance. Compare
the new counts with the earlier 22 values before treating the
23-sample data as final.
