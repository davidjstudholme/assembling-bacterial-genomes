# Contribution of Illumina short-read polishing after ONT assembly

**Briefing for Paul, Sequencing Facility — 21 December 2026**

## Purpose and method

Hybracter first assembles the ONT reads and polishes with Medaka, then uses Illumina paired-end reads for Polypolish and Pypolca. We compared the second Medaka chromosome consensus against the final Pypolca chromosome consensus in the December 2026 Slovenian project, using existing sequence alignment QC. This tests whether Illumina changed the consensus; it is not a definitive comparison of independently optimised ONT-only and hybrid protocols.

## Slovenian isolates (si-dec-2026)

Source: si-dec-2026/polishing-qc/results-all/pairwise_changes.tsv (23 samples).

| Measure | Observation |
|---|---:|
| Chromosome assemblies compared | 23 |
| Net sequence altered by Illumina stages | 18 |
| Unchanged chromosomes | 5 |
| Net nucleotide substitutions | 7 |
| Net insertion events (bases) | 1 (1) |
| Net deletion events (bases) | 24 (43) |
| Total net sequence edit events | 32 |
| ALE read-support score improved / decreased / unchanged | 17 / 1 / 5 |

Polypolish produced changes in 17 samples; Pypolca changed seven relative to the Polypolish result. Deletions predominate. Sample 20 had seven substitutions and a single-base insertion, unlike most isolates. Sample 28 had a less favourable ALE score after polishing; inspect it before claiming universal improvement. These measurements principally concern chromosome sequences; plasmids require separate comparisons.

## NCPPB isolates (ncppb-dec-26)

The tracked GitHub snapshot has 23 complete and 2 incomplete assemblies but does not contain the Hybracter comparison reports or intermediate stage FASTAs, so a reliable NCPPB polishing total is not yet available. The reusable summariser in scripts/summarise_hybracter_polishing.py can extract stage counts from the original Hybracter results on the server. Complete net-alignment and read-support QC should follow the Slovenian method.

## Interpretation and recommendation

Illumina does contribute additional, usually small modifications to the chromosome consensus after ONT/Medaka polishing, and most observed Slovenian edits coincide with improved ALE read-support scores. This is evidence of added sequence refinement, especially involving small indels, **not proof of the actual error rate or of the cost-effectiveness of hybrid sequencing for every isolate**.

A rigorous decision on whether to sequence Illumina reads routinely requires paired ONT-only versus hybrid runs (same isolates and comparable computational workflows), an independent high-confidence reference or validation, plus accuracy, gene-frame integrity, plasmid recovery, sequencing cost and turnaround time. In the meantime, the current data support retaining Illumina for applications where small base-level errors matter, while evaluating which isolates might need it.

**Reproducibility:** docs/hybracter-polishing-qc.md and the existing si-dec-2026/polishing-qc/results-all QC outputs.
