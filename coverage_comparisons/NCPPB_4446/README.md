# Assembly validation: Xanthomonas dyei NCPPB 4446

## Objective

Investigate an approximately 18 kb discrepancy between two
Hybracter genome assemblies of NCPPB 4446 generated using
different sequencing depths, and determine which assembly
should be retained for downstream comparative genomics.

Investigation completed: 11 December 2026.

## Assemblies compared

| Assembly | Chromosome length (bp) |
|---|---:|
| hybracter-hybrid-shallow-coverage | 5,414,980 |
| hybracter-hybrid-misc2 | 5,433,197 |

Both assemblies comprise a single circular chromosome.

The assemblies were compared using MUMmer/NUCmer.
The shared aligned sequences exhibited 99.99% nucleotide
identity, with no detected SNPs.

An 18,224 bp region in the longer assembly
(chromosome00001:2572499-2590722; 1-based inclusive)
was absent from the shorter assembly.

The net difference in chromosome lengths was 18,217 bp.

The additional region has a GC content of 62.79%.
Annotation using Prokka identified 16 predicted CDSs.

![Predicted coding sequences in the additional region](region_annotation.svg)

*Figure 1. Predicted CDS coordinates and strand from the [Prokka GFF](annotation/NCPPB_4446_region.gff). Labels indicate predictions, not experimentally validated functions.*

## Raw sequencing data

BioProject: PRJNA1437458
BioSample: SAMN56511376

- Illumina NovaSeq X: SRR37629082
- Oxford Nanopore PromethION: SRR37789899

FASTQ files were downloaded from ENA and verified against
the published MD5 checksums.

The Nanopore dataset comprised 286,786 reads totalling
1,649,196,846 bases, with a read N50 of 9,346 bp.

Raw FASTQ files are not retained in Git.

## Read mapping

Software versions:

- minimap2 2.31-r1302
- samtools 1.25
- mosdepth 0.3.3
- SeqKit 2.14.0
- Python 3.12.3

Reads were mapped to the longer assembly using minimap2
with the map-ont and sr presets for Nanopore and Illumina
reads, respectively.

Primary read mapping percentages:

- Nanopore: 99.86%
- Illumina: 99.66%

## Sequencing coverage

Mean coverage was calculated using mosdepth, excluding
alignments with MAPQ below 20 and flags matching 3844.

| Region | Nanopore depth | Illumina depth |
|---|---:|---:|
| Entire chromosome | 293.25 | 372.20 |
| Upstream 10 kb | 303.82 | 370.16 |
| Additional 18,224 bp | 283.31 | 351.79 |
| Downstream 10 kb | 260.00 | 328.34 |
| Entire local region | 282.57 | 350.46 |

Coverage of the additional region corresponded to 96.6%
and 94.5% of the chromosome-wide mean Nanopore and
Illumina depths, respectively.

These results support the presence of the region at
approximately normal chromosomal copy number.

![Mean Nanopore and Illumina coverage by region](regional_coverage.svg)

*Figure 2. Mean sequencing depth in the longer chromosome and the three local intervals, from [regional coverage measurements](coverage/regional_coverage.tsv). Bars show regional averages, not basewise coverage.*

## Nanopore spanning-read evidence

Primary alignments with MAPQ >= 30 were screened for
support across the boundaries of the additional region.

The screening required at least 2 kb of reference span
on either side of the relevant boundary and excluded
alignments containing individual deletions or reference
skips of 500 bp or greater.

- Upstream boundary: 153 reads.
- Downstream boundary: 114 reads.
- Entire additional region: 6 reads.

These categories are not mutually exclusive.

All six full-length spanning reads had MAPQ 60,
alignment identities exceeding 99.5%, and no individual
deletion exceeding 12 bp.

| Read accession | Alignment identity (%) |
|---|---:|
| SRR37789899.162246 | 99.526 |
| SRR37789899.263293 | 99.698 |
| SRR37789899.255222 | 99.777 |
| SRR37789899.192328 | 99.713 |
| SRR37789899.194982 | 99.699 |
| SRR37789899.128680 | 99.776 |

![Six full-length Nanopore alignment spans](spanning_reads.svg)

*Figure 3. Reference alignment spans of the six full-length reads, from [spanning-read results](mapping/nanopore.spanning_reads.tsv). Small indels are not displayed.*

## Testing the shorter assembly

The shorter chromosome was rotated to position its original
end-to-start junction internally, between positions
2707490 and 2707491.

Nanopore reads were mapped to the rotated chromosome.

Six primary alignments with MAPQ >= 30 extended at least
2 kb either side of this junction.

All six corresponded to the reads spanning the additional
region in the longer assembly.

Each contained a large insertion relative to the shorter
assembly:

| Read accession | Insertion length (bp) |
|---|---:|
| SRR37789899.162246 | 18211 |
| SRR37789899.263293 | 18207 |
| SRR37789899.255222 | 18228 |
| SRR37789899.192328 | 18227 |
| SRR37789899.194982 | 18210 |
| SRR37789899.128680 | 18215 |

No clean spanning alignments were identified across the
shorter assembly's junction under the screening criteria
of MAPQ >= 30, at least 2 kb of reference span on either
side, and no individual insertion, deletion or reference
skip of 500 bp or greater.

## Origin of the discrepancy

The Flye assembly log from 25 March 2026 reported:

- Read sequence available during graph construction:
  44,800,670 bp.
- Mean coverage: 8x.
- Number of assembled contigs: 1.
- Total assembly length: 5,415,087 bp.

The final shallow Hybracter assembly was 5,414,980 bp,
a net reduction of only 107 bp relative to the Flye output.

This suggests that the major sequence deficit originated
during the initial long-read assembly rather than during
subsequent hybrid polishing.

The precise mechanism was not investigated further.
The original Flye intermediate sequence was not examined,
so the exact stage at which this particular region was
lost has not been definitively established.

## Conclusion and assembly selection

The presence and chromosomal placement of the additional
18,224 bp region are strongly supported by both sequencing
coverage and individual Nanopore reads.

The omission from the shallow assembly is therefore
interpreted as an assembly artefact.

No evidence supporting the alternative shorter structure
was identified under the mapping and screening criteria
used, although rare structural variants cannot be excluded.

**Retain the 5,433,197 bp chromosome from
hybracter-hybrid-misc2 for downstream comparative genomics.**

The shallow assembly should not be used as the preferred
representative genome for NCPPB 4446.

The investigation is considered complete for the purposes
of assembly quality control.
