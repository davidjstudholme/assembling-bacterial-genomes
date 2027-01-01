# NCPPB 2228 chromosome rescue

Date: 1 January 2027

## Background

- Recorded organism: Xanthomonas axonopodis pv. biophyti
- BioProject: PRJNA742925
- BioSample: SAMN42280121
- Submission: SUB16687078
- NCBI response deadline: 27 January 2027

GenBank queried chromosome circularity. The original Hybracter
assembly has been preserved, and Fix submission access requested.

## Sequencing and original assemblies

Illumina run SRR29694609 provided 2,184,317 read pairs.
Nanopore run SRR30018466 provided 39,979 reads, totalling
113,279,867 bp, with read N50 7,626 bp.

Reads were recovered using SRA Toolkit v3.1.1.

The original Hybracter assembly comprised 5,033,642 bp
in three contigs. The Unicycler v0.5.1 Illumina-only
assembly comprised 4,917,423 bp in 107 contigs.

## Terminal redundancy and rescue

Minimap2 v2.24-r1122 identified a direct terminal overlap
of 1,259 matching bases in 1,263 alignment columns.

Unicycler contig 1 (503,451 bp) independently bridged both
chromosome termini. Raw Illumina coverage across the corresponding
4 kb region averaged 203.64x, with minimum 117x and no uncovered bases.

The initial 218 bp of the Hybracter chromosome were low-complexity
dinucleotide repeats with very weak high-quality read support.
217 of these positions lacked high-quality Illumina coverage.

Two exact and unique 101 bp sequence anchors were used to define
the replacement patch.

Zero-based half-open coordinates:

- Original left cut: 4948396
- Original right cut: 2095
- Unicycler contig 1 patch: [148850, 151300)
- Removed terminal sequence: 3931 bp
- Inserted sequence: 2450 bp
- Net reduction: 1481 bp

The temporarily rotated candidate was constructed as:

original[1000000:4948396] +
unicycler_contig_1[148850:151300] +
original[2095:1000000]

The two plasmids were not modified.

![NCPPB 2228 terminal replacement schematic](terminal_replacement.svg)

*Figure: terminal replacement guided by short-read assembly. Schematic, not to scale; reliable full-junction Nanopore spanning evidence remains inconclusive.*

## Validation

Unicycler contig 1 aligned continuously to the corrected chromosome
with 100% query coverage and 99.984% identity.

Across the 3,450 bp patched region and flanks:

| Metric | Illumina | Nanopore |
|---|---:|---:|
| Mean depth | 207.69 | 9.22 |
| Minimum depth | 117 | 1 |
| Uncovered positions | 0 | 0 |

No Illumina variants were called by the applied haploid bcftools
variant screen.

One unusual Nanopore read, SRR30018466.17068, produced two
oppositely oriented alignments with approximately 59.5% identity.
These were not accepted as reliable independent spanning evidence.

Circular topology is therefore inferred from complementary
assembly and mapping evidence, not conclusively demonstrated
by a reliable Nanopore read spanning the full repaired region.

## Final orientation and assembly

Dnaapler v1.4.0 identified a 442 amino acid DnaA alignment,
with 100% coverage and 99.55% identity.

The chromosome was reverse-complemented and rotated to dnaA.
Exact sequence equivalence modulo circular rotation and reverse
complement was verified.

Both plasmid sequences were verified as unchanged.

| Replicon | Original bp | Curated bp |
|---|---:|---:|
| Chromosome | 4950232 | 4948751 |
| Plasmid 1 | 62800 | 62800 |
| Plasmid 2 | 20610 | 20610 |
| Total | 5033642 | 5032161 |

CheckM2 v1.1.0 estimated 100% completeness and 0.08% contamination
for both hybrid assembly versions.

Whole-genome Illumina primary mapping and proper-pair percentages
remained essentially unchanged at 99.36% and 88.81%, respectively.

## Provenance

Curated FASTA: NCPPB_2228_curated_dnaa.fasta

File SHA256:
994208409678d83e7aaea5ee946028c4e289603925e25486dd7dfb452d00baff

Sequence-content SHA256:
9be35d762229ba5cb60a0030d4e9cfe8e27ed8e7e0496e7dc0149c480e1636b2

[Archived assemblies](../../short-read-first/chromosome-rescue/NCPPB_2228/archived_assemblies/manifest.tsv)

Supporting checksums, patch coordinates, alignments, read-mapping
statistics and CheckM2 reports are retained in evidence/.

## Submission handover

A curated replacement was prepared locally on 1 January 2027.
Await reopening of Fix submission for SUB16687078.
No replacement upload, accession assignment or public release
has been confirmed.

No taxonomic reassignment was made during this curation.
