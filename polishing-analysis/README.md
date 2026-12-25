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
