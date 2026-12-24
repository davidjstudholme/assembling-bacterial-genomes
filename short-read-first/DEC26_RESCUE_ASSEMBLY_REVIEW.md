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

## NCPPB_4353 genome alignment and Illumina mapping (2026-12-24)

The user performed `minimap2 2.31-r1302 -x asm5` with Hybracter
as reference and Unicycler as query (1,431 PAF lines; 583 primary
alignment records). Union of primary aligned intervals covered
4,408,874 / 4,420,321 bp of Unicycler (99.74%) and
4,408,721 / 4,785,576 bp of Hybracter (92.13%). The Hybracter-only
unaligned interval total was 376,855 bp, spread across 584 intervals;
the largest was 7,467 bp. These are **unmapped-by-this-alignment**
intervals, not proven biological absences.

Fastp paired-end Illumina reads were aligned to the Hybracter assembly
with `minimap2 -ax sr` and `samtools 1.25`. BAM:
`short-read-first/local-reports/NCPPB_4353/illumina_vs_hybracter.bam`
(local, deliberately not tracked). Primary read mapping was 99.78%;
99.35% of paired read records were properly paired. All three reference
contigs had 100% coverage at >=1 read by unfiltered
`samtools coverage`; mean reference depths were 685.1x (40,955 bp),
339.5x (266,158 bp), and 354.2x (4,478,463 bp).

Per-base depth was calculated with
`samtools depth -aa -q 20 -Q 20 -G 0x800` and binned using the union
of primary PAF alignment intervals on the Hybracter reference:

| Reference regions | Bases | Mean Illumina depth | Depth zero | Depth <20x |
|---|---:|---:|---:|---:|
| Aligned to Unicycler | 4,408,721 | 344.3x | 0.49% | 0.96% |
| Not aligned to Unicycler | 376,855 | 133.9x | 8.00% | 32.31% |

On `contig00003`, aligned segments averaged 341.9x versus 134.8x
in unaligned segments. This substantial depth discrepancy means the
extra Hybracter sequence is **not yet substantiated** merely by its
presence in the assembly. Filtered depth zero does not equal absence
of any read: low mapping/base quality and repetitive sequence can
create apparent deficits. The unaligned set is also not necessarily
absent from Unicycler: alignment sensitivity and repeat resolution
need evaluation.

**Decision unchanged:** NCPPB_4353 remains in review. Next assess
long-read support for these intervals with the local ONT filtered
reads, preferably reporting stratified Illumina and ONT depth and
breakpoint support before recommending a preferred assembly.

### ONT read support for NCPPB_4353 unaligned intervals

The user independently mapped 17,659 filtered/trimmed ONT reads with
`minimap2 2.31-r1302 -ax map-ont`, then sorted and indexed the BAM using
`samtools 1.25`. All primary reads mapped; three Hybracter contigs each had
100% positions covered at >=1 read in unfiltered `samtools coverage`.
Mean ONT depth was 1,213.6x on `contig00001`, 86.9x on
`contig00002`, and 90.8x on `contig00003`.

Using `samtools depth -aa -q 10 -Q 20 -G 0x900` and the same primary
PAF intervals (not an independent definition of absence):

| Hybracter region | Positions | ONT mean depth | ONT zero-depth | ONT <10x |
|---|---:|---:|---:|---:|
| Aligned to Unicycler | 4,408,721 | 97.4x | 0.00% | 0.00% |
| Unaligned to Unicycler | 376,855 | 88.1x | 0.00% | 0.00% |
| Chromosome-sized `contig00003`, aligned | 4,123,402 | 90.0x | 0.00% | 0.00% |
| Chromosome-sized `contig00003`, unaligned | 355,061 | 87.9x | 0.00% | 0.00% |

In contrast, filtered Illumina coverage on `contig00003` fell from
341.9x in aligned regions to 134.8x in unaligned regions. This supports
the presence of the Hybracter-only reference sequence in the ONT
dataset; it argues against a wholesale lack of read support, but
**does not demonstrate correctly assembled junctions, copy number,
or sequence accuracy**. The ONT reads were themselves assembly input,
so they are not independent evidence of the Hybracter workflow.
NEXT: count well-mapped ONT alignments spanning the major unaligned
intervals with sufficient sequence on both flanks, and inspect
Illumina mismatches, soft clipping and coverage at their boundaries.
No preference change is justified by depth alone.

### NCPPB_4353: ONT alignment spanning support for major Hybracter-only regions

The user examined the 20 largest reference intervals not covered by
primary `minimap2 -x asm5` Unicycler alignments. The spanning test
used primary, MAPQ >=20 ONT alignments (`samtools view -F 2304 -q 20`),
required at least 500 reference bp on either side of each interval,
and rejected alignments containing reference deletions/skips of
>=100 bp overlapping the interval. (The test does not exclude all
small indels, poor local sequence identity, or breakpoint artefacts.)

**All 19 internal intervals passed**, each with 59–83 qualifying
spanning ONT alignments. The largest interval, on `contig00003`
at 2,750,475–2,757,942 (zero-based half-open, 7,467 bp), was
spanned by 59 alignments. The interval at the contig start
(`contig00003:0–6,772`) returned zero by construction: there is
no upstream reference flank for the 500 bp requirement. This
is **not** evidence of missing ONT support. A separate terminal-region
or circular-boundary analysis would be required.

**Interpretation:** substantial ONT depth and multiple long-read
alignments extending across the largest internal regions strengthen
the case that the Hybracter-only reference sequence is biologically
represented. The low Illumina mapping-quality-filtered depth in
these regions remains unresolved. Hybracter is now a **strong
candidate** for NCPPB_4353, despite `Complete=False`, but this
does not prove correctness of every nucleotide, circularity, or
all possible rearrangements. Continue to retain both assemblies and
do **not** silently promote this run in `assembly_preferences.tsv`
without a documented preference decision.
