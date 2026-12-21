# NCPPB_2436 polishing-change hotspot investigation

This optional exploratory workflow examines **approximate comparison-context locations**, not exact variant positions. The source `polishing-analysis/intervals.tsv` was extracted from human-readable Hybracter reports, and the `polypolish` entries are stage-specific. Its first-20-kb concentration must not be assumed to represent the final Medaka2-to-Pypolca net changes.

## Run

From the repository root, after `git pull --ff-only`:

```bash
python3 scripts/investigate_polishing_hotspots.py \
 --intervals polishing-analysis/intervals.tsv \
 --project ncppb-dec-26 \
 --sample NCPPB_2436 \
 --stage polypolish \
 --fasta ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta \
 --out polishing-analysis/NCPPB_2436_polypolish_hotspots.tsv
```

Output: counts of stagewise comparison-context midpoints in 10-kb windows of Medaka2, GC percentage per window, and percentage of 15-mers that occur more than once in the same contig. Repeat/GC metrics are calculated on the Medaka2 reference. This can identify sequence contexts worth inspecting but is not a test of why Polypolish made a change, nor does it show whether the change was correct.

The script checks FASTA contig names. If only one sequence is present, an unequal comparison name can be mapped to it with a **warning**; you must confirm it is the same chromosome and origin. Multiple contigs require exact ID matches. Circular-genome origin offsets or reverse-complemented sequence make these window coordinates non-comparable and should be ruled out explicitly.

## Next: exact net variants and CDS effects

The existing NCPPB `dnadiff` reports were generated under `polishing-analysis/dnadiff-work/ncppb-dec-26/<sample>/`. Use the sample's `medaka2_vs_pypolca.snps` (MUMmer coordinates) to inspect net SNP/indel positions; check whether `dnadiff` identified rotations/rearrangements before interpreting position 1. For predicted gene consequences, annotate both matched FASTAs with identical Prodigal settings and compare homologous loci/protein sequences, not just total CDS counts. SNP/indel calls must be oriented explicitly before associating them with GFF coordinates. Independently inspect read mappings before describing any change as an accuracy improvement.

The 227 SNPs and 74 indel bases for NCPPB_2436 are **genome-wide** aligned differences, not a first-20-kb count. The 60/187 first-20-kb figure refers to a different stagewise comparison-context representation.
