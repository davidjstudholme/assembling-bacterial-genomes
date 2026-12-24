# December 2026 rescue assembly comparison

**Status:** technical triage only; preferred-sequence selections are unchanged.

The 12 December Unicycler runs and seven curated Slovenian variants passed
the locally executed SHA-256 and FASTA-statistics checks on 2026-12-24,
using `scripts/check_dec26_local_availability.py`. The five NCPPB/Murray
rescue assemblies also matched the committed CheckM2 results in
`results/rescue_checkm2_quality.tsv`. Local availability is
machine-specific; the main catalogue intentionally retains empty
`assembly_fasta` fields for these untracked sequence files.

| Isolate | Hybracter complete? | Hybracter bp | Hybracter contigs | Unicycler bp | Unicycler contigs | CheckM2 completeness % | CheckM2 contamination % | Triage |
|---|---|---:|---:|---:|---:|---:|---:|---|
| NCPPB_1106 | No | 158339 | 5 | 6264407 | 303 | 100.0 | 0.56 | Unicycler candidate: severe Hybracter truncation |
| NCPPB_4353 | No | 4785576 | 3 | 4420321 | 582 | 100.0 | 0.12 | Review: discrepancy of 365255 bp; assess contamination, missing sequence, structural differences and read support |
| HA14_1 | No | 3911561 | 12 | 4969898 | 118 | 100.0 | 0.03 | Unicycler candidate: substantial Hybracter truncation |
| HA14_2 | No | 1119466 | 19 | 5096449 | 122 | 100.0 | 0.27 | Unicycler candidate: severe Hybracter truncation |
| LPO1_4 | No | 64529 | 2 | 5071937 | 154 | 100.0 | 0.12 | Unicycler candidate: severe Hybracter truncation |

Lengths and Hybracter status derive from the version-controlled
`assembly_runs.tsv`; Unicycler assembly statistics and checksums derive
from `results/dec26_unicycler_inventory.tsv`; CheckM2 values derive from
`results/rescue_checkm2_quality.tsv`. The local verification results are
**not** committed to Git and must be rerun when the files are moved or
changed.

Important caveats:

- CheckM2 estimated completeness is not evidence of a closed genome.
- A contiguous, incomplete Hybracter assembly is not automatically
  preferable to a fragmented but more complete Unicycler assembly.
- The 365255 bp excess in the NCPPB_4353 Hybracter output is unresolved;
  investigate sequence identity/contamination and read mapping before a
  stronger selection claim.
- The five original Unicycler FASTAs are not tracked in Git, so no
  `assembly_preferences.tsv` entries should refer to them until a
  checksum-verified reproducible sequence-access path exists.
- This review does not supersede the previously submitted NCBI sequences.
- The seven Slovenian filtered variants remain curated derivatives, not
  independent assembly runs.

**Next decision:** implement an explicitly approved, separate local
selection layer for the four strongly supported Unicycler rescue
candidates, and obtain further evidence for NCPPB_4353 before selection.
