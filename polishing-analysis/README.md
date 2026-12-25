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
