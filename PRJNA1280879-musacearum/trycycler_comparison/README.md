# Exact comparison of Trycycler and Hybracter assemblies

Five isolates of Xanthomonas vasicola pv. musacearum use the same original SRA run identifiers in both workflows, as recorded in [Hybracter input CSV](../hybracter.csv) and [Trycycler read retrieval commands](https://github.com/davidjstudholme/xvm-genome-assembly/blob/5c1a682680bcaeb5dc5ba7cd708a5f5b94f400e2/01_reads/commands.txt).

## Results

All seven stored final replicons match exactly, allowing circular rotation or reverse complementation. Total sequence compared: 24012946 bp.

| Isolate | Trycycler cluster | Hybracter record | Length (bp) | Exact match |
|---|---|---|---:|---|
| NCPPB 2005 | 001 | chromosome00001 | 4781166 | Yes |
| NCPPB 2251 | 001 | chromosome00001 | 4793408 | Yes |
| NCPPB 4379 | 001 | chromosome00001 | 4788122 | Yes |
| NCPPB 4379 | 007 | plasmid00001 | 42259 | Yes |
| NCPPB 4381 | 001 | chromosome00001 | 4788164 | Yes |
| NCPPB 4395 | 001 | chromosome00001 | 4777576 | Yes |
| NCPPB 4395 | 002 | plasmid00001 | 42251 | Yes |

The compared snapshots are [Hybracter repository commit 629c8ea](https://github.com/davidjstudholme/assembling-bacterial-genomes/tree/629c8ea1b09489e869a2c665f8273ee8aed90448/PRJNA1280879-musacearum) and [Trycycler repository commit 5c1a682](https://github.com/davidjstudholme/xvm-genome-assembly/tree/5c1a682680bcaeb5dc5ba7cd708a5f5b94f400e2). FASTA records were parsed, uppercased, stripped of line wrapping and tested for equal length and membership in the doubled forward or reverse-complement sequence. Each matched pair is unique. All Hybracter records are labelled circular. These are exact sequence comparisons, not ANI estimates. The plasmid labels are those in Hybracter, not an independent biological classification.

The result establishes equivalence of stored products, not independent convergence of the workflows or identical preprocessing. The recorded Hybracter commands and logs document assembly and polishing, but provenance of the stored final files should be checked before making a benchmarking claim.

## Reproduce

Clone the companion repository alongside this repository and check out the pinned commits above (or use worktrees). From the central repository root:

```bash
python3 scripts/compare_xvm_assemblies.py --hybracter-root . --trycycler-root ../xvm-genome-assembly > xvm_comparison.tsv
```

Compare the output with [results.tsv](results.tsv). The script does not modify inputs.
