# Whole-assembly ONT-to-hybrid net differences with MUMmer

Hybracter retains intermediate chromosome FASTAs for NCPPB project 12388 under `hybracter-hybrid/processing/complete/medaka_rd_2/<sample>/consensus.fasta` and final Pypolca assemblies under `.../pypolca/<sample>/<sample>_corrected.fasta`. Check the actual Medaka-2 path before running; the script explicitly flags missing files.

## Dependencies and commands

Use an environment where `dnadiff` from MUMmer is installed (`command -v dnadiff`). If necessary, install MUMmer4 in a dedicated conda environment. From the repository root:

```bash
python3 scripts/compare_hybracter_net_edits.py ncppb-dec-26 --limit 1
python3 scripts/compare_hybracter_net_edits.py ncppb-dec-26
```

The script writes `polishing-analysis/ncppb_net_dnadiff.tsv` and detailed MUMmer files under `polishing-analysis/dnadiff-work/`. Do not commit large intermediates. Confirm `.gitignore` excludes `polishing-analysis/dnadiff-work/` before any `git add .`. Inspect the TSV for missing files, low alignment coverage, multi-contig disagreements or unexpectedly large counts, and check any `.report` and `.1coords` files.

### Important interpretation rules

- Reference = ONT-only Medaka2 stage; query = final hybrid-polished Pypolca stage. **This is not an independently reassembled ONT-only benchmark.**
- `TotalSNPs` is a whole-assembly aligned SNP count; `TotalIndels` counts single-nucleotide indels (indel bases), **not** distinct insertion/deletion events. Both are based on MUMmer's one-to-one alignments and must be checked for extensive coverage.
- Multi-contig/plasmid changes, differences in circular chromosome origin, rearrangements and repeated sequence can produce alignment artefacts or incomplete alignments. Even >99% alignment is not proof that every mismatch is meaningful. Compare with the existing Hybracter difference-block reports and structural annotation.
- Do not claim a polishing difference is a correction unless independently supported by reads/truth. Report `dnadiff` counts separately from 300 displayed comparison blocks in NCPPB_2436.
- For future projects, edit no hardcoded sample IDs: `hybracter_summary.tsv` enumerates complete assemblies. The workflow remains cautious about assemblies marked incomplete.

### Follow-up for Paul's report

After obtaining NCPPB alignment-based counts, join the derived results to `polishing-analysis/dorado_read_quality.tsv` and repeat the per-project ONT N50/Q-score analyses. Include outlier sensitivity and inspect NCPPB_2436's first 20 kb for possible circular rotation or alignment artefacts. Benchmark on independently validated data before making cost-effectiveness claims.

Documentation of dnadiff report fields: https://mummer4.github.io/manual/manual.html