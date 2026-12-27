# Polishing comparison summary

## Cross-project research synthesis (26 December 2026)

See [**Illumina augmentation: 46-genome results, structural diagnostic hypotheses and roadmap**](ILLUMINA_AUGMENTATION_SYNTHESIS_2026-12-26.md).
This distinguishes *net nucleotide changes* from *verified improvements in accuracy* and *read-supported structural diagnostics*. Across the existing 46 complete-hybrid genomes, the median Medaka2-to-Pypolca change is **3 bases**, **36/46** have at most **5** changes, and five outliers account for **742/868 (85.5%)** changed bases. Only the NCPPB 2436 structural issue has been investigated in detail so far; other outliers are not yet classified as structural errors.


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

## December 25 follow-up: 22/23 NCPPB net comparisons measured

The user executed the revised full-length one-to-one multicontig comparison on
the local server. **22 of 23** completed successfully. The sole exception was
**NCPPB 2388**, where the Medaka and final Pypolca assemblies each contain
**16 contigs** but minimap2 produced **15 alignments**. This is an unresolved
matching problem, not evidence that its Illumina polishing made no changes.
Diagnose missing/duplicate/short/reordered contigs before attempting any
numerical summary for 2388; do not relax the full-alignment checks blindly.

The directly observed **changed-base** counts, transcribed from the terminal
output, are archived at
[`ncppb_net_illumina_polishing_observed_2026-12-25.tsv`](ncppb_net_illumina_polishing_observed_2026-12-25.tsv).
These 22 results sum to **713 changed bases**, median **3** per genome.
The largest counts are NCPPB 2436 (**318**), NCPPB 2755 (**142**),
NCPPB 2982 (**112**), and NCPPB 761 (**66**). The first three total
572/713 (~80%). These are changed **bases**, not necessarily individual
variant events, and not established error corrections.

Exploratory Spearman correlations, using the 22 available NCPPB records
in `ont_vs_polishing.tsv`, ONT depth estimated as
`ont_filtered_bp / assembly_bp` (not the capped `ont_long_coverage`),
and observed **net changed bases**:

| Relationship | Spearman rho |
|---|---:|
| Approximate ONT depth vs changed bases | -0.197 |
| ONT read N50 vs changed bases | -0.344 |
| Depth vs changed bases, omitting NCPPB 2436 | -0.185 |
| Read N50 vs changed bases, omitting NCPPB 2436 | -0.245 |

These are **descriptive exploratory estimates**, not tests of causality
or statistical significance; the sample is small, counts are skewed,
and sequencing yield is approximately standardized across the project.
They are not independent validation that polishing improved accuracy.
Keep project effects, read length, quality, repeats, and genome length
in view when extending analysis to other batches. We have not yet
independently regenerated the full local TSV or run the updated script
against the Slovenian server assemblies.

Suggested diagnostic for 2388 from repository root:

```bash
BASE=ncppb-dec-26/hybracter-hybrid/processing/complete
PRE="$BASE/medaka_rd_2/NCPPB_2388/consensus.fasta"
POST="$BASE/pypolca/NCPPB_2388/NCPPB_2388_corrected.fasta"
OUT=short-read-first/local-reports/NCPPB_2388
mkdir -p "$OUT"
minimap2 -x asm5 -c --cs=short --secondary=no -t 4 "$PRE" "$POST" \
  > "$OUT/medaka2_vs_pypolca.paf"
echo "=== Pre-polishing contigs ==="
grep '^>' "$PRE"
echo "=== Final contigs ==="
grep '^>' "$POST"
echo "=== PAF contig matches ==="
awk -F '\t' '{print $1,$2,$3,$4,$5,$6,$7,$8,$9}' \
  "$OUT/medaka2_vs_pypolca.paf"
```

Next priorities: resolve the unmapped NCPPB 2388 contig, examine the
22 validated event-level output in the local TSV, replicate compatible
net sequence measurements for Slovenian isolates, and assess accuracy
with evidence independent of the reads used for polishing.

## NCPPB 2388: repeat-mediated alignment ambiguity diagnosed

The user inspected the Medaka 2 and Pypolca FASTAs: both contain 16
contigs with matching identifiers. Minimap2 reports 15 PAF alignments.
In particular, the **5,579-bp final contig `7`** was aligned to
positions **51,422–57,001 of pre-polishing contig `1`**, even though
pre-polishing contig `7` exists. The full contig `1` also aligns.
This is consistent with a duplicated/repeated sequence confusing
the minimap2 target selection; sequence identity of contig `7`
between stages is **not established by the PAF alone**.

To resolve this safely, the script now first identifies contigs whose
names and **entire nucleotide sequences** are identical between the
two FASTAs and excludes them from further alignment. It then aligns
only the remaining, changed contigs, requiring unique end-to-end
matches and complete accounting of both assemblies. This avoids
spuriously mapping a verified unchanged repeated contig to a different
locus. The revised method does not assume that `7` is identical:
if it differs, it remains in the alignment and must still pass all
checks. This update is **not yet verified against the user's local
NCPPB 2388 FASTAs**.

From the repository root run:

```bash
git pull --ff-only
conda activate genome-alignment
python3 scripts/measure_net_illumina_polishing.py --sample NCPPB_2388
python3 scripts/measure_net_illumina_polishing.py
```

The batch command overwrites the prior ignored local output; retain
the published 22-sample observed summary for provenance. Compare
the new counts with the earlier 22 values before treating the
23-sample data as final.

## Final NCPPB net-polishing batch (23/23 comparisons complete)

On 25 December 2026 the user reran the updated script against the
server-side Hybracter stage FASTAs. All **23/23 complete NCPPB hybrid
assemblies** passed the audited full-length comparison, including
**NCPPB 2388 (104 changed bases)** after exact unchanged contigs
were separated before minimap2 mapping. All earlier 22 reported
changed-base counts were unchanged. The confirmed terminal outputs
are archived in
[`ncppb_net_illumina_polishing_observed_2026-12-25.tsv`](ncppb_net_illumina_polishing_observed_2026-12-25.tsv).

Aggregate: **817 net changed bases** over the 23 genomes; median
**3 bases** per genome. Two had zero changes, twelve had 1–5,
and the four highest NCPPB 2436 (318), 2755 (142), 2982 (112),
2388 (104) contributed **676/817 (82.7%)**.

Exploratory Spearman correlations calculated from this complete
23-genome changed-base table joined to
`polishing-analysis/ont_vs_polishing.tsv`:

| Quantity vs net changed bases | Spearman rho |
|---|---:|
| Nominal filtered ONT depth (`ont_filtered_bp / assembly_bp`) | -0.212 |
| ONT read N50 | -0.287 |

No significance claim or causal interpretation is justified here.
The nominal depth metric is not empirical mapped depth, and
genome length/read length/batch/error characteristics may confound
association. Stage-level difference blocks and net changed bases
remain distinct quantities. These comparisons **do not establish
which edits improve biological accuracy**.

### Next: replicate on Slovenian hybrid assemblies

The script takes a project directory and independent output location.
Assuming the retained FASTAs use the corresponding Hybracter
`processing/complete` layout, run:

```bash
python3 scripts/measure_net_illumina_polishing.py \
  --project si-dec-2026 \
  --out short-read-first/local-reports/si_net_illumina_polishing.tsv
```

Review all sample statuses and compare against the earlier Slovenian
net-edit estimates (32 across 23 complete assemblies). Differences
between published previous `net_illumina_edits` and new
`changed_bases` can reflect different units (events vs bases) or
comparison methods. Do not overwrite the NCPPB local output when
running the Slovenian batch.

Further roadmap: combine per-genome net changed bases and aligned
event counts with uncapped ONT depth/N50; explore models accounting
for genome size and sequencing batch; independently evaluate the
correctness of edits with read-alignment/consensus evidence and
coding-sequence checks rather than equating every edit with an error
correction.

## Completed cross-project net Illumina polishing assessment: 46 genomes

On 25 December 2026, the user ran the same
`scripts/measure_net_illumina_polishing.py` method on all
**23 complete Slovenian hybrid assemblies**, producing **23/23
`full_alignment`** results. Results from this terminal execution were
transcribed into
[`slovenia_net_illumina_polishing_observed_2026-12-25.tsv`](slovenia_net_illumina_polishing_observed_2026-12-25.tsv).
The NCPPB dataset already had **23/23** full-length results. A joined
dataset retaining source project/sample identity, the net changed-base
count, the former Slovenian net event count, and ONT QC metrics is now
available at
[`hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv`](hybrid_net_illumina_polishing_46_genomes_2026-12-25.tsv).

| Measurement | NCPPB (n=23) | Slovenia (n=23) |
|---|---:|---:|
| Net changed bases, sum | 817 | 51 |
| Median per genome | 3 | 3 |
| Zero changed bases | 2 | 5 |
| Maximum per genome | 318 (2436) | 8 (20) |
| Spearman rho: nominal ONT depth vs net changed bases | -0.212 | -0.048 |
| Spearman rho: ONT read N50 vs net changed bases | -0.287 | -0.097 |

The earlier Slovenian `ont_vs_polishing.tsv` recorded **32 net
variant events**, compared with the newer **51 affected nucleotide
bases**: event counts and affected-base counts are different units.
Thirteen Slovenian samples have unequal numerical values in these
columns. The reported data are compatible with multi-base indels,
but exact event counts from the new script's local detailed TSV
have not yet been reconciled independently with the previous
event-count pipeline. Do not label the old 32 as confirmed new-script
events without that check.

### Limitations and next research stages

1. `net_changed_bases` is the direct Medaka2-to-Pypolca sequence
   difference, **not a verified number of corrected sequencing errors**.
   It does not quantify effects of earlier ONT-based Medaka polishing
   or separate the Polypolish and Pypolca contributions.
2. `nominal_ont_depth_x` divides per-sample filtered ONT bases by
   assembled genome size; this is **not independently mapped ONT
   depth** and should not be conflated with the capped depth column
   in the original Hybracter summary.
3. Zero-inflated, heavily skewed counts, an unusually narrow
   Slovenian depth range, and sequencing-batch and genome-composition
   differences make simple pooled correlations scientifically
   unpersuasive. Keep stratified analyses and inspect NCPPB outliers
   (2436, 2755, 2982, 2388) individually. Consider effects per
   megabase, ONT read N50/quality, mapped depth and interval context,
   with formal statistical testing and sensitivity analyses.
4. To quantify actual improvement, seek independent support for
   changed alleles/indels, for example held-out Illumina reads,
   orthogonal sequencing, high-confidence mapping evidence,
   and coding-frame integrity. Same reads used for polishing
   cannot provide wholly independent validation.
5. Check whether additional complete hybrid runs outside these two
   groups also have retained Medaka2 and final Pypolca assemblies
   before describing this as a study of *every* hybrid genome in the
   full assembly catalogue.

The joined table uses **final assembly size** for changed bases per
Mb. This differs marginally from the original script's pre-polishing
length denominator. All results here refer only to the 46 analysed
complete hybrids. Do not upload raw FASTAs or local read alignments
to GitHub.

## NCPPB 2436: initial polishing-accuracy investigation (25 December 2026)

The 46-genome work establishes **how much changed** but not whether
the changes corrected real errors. We begin a site-level assessment
with NCPPB 2436 (234 substitutions, 24 insertions/47 inserted bases,
20 deletions/37 deleted bases = **278 events affecting 318 bases**).
The original single whole-contig PAF is retained only on the server.

New script:
[`scripts/extract_polishing_variants.py`](../scripts/extract_polishing_variants.py).
It parses the pre-existing full-length Medaka2-versus-Pypolca PAF
`cs` tag, checks each operation against both input FASTAs, produces
a variant-event TSV in Medaka2 **0-based half-open coordinates** and
BED windows with 25-bp flanks (merged when overlapping). For a
reference-relative insertion, `start0 == end0` is a between-base
coordinate. The TSV's `pypolca_start0` tracks the query coordinate
before the edit. These are **not VCF files** and contain **no
judgement of allele correctness**.

Run from the repo root:

```bash
git pull --ff-only
conda activate genome-alignment
python3 scripts/extract_polishing_variants.py \
  --paf short-read-first/local-reports/NCPPB_2436/medaka2_vs_pypolca.paf \
  --pre ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta \
  --post ncppb-dec-26/hybracter-hybrid/processing/complete/pypolca/NCPPB_2436/NCPPB_2436_corrected.fasta \
  --out-prefix short-read-first/local-reports/NCPPB_2436/illumina_net
```

Expected: **278 events, 318 changed bases**, and locally generated
`illumina_net.variants.tsv` and `illumina_net.windows.bed`.
The latter can restrict mapping/pileup assessment to loci of interest,
but beware soft clips, homopolymers, strand biases, mapping-quality
effects, and reference-biased alignments. Reads used to polish are
**not independent validation**. Read-depth and indel-correctness
checks must interpret multibase indels and local repeat contexts
carefully; do not equate an alignment mismatch rate with truth.

**Next diagnostic before new mapping:** establish whether coordinate-
compatible Illumina BAM/BAI files already exist for NCPPB 2436
and check disk space/tool versions, rather than generating a second
large alignment by default. Only BAMs against the **Medaka2 reference**
can be queried directly with the Medaka2-coordinate BED. A BAM mapped
against final Pypolca requires its own correctly transformed loci.
Use local ignored reports; do not commit BAMs, FASTAs, FASTQs or reads.

Roadmap: read support for Medaka vs Pypolca alleles across all events,
variant-class and sequence-context stratification; identify likely
frameshift corrections and differences in coding-sequence integrity;
then extend validated analysis to other NCPPB outliers and smaller
Slovenian polishing sets. Distinguish internal concordance with
Illumina data from validation with orthogonal evidence.

## NCPPB 2436: validated variant coordinates and input check

On 25 December 2026, the user ran
`scripts/extract_polishing_variants.py` against the existing single
full-length Medaka2-versus-Pypolca alignment and both actual FASTAs.
The script confirmed **234 substitutions, 24 insertion events
(47 bases), 20 deletion events (37 bases)**, totalling **278 net
events affecting 318 bases**, and produced **180 merged windows**
with 25-bp flanks around the events. Outputs are local:
`short-read-first/local-reports/NCPPB_2436/illumina_net.variants.tsv`
and `illumina_net.windows.bed`; these are not committed.

The user searched `ncppb-dec-26/hybracter-hybrid/processing` for
BAM/CRAM files matching `2436|polypolish|pypolca`; none were found
in that search. Available resources: **242 GB free on /data**,
samtools **1.25**, minimap2 **2.31-r1302**, and `bcftools`
at `/usr/bin/bcftools`. Absence from this scoped search does
not exclude reusable alignments elsewhere.

Next reproducible step: map Hybracter-filtered paired Illumina reads
(`processing/qc/fastp/NCPPB_2436_{1,2}.fastq.gz`) to
`processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta`
using minimap2 `-ax sr`, sort and index with samtools, keep the
BAM under ignored `short-read-first/local-reports/NCPPB_2436/`.
The new BAM uses exactly the Medaka2 coordinates of the variant TSV
and BED. Inspect flagstat and site-level coverage/allele support
before drawing conclusions. A second reference alignment against
Pypolca can test for mapping-reference bias. Distinguish agreement
with the same Illumina reads used to polish from independent validation.

## NCPPB 2436: Illumina alignment completed; targeted calls next

The user aligned Hybracter fastp paired-end Illumina reads for NCPPB
2436 against the **Medaka2** assembly with minimap2 2.31-r1302
`-ax sr`, sorted and indexed the BAM with samtools 1.25. Mapping
statistics (samtools flagstat): 10,935,938 primary read alignments
(5,467,969 pairs); 10,910,968 primary mapped (**99.77%**);
10,858,704 properly paired (**99.29%** of primary reads);
52,416 supplementary alignment records; 0 secondary and 0
flagged duplicates. BAM:
`short-read-first/local-reports/NCPPB_2436/illumina_vs_medaka2.bam`.
This BAM is local only, not in GitHub.

Next, use bcftools mpileup/call at the 180 Medaka2-coordinate BED
windows to produce a first-pass set of Illumina-supported variant
calls. Filter mapping/base qualities (`-q 20 -Q 20`), discard
supplementary and other excluded alignments, and raise the pileup
depth cap to avoid downsampling high-depth regions.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
BAM="$OUT/illumina_vs_medaka2.bam"
BED="$OUT/illumina_net.windows.bed"
VCF="$OUT/illumina_vs_medaka2.polishing_regions.vcf.gz"
bcftools mpileup -f "$REF" -R "$BED" -q 20 -Q 20 \
  -d 10000 --ff UNMAP,SECONDARY,QCFAIL,DUP,SUPPLEMENTARY \
  -a FORMAT/AD,FORMAT/DP -Ou "$BAM" \
  | bcftools call -mv -Oz -o "$VCF"
bcftools index -t "$VCF"
bcftools view -H "$VCF" | wc -l
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%QUAL[\t%DP\t%AD]\n' "$VCF" | head -10
```

This analysis has **not yet been executed**, and VCF record counts
should not be equated directly with the 278 polishing events.
Calling an alternative against Medaka2 indicates support from the
Illumina dataset used for polishing, not independent confirmation
of sequence accuracy. The next stage will reconcile the variants
against the event table using normalization and per-site read support.

## NCPPB 2436: first bcftools calls; ploidy correction required

The user completed the first targeted bcftools mpileup/call over
the 180 Medaka2-coordinate BED windows. The resulting VCF contains
**133 variant records** but `bcftools call` printed:
`assuming all sites are diploid`. That was a pipeline-default
mistake for this bacterial haploid assembly; **these calls must be
regenerated using `--ploidy 1` before interpretation**. The first
seven reported calls had FORMAT/DP=1 and low QUAL (~10.8–18.5);
the next three included calls at Medaka2 positions 35,420 (DP=146),
91,712 (DP=158) and 165,347 (DP=196), all ALT-supported with
AD=0,DP. The many low-DP entries require separate read-level
and mapping-quality examination rather than equating all VCF
records to polished corrections. The variants may also be clustered,
representation-different, or filtered by pileup rules.

### Corrected haploid call

```bash
OUT=short-read-first/local-reports/NCPPB_2436
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
BAM="$OUT/illumina_vs_medaka2.bam"
BED="$OUT/illumina_net.windows.bed"
VCF="$OUT/illumina_vs_medaka2.polishing_regions.haploid.vcf.gz"
bcftools mpileup -f "$REF" -R "$BED" -q 20 -Q 20 \
  -d 10000 --ff UNMAP,SECONDARY,QCFAIL,DUP,SUPPLEMENTARY \
  -a FORMAT/AD,FORMAT/DP -Ou "$BAM" \
  | bcftools call --ploidy 1 -mv -Oz -o "$VCF"
bcftools index -t "$VCF"
echo "=== Haploid variant record count ==="
bcftools view -H "$VCF" | wc -l
echo "=== Depth-1 records ==="
bcftools query -f '[%DP\n]' "$VCF" | awk '$1==1{n++} END{print n+0}'
echo "=== Haploid calls (first 15) ==="
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%QUAL[\t%DP\t%AD]\n' "$VCF" | head -15
```

The haploid VCF must then be reconciled to the 278 pre/post
variant events rather than compared only by total record count.
A read-backed VCF based on polishing reads provides internal
evidence, not an independent ground truth; low-depth calls may
reflect local mapping/coverage filters and should be classified
as uncertain.

## NCPPB 2436: haploid VCF and SNP reconciliation (25 December 2026)

The user reran `bcftools mpileup -R` on the 180 variant-associated
regions and called variants using `bcftools call --ploidy 1 -mv`.
The haploid VCF still contains **133 variant records**, including
**seven calls with FORMAT/DP=1**, identical in record count to the
earlier diploid-default analysis. The first high-depth calls include
Medaka coordinates 35,420 (DP=146), 91,712 (DP=158), 165,347
(DP=196), each reporting exclusive ALT allele depth. This does not
mean all 278 net polishing events are supported: a called variant is
not the same unit as a `cs` alignment event, indels can be represented
differently, and `bcftools call -mv` does not report negative
evidence at every event. Low-depth calls warrant special scrutiny.

A new script
[`scripts/audit_polishing_snp_calls.py`](../scripts/audit_polishing_snp_calls.py)
performs a conservative **exact SNP** comparison between the
validated 234 substitution events and the targeted haploid VCF. It
reports exact REF/ALT calls, other/complex calls at that position,
and positions without variant calls **as unclassified, not as
Medaka-supporting sites**. It also summarizes VCF DP distribution.
It deliberately does not attempt to classify 44 indel events.
Output is local and not committed.

```bash
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
python3 scripts/audit_polishing_snp_calls.py \
  --events "$OUT/illumina_net.variants.tsv" \
  --vcf "$OUT/illumina_vs_medaka2.polishing_regions.haploid.vcf.gz" \
  --out "$OUT/illumina_net.snp_audit.tsv"
```

Pending: examine whether DP=1 calls arise from true local coverage
deficits or stringent alignment/base filters; quantify support at all
known alleles directly (including positions without VCF calls);
normalize and inspect indels separately; check mapping-reference
bias by mapping the same Illumina reads against Pypolca; assess
coding frames without treating same-data confirmation as independent
validation.

## NCPPB 2436: 131 of 234 polishing SNPs coincide with haploid VCF calls

On 25 December 2026, the user executed
`scripts/audit_polishing_snp_calls.py`. The targeted haploid
Medaka2-reference VCF contains **133 records**, of which
**7 have FORMAT/DP=1**, **7 have DP<10**, and **126 have DP>=20**.
Of the **234 known net polishing substitutions**:
- **131** have an exact REF=Medaka, ALT=Pypolca call;
- **0** have a different or complex called variant at that position;
- **0** have multiple exact calls;
- **103** have **no variant VCF record** at that position.

This is a *call-level* reconciliation, not an estimate of accuracy:
`bcftools call -mv` intentionally omits sites without called variants,
and nearby edits and read filters may interfere with calling.
The 44 insertion/deletion events still need separate assessment.
The two VCF records not accounted for by the exact SNP calls
must not be assumed to represent both or all net polishing indels.

### Next: direct pileup evidence at all 234 SNP sites

New reproducible script:
[`scripts/pileup_polishing_snps.py`](../scripts/pileup_polishing_snps.py).
It uses the previously indexed Illumina-versus-Medaka2 BAM and a
temporary one-base BED for **all 234 known substitution coordinates**
(including the 103 without VCF calls); calls `samtools mpileup`
with mapping/base-quality minimum 20, maximum depth 10000,
standard BAQ and overlap handling, and excludes supplementary,
secondary, duplicate, QC-failed and unmapped records. It decodes
pileup base strings and counts the Medaka, Pypolca, and other
nucleotide alleles. It does not confuse deletions or reference
skips with A/C/G/T observations. Allele-support categories are
exploratory thresholds (at least 90% of usable base observations,
or fewer than ten observations). They are **not** formal accuracy
confidence intervals or independent ground truth.

```bash
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
python3 scripts/pileup_polishing_snps.py \
  --events "$OUT/illumina_net.variants.tsv" \
  --reference "$REF" \
  --bam "$OUT/illumina_vs_medaka2.bam" \
  --out "$OUT/illumina_net.snp_read_support.tsv"
```

When interpreting output, inspect the 103 VCF-no-call sites,
especially indel-adjacent clusters and low depth. The BAM contains
the polishing input Illumina reads; its support is internal evidence,
not independent validation. If BAQ appears to suppress coverage,
the script provides `--no-baq` for a labelled sensitivity run,
not as a replacement for quality-aware evidence. Preserve the
baseline run and any sensitivity run as separate local files.

Next milestones: reconcile SNP support with VCF audit and investigate
the 44 indels using local realignment and repeat/homopolymer context,
then compare read support against the final Pypolca reference for
reference-bias sensitivity.

## NCPPB 2436: direct SNP pileup outcome and BAQ sensitivity test

The user ran `scripts/pileup_polishing_snps.py` against the indexed
Illumina-vs-Medaka2 BAM. All **234 substitution positions** yielded
pileup lines, with the following classification under samtools
`mpileup` default BAQ, MAPQ>=20, baseQ>=20 and default overlapping-
pair handling:

| Category | Number |
|---|---:|
| >=90% Pypolca allele among >=10 usable A/C/G/T bases | **126** |
| >=90% Medaka allele among >=10 usable bases | **0** |
| Mixed/other among >=10 usable bases | **0** |
| <10 usable A/C/G/T bases | **108** |

These results reconcile the **126 higher-depth haploid VCF calls**
with strong direct support but do not, by themselves, prove what
happened at the other 108 positions. Their low filtered depth
despite the genome-wide 99.77% mapping rate warrants investigation;
**BAQ suppression near clusters/indels is one hypothesis**.
The 131 exact-match VCF SNP calls include seven low-depth records
and may not match the 126 high-depth sites one-for-one without
joining the two local per-site outputs.

Next run the existing script with BAQ disabled **solely as a
sensitivity analysis**, writing a separate file. BAQ can
appropriately downweight misaligned bases, so a jump in apparent
alternate-allele support is not itself independent verification:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
python3 scripts/pileup_polishing_snps.py \
  --events "$OUT/illumina_net.variants.tsv" \
  --reference "$REF" \
  --bam "$OUT/illumina_vs_medaka2.bam" \
  --no-baq \
  --out "$OUT/illumina_net.snp_read_support.no_baq.tsv"
```

Compare categories and raw depths with and without BAQ, investigate
sites that change category, then inspect local indel/repeat context
and remap to the Pypolca reference to check mapping-reference bias.
Do not describe 126/234 as a measured polishing accuracy.

## NCPPB 2436: disabling BAQ did not change SNP support classifications

The user executed `scripts/pileup_polishing_snps.py --no-baq`
against the same Illumina-versus-Medaka2 BAM and all 234
substitution sites. The output classification was **identical**
to the default BAQ-enabled analysis:

| Class | BAQ on | BAQ off |
|---|---:|---:|
| Pypolca allele >=90% with >=10 A/C/G/T bases | 126 | 126 |
| Medaka allele >=90% with >=10 A/C/G/T bases | 0 | 0 |
| Mixed/other with >=10 A/C/G/T bases | 0 | 0 |
| Insufficient depth (<10 usable A/C/G/T bases) | 108 | 108 |

This only establishes identical category **counts**; the individual
per-position read counts may have changed and should be compared
before claiming there was no BAQ effect whatsoever.

The next diagnostic is to isolate **MAPQ filtering** without changing
base-quality filtering: run `--min-mapq 0 --min-baseq 20` with BAQ
on, and save as a distinct sensitivity output. Separately run
`--min-mapq 0 --min-baseq 0 --no-baq` to reveal raw pileup base
observations. These permissive runs are diagnostic only; low-MAPQ
reads may map ambiguously in repeats and may artificially favour
a particular allele. Assess site-specific depth differences, not
only aggregate class counts.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
python3 scripts/pileup_polishing_snps.py \
  --events "$OUT/illumina_net.variants.tsv" \
  --reference "$REF" \
  --bam "$OUT/illumina_vs_medaka2.bam" \
  --min-mapq 0 --min-baseq 20 \
  --out "$OUT/illumina_net.snp_read_support.mapq0.tsv"
python3 scripts/pileup_polishing_snps.py \
  --events "$OUT/illumina_net.variants.tsv" \
  --reference "$REF" \
  --bam "$OUT/illumina_vs_medaka2.bam" \
  --min-mapq 0 --min-baseq 0 --no-baq \
  --out "$OUT/illumina_net.snp_read_support.permissive.tsv"
```

Compare against the baseline and no-BAQ tables. If the MAPQ
relaxation resolves most of the 108 sites, examine repeat/mappability
and the possibility of reference-biased mapping. If only the
no-base-quality filter resolves them, investigate low base qualities,
read-edge and clustered indel alignment artifacts. A read with
MAPQ=0 cannot reliably distinguish an allele from a paralogous copy.
The eventual assessment of indels and of the final assembly should
include repeat context and orthogonal validation whenever available.

## NCPPB 2436: MAPQ/baseQ filter relaxation does not resolve low-depth SNPs

On 25 December 2026, the user ran the two planned pileup sensitivity
analyses using the same Illumina reads mapped to the Medaka2 reference.

| SNP support class | Default MAPQ>=20/baseQ>=20 with BAQ | MAPQ>=0/baseQ>=20 with BAQ | MAPQ>=0/baseQ>=0 without BAQ |
|---|---:|---:|---:|
| Pypolca allele >=90%, usable A/C/G/T depth >=10 | 126 | 127 | 127 |
| Medaka allele >=90%, usable depth >=10 | 0 | 0 | 0 |
| Mixed/other, usable depth >=10 | 0 | 0 | 0 |
| Usable depth <10 | 108 | 107 | 107 |

All runs retrieved pileup rows for 234 known substitutions. The
category counts indicate that mapping/base-quality filters and BAQ
are unlikely to explain *most* of the 107 unresolved sites.
An emitted pileup row is **not** proof of actual coverage; `-aa`
can report zero-depth positions. The exact per-site depth
distributions and transitions are still held locally and have not
yet been inspected. One further site exceeds the depth threshold
when mapping quality is relaxed; its reliability is uncertain.

**Critical next question:** Are the 107 unresolved substitutions
concentrated in one or more localized low-coverage regions? This
is a testable hypothesis rather than an established conclusion.
Inspect their Medaka2-coordinate spatial clustering, actual
depths (including zero depth) and any adjacency to indel events
before interpreting polishing as successful or unsuccessful.
Also consider a genome region missed by Illumina mapping, mapping
breakpoints, repeats and reference inconsistency.

Neither the absence of a Medaka-dominant site among *informative*
loci nor 127 Pypolca-dominant sites proves all 234 substitutions
are biologically correct. The same Illumina data were used for
polishing, and variant coordinate consistency needs to be retained.

## NCPPB 2436: unresolved substitutions all confined to first 21.8 kb

On 25 December 2026, the user ran
`scripts/summarize_polishing_low_depth.py` using the most
permissive SNP pileup (`--min-mapq 0 --min-baseq 0 --no-baq`).
Of the 234 known substitutions, **107** remained under ten
usable A/C/G/T observations. All 107 occurred between
**1-based Medaka2 contig_1 positions 56 and 21,867** (21,812 bp,
~0.41% of the 5,344,261-bp chromosome), as a single cluster
under the script's 10,000-bp gap threshold. Among these
unresolved substitutions: **91 had zero usable base observations**,
**12 had one or two**, and **four had three to five**.
The other 127 substitutions had >=90% Illumina support for
the Pypolca base at >=10 usable observations in the permissive run.

This is a strongly **localized shortage of usable Illumina
evidence**, not a genome-wide issue, but does not yet prove
whether the region is genuinely uncovered, difficult to align,
repeated/rearranged, or different between samples. Its proximity
to the chromosome start means circularization/rotation and the
assembly junction are reasonable hypotheses to test, **not
established causes**. All coordinates refer to the pre-Illumina
Medaka2 assembly.

### Immediate targeted depth check (no new alignments)

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
OUT=short-read-first/local-reports/NCPPB_2436
BAM="$OUT/illumina_vs_medaka2.bam"
echo '=== 1-kb depth bins across first 30 kb ==='
samtools depth -aa -q 0 -Q 0 -r contig_1:1-30000 "$BAM" |
awk '{b=int(($2-1)/1000);sum[b]+=$3;n[b]++}
END {for (b=0;b<30;b++) printf "%d-%d\t%.2f\n",b*1000+1,(b+1)*1000,n[b]?sum[b]/n[b]:0}'
echo '=== Breadth and mean depth by diagnostic interval ==='
for region in contig_1:1-21867 contig_1:21868-50000 contig_1:50001-100000 contig_1:1000001-1050000; do
  samtools depth -aa -q 0 -Q 0 -r "$region" "$BAM" |
    awk -v r="$region" '{n++;sum+=$3;if($3>0)covered++}
    END {printf "%s\tmean_depth=%.2f\tcovered=%.2f%%\n",r,n?sum/n:0,n?100*covered/n:0}'
done
```

Note: samtools **depth** uses `-q` for minimum base
quality and `-Q` for minimum mapping quality (unlike
samtools **mpileup**, where `-q` specifies mapping quality
and `-Q` specifies base quality). The zero thresholds here
are intentionally permissive. Examine regional mapped
read counts, secondary/supplementary evidence and local
repeat structure next, before claiming the polishing changes
in that 21.8-kb region are correct or incorrect.

## NCPPB 2436: first 30-kb coverage profile (25 December 2026)

The user ran `samtools depth -aa -q 0 -Q 0` with reads mapped
to the Medaka2 chromosome and calculated mean depth in successive
1-kb windows. Representative results:

| 1-based region | Mean Illumina depth |
|---|---:|
| 1–1,000 | 15.53× |
| 1,001–2,000 | 46.70× |
| 6,001–7,000 | 16.93× |
| 8,001–9,000 | 7.59× |
| 12,001–13,000 | 107.41× |
| 15,001–16,000 | 150.40× |
| 16,001–17,000 | 230.35× |
| 17,001–18,000 | 297.69× |
| 18,001–19,000 | 301.83× |
| 20,001–21,000 | 274.33× |
| **21,001–22,000** | **637.36×** |
| 22,001–23,000 | 252.68× |
| 23,001–24,000 | 263.19× |
| 24,001–25,000 | 267.61× |
| 25,001–26,000 | 257.13× |
| 26,001–27,000 | 252.36× |
| 27,001–28,000 | 279.06× |
| 28,001–29,000 | 260.39× |
| 29,001–30,000 | 261.83× |

The first ~15 kb are generally coverage-depleted and highly
irregular compared with 23–30 kb (~250–280×); coverage increases
towards 17–19 kb. The large **21–22 kb 637× spike** requires
examination for repeats, local multimapping and alignment
artefacts. The preceding spatial audit showed **107 of the
234 polishing SNPs** with <10 usable base observations, all
between positions 56 and 21,867; 91 of them had zero usable
nucleotide observations even under permissive pileup filters.

These are **window means**, not per-base breadth or allele
counts. They do not prove circularization errors, repeats,
misassemblies or contamination. In particular, a circular
chromosome's arbitrary linearization point is not itself
evidence of a sequence artefact.

### Next: per-site raw depth, breadth, and discrepancy distribution

Without remapping or creating large intermediates:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
BAM="$OUT/illumina_vs_medaka2.bam"

echo '=== Raw coverage breadth by 1-kb window in first 30 kb ==='
samtools depth -aa -q 0 -Q 0 -r contig_1:1-30000 "$BAM" |
awk '{b=int(($2-1)/1000); n[b]++; sum[b]+=$3;
      if($3==0) z[b]++; if($3>=10) c10[b]++}
END {for(b=0;b<30;b++) printf "%d-%d\tmean=%.1f\tzero=%.1f%%\tdepth>=10=%.1f%%\n",
b*1000+1,(b+1)*1000,n[b]?sum[b]/n[b]:0,
n[b]?100*z[b]/n[b]:0,n[b]?100*c10[b]/n[b]:0}'

echo '=== Indel/substitution event locations relative to 22 kb ==='
python3 - <<'PY'
import csv,collections
p='short-read-first/local-reports/NCPPB_2436/illumina_net.variants.tsv'
counts=collections.Counter()
with open(p) as f:
    for r in csv.DictReader(f, delimiter='\t'):
        counts[('first_22kb' if int(r['medaka_start0']) < 22000
                else 'remainder', r['type'])]+=1
for (region,typ),count in sorted(counts.items()):
    print(region,typ,count,sep='\t')
PY
```

A sharp rise in breadth (rather than simply mean depth) around
the 21–22 kb region, together with changes in variant density,
would help localize the problem. Next investigate read clipping
and soft-clip breakpoints across this boundary, compare local
read mapping against the Pypolca assembly, and inspect sequence
self-similarity/repeats. Keep all outputs local.

## NCPPB 2436: decisive regional partition of all polishing events

The user measured per-base coverage breadth in the first 30 kb
(`samtools depth -aa -q 0 -Q 0`, 1-kb windows), and summarized
all Medaka2-versus-Pypolca events by 22-kb boundary.

**Verified event distribution:**

| Event type | Positions 1–22,000 | Positions 22,001–end |
|---|---:|---:|
| Substitution events | 108 | 126 |
| Insertion events | 24 | 0 |
| Deletion events | 20 | 0 |
| Total events | **152** | **126** |
| Changed bases (SNPs + inserted + deleted bases) | **192** | **126** |

Thus the first 22,000 bp (~0.41% of the 5.344-Mb chromosome)
contain **192/318 = 60.4%** of all changed bases and **all 44**
indel events. The earlier permissive read-support audit found
**107** SNPs with <10 usable A/C/G/T observations, all within
positions 56–21,867, of which 91 had zero usable observations.
The early region contains **108** SNPs, so only one of those
108 crosses the >=10-base support threshold under permissive
conditions. The **126** SNPs outside the region showed strong
Pypolca base support under the original quality filters.
Note that early-region event accounting is based on Medaka2
reference coordinates; indels are counted by event start.

**Coverage breadth results:**
- 1–1,000: 18.1% zero depth; 51.5% at depth >=10; 15.5× mean.
- 6,001–7,000: 24.1% zero; 30.3% at >=10; 16.9× mean.
- 8,001–9,000: 28.0% zero; 36.7% at >=10; 7.6× mean.
- 11,001–12,000: 21.8% zero; 68.3% at >=10; 72.9× mean.
- 14,001–15,000: zero=0%; depth>=10=100%; mean 114.0×.
- 17,001–18,000: zero=0%; depth>=10=100%; mean 297.7×.
- 21,001–22,000: zero=0%; depth>=10=98.9%; mean **637.4×**.
- 22,001–30,000: zero=0%; depth>=10=100% in all 1-kb
  windows; mean ~252–279×.

This localises the disproportionate polishing burden to a
coverage-irregular chromosome-start segment, but does **not**
establish its mechanism. Possible explanations to test include
repeat-mediated ambiguous mapping, a discrepancy at the
linearization/circularization junction, structural rearrangement,
or sample-specific sequence differences. Be cautious about
biologically interpreting a bacterial chromosome's arbitrary
FASTA origin. **Do not use the 126 well-supported substitutions
to validate the 192 changed bases in the problematic region.**

### Immediate follow-up: examine chromosome-end similarity

Because the problematic segment is at the beginning of a
single-contig presumed circular assembly, check whether the
first and last 30 kb contain similar sequence before interpreting
the start region as a unique locus. This uses only existing FASTA
files and avoids new large BAMs:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
OUT=short-read-first/local-reports/NCPPB_2436
python3 - "$REF" "$OUT" <<'PY'
import sys
from pathlib import Path
reference, out = sys.argv[1:]
lines = Path(reference).read_text().splitlines()
seq = ''.join(x.strip() for x in lines if not x.startswith('>')).upper()
out = Path(out)
for name, subseq in [('start30k', seq[:30000]), ('end30k', seq[-30000:])]:
    p = out / f'{name}.fasta'
    p.write_text(f'>{name}\n' + '\n'.join(subseq[i:i+80] for i in range(0,len(subseq),80))+'\n')
print('Genome size:',len(seq))
PY
minimap2 -x asm10 -c --secondary=yes \
  "$OUT/end30k.fasta" "$OUT/start30k.fasta" \
  > "$OUT/start_vs_end30k.paf"
echo '=== Significant end-to-start similarities ==='
awk -F '\t' '$11 >= 200 {print $1,$3,$4,$5,$6,$8,$9,$10,$11,$12}' \
  "$OUT/start_vs_end30k.paf" | head -30
```

Any alignment must be interpreted with its query/target offsets
and identity; an absent end-to-start match does not exclude more
complex structural variation. The next stage should examine
Illumina alignment soft clips and alternative mapping to the
Pypolca assembly and (where available) ONT spanning-read
evidence. All extracted sequence files and PAF outputs above
are local, not committed to GitHub.

## NCPPB 2436: strong reverse-complement similarity between chromosome ends

On 25 December 2026, the user extracted the first and last 30,000 bp
of the single 5,344,261-bp Medaka2 contig and ran `minimap2 -x asm10
-c --secondary=yes end30k.fasta start30k.fasta`. The PAF reports:

| Start fragment (0-based, half-open) | End fragment (0-based, half-open) | Strand | Matching bases/alignment columns | Approx. identity |
|---|---|---|---|---|
| 6,016–23,942 | 0–17,937 | minus | 17,844/17,956 | 99.38% |
| 37–5,929 | 18,023–23,925 | minus | 5,825/5,930 | 98.23% |
| 24,410–25,138 | 2,688–3,418 | minus | 680/730 | 93.15% |

Coordinates for the last-30-kb fragment are relative to the
extracted end fragment, not full-chromosome coordinates.
For the 5,344,261-bp contig, end-fragment target coordinates
0–17,937 correspond to full-chromosome positions
5,314,262–5,332,198 (1-based inclusive), and
18,023–23,925 correspond to
5,332,285–5,338,186 (1-based inclusive).

**Interpretation:** two long, oppositely oriented, high-identity
alignments cover ~23.8 kb of the start region and a ~23.8-kb
section of the chromosome end. Their reverse ordering is
consistent with a substantial inverted repeat or duplicated
segment; this is NOT proof of a bona fide chromosomal inverted
repeat or circularity. Crucially, the anomalous polishing region
(108 substitutions + all 44 indel events, first 22 kb)
overlaps this region, as do the 107 low-depth SNP sites.
Read assignment to two ~98–99%-similar copies may complicate
short-read mapping and assembly polishing.

This is a stronger working hypothesis for the NCPPB 2436
outlier than BAQ or quality-filter effects, which changed
almost none of the SNP classifications. **Do not infer
the duplication is an assembly error simply because it lies
near both contig ends.** Validate each copy and both
flanking junctions independently using long reads and
look for copy-specific Illumina reads.

### Immediate follow-up: end-to-end coverage profile

Measure the last 30 kb to determine whether the putative
second copy has different Illumina mapping depth. Compare
to the existing first-30-kb profile. Use only the indexed
Medaka2-aligned BAM, creating no large intermediate files:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
BAM=short-read-first/local-reports/NCPPB_2436/illumina_vs_medaka2.bam
LEN=5344261
START=$((LEN-30000+1))
samtools depth -aa -q 0 -Q 0 -r "contig_1:${START}-${LEN}" "$BAM" |
awk -v s="$START" '{b=int(($2-s)/1000);n[b]++;sum[b]+=$3;
 if($3==0)zero[b]++;if($3>=10)c10[b]++}
END {for(b=0;b<30;b++)
 printf "end-%02d-%02d kb\tmean=%.1f\tzero=%.1f%%\tdepth>=10=%.1f%%\n",
 30-b,29-b,n[b]?sum[b]/n[b]:0,
 n[b]?100*zero[b]/n[b]:0,n[b]?100*c10[b]/n[b]:0}'
```

Interpret end-to-end coverage carefully: the high-identity
blocks near the start and end have different coordinates
and reverse orientation. Additional next steps are to identify
the original filtered ONT reads; map ONT against the whole
Medaka2 assembly, inspect spanning reads at both unique
flanks and across circular junctions where appropriate;
assess copy-specific polymorphisms, secondary/supplementary
alignments, and whether the final Pypolca assembly preserves
the same two-copy structure. The strong end similarity
should be treated as a specific structural validation priority.

## NCPPB 2436: opposite chromosome end has complete Illumina breadth

The user measured `samtools depth -aa -q 0 -Q 0` over the
last 30,000 bp (5,314,262–5,344,261 in 1-based chromosome
coordinates), with mean-depth and zero-depth proportions
per 1-kb window. **Every one of the 30 windows had 0.0%
zero-depth positions.** Coverage varied, including:

| End window (from 30-kb fragment start) | Mean depth | Zero-depth sites |
|---|---:|---:|
| 1 | 252.8× | 0.0% |
| 5 | 335.6× | 0.0% |
| 9 | 132.8× | 0.0% |
| 10 | 143.1× | 0.0% |
| 12 | 157.4× | 0.0% |
| 14 | 185.7× | 0.0% |
| 20 | 206.7× | 0.0% |
| 25 | 246.7× | 0.0% |
| 30 | 252.7× | 0.0% |

The preceding start-of-chromosome analysis showed highly
uneven coverage and substantial zero-depth breadth
through the first ~14 kb (especially 8–9 kb: 28.0%
zero depth). The high-identity inverted similarity
between the two ends therefore has an **asymmetric
Illumina mapping/coverage pattern**. This supports
investigating repeat-aware mapping, allele-specific
read assignment, structural assembly correctness, and
whether short-read and long-read datasets represent
different structures. It does **not** prove that
either assembly copy is incorrect.

**Next priority**: locate the exact NCPPB 2436
filtered ONT FASTQ used by Hybracter and confirm
read statistics; map those reads against the complete
Medaka2 chromosome using minimap2 `-ax map-ont`
and retain secondary/supplementary alignments for
structural inspection. For a circular reference,
an alignment across the FASTA junction may be split
by linearization; interpret ends with that in mind.
Seek ONT reads spanning each putative repeat boundary
into unique flanks and avoid inferring copy number
from coverage or mapping percentage alone. Keep all
FASTQ, BAM and other large files outside Git.

## NCPPB 2436: ONT read files located; next structural validation

The user located both filtered long-read files in the Hybracter
processing tree (25 December 2026):

- `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2436_filt.fastq.gz`
  — 363,270,820 compressed bytes.
- `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2436_filt_trim.fastq.gz`
  — 362,876,777 compressed bytes.

The filename search also returned Illumina paired reads matching
`2436`; these are **not** ONT files. A plausible use of
`_filt_trim` is for assembly, but it is **not yet verified**
that this was the exact input used by Hybracter. Verify
workflow metadata if retained.

The next analysis should map ONT reads against the **entire**
Medaka2 reference with `minimap2 -ax map-ont`, preserving
supplementary and (if needed for repeats) secondary mappings,
then inspect alignment chains and read starts/ends at the
putative repeat boundaries. Do not interpret overall
alignment percentage or local depth as evidence of correct
structure. Require independent molecules crossing each
repeat-to-unique-flank junction and check competing
placements of repeat-derived reads. The ~24-kb inverted
similarity is longer than the nominal filtered ONT N50
(~13 kb), so full-length spanning of each putative
repeat copy may be uncommon.

### Initial input confirmation (no mapping yet)

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
QC=ncppb-dec-26/hybracter-hybrid/processing/qc
ls -lh "$QC/NCPPB_2436_filt.fastq.gz" "$QC/NCPPB_2436_filt_trim.fastq.gz"
command -v seqkit && seqkit stats -a \
  "$QC/NCPPB_2436_filt.fastq.gz" \
  "$QC/NCPPB_2436_filt_trim.fastq.gz"
echo '=== Hybracter evidence for ONT input choice ==='
grep -R -n -m 3 'NCPPB_2436_filt_trim\|NCPPB_2436_filt.fastq' \
  ncppb-dec-26/hybracter-hybrid/logs \
  ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436 \
  2>/dev/null | head -20 || true
```

Once the input choice is confirmed, map only the selected file
and retain sorted BAM/BAI in
`short-read-first/local-reports/NCPPB_2436/` (ignored in Git).
Assess alignments at the chromosome-start and chromosome-end
repeat blocks, including clipping and alternative placements.
Long-read alignments at the linearized ends of a circular
chromosome may split at the origin; they need separate
interpretation.

## NCPPB 2436: precise Flye ONT input confirmed (25 December 2026)

The user ran `seqkit stats -a` on the two retained QC FASTQs
and inspected Hybracter/Flye logs. The file
`ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2436_filt_trim.fastq.gz`
was **explicitly used by Flye** (`flye --nano-hq ..._filt_trim.fastq.gz
-t 12`, log dated 2026-12-20 01:06:42). Hybracter's Flye
repeat stage and minimap commands also reference the same file.

| ONT statistics | filtered | filtered + trimmed (Flye input) |
|---|---:|---:|
| Reads | 48,339 | 48,322 |
| Total bases | 480,010,719 | 479,587,184 |
| Mean length (bp) | 9,930.1 | 9,924.8 |
| Read N50 (bp) | 12,967 | 12,965 |
| Maximum read length (bp) | 121,946 | 121,946 |
| Q20 bases (%) | 95.33 | 95.35 |
| Q30 bases (%) | 90.89 | 90.91 |
| GC (%) | 64.98 | 64.99 |

Nominal sequence depth for Flye input is approximately **89.74×**
(479,587,184 / 5,344,261); not all bases necessarily align
or contribute equally. The presence of a 121,946-bp read means
long molecules *exist*, but it does not establish they cross
the suspected inverted-repeat copies or flanking unique sequence.

### Map the confirmed ONT input against the complete Medaka2 chromosome

Use the **whole reference**, not isolated first/last fragments,
so alternative placements between the two highly similar copies
can be detected. Minimap2 secondary alignments are retained (up
to ten per read); supplementary alignments may capture split
reads over structural junctions. This is an alignment
diagnostic, not a de novo structural assembly.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
QC=ncppb-dec-26/hybracter-hybrid/processing/qc
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
OUT=short-read-first/local-reports/NCPPB_2436
READS="$QC/NCPPB_2436_filt_trim.fastq.gz"
BAM="$OUT/ont_vs_medaka2.bam"
set -o pipefail
minimap2 -ax map-ont --secondary=yes -N 10 -t 8 "$REF" "$READS" |
  samtools sort -@ 4 -m 1G -o "$BAM" -
samtools index -@ 4 "$BAM"
samtools flagstat -@ 4 "$BAM" | tee "$OUT/ont_vs_medaka2.flagstat.txt"
echo '=== ONT alignment size ==='
ls -lh "$BAM" "$BAM.bai"
```

Preserve all alignment flags for later analysis rather than
excluding supplementary alignments during the mapping step.
The next analysis must assess **independent molecule support**
for each boundary between the putative inverted repeats and
unique flanks, and carefully account for reads split by the
linearization point of a genuinely circular chromosome.
Compare the alignments with Flye repeat-graph evidence.
Do not interpret high mapping percentage or ONT coverage
alone as proof of assembly structural correctness. Keep all
FASTQ/BAM/index outputs local outside Git.

## NCPPB 2436: ONT-to-Medaka2 alignment completed and junction screen

The user mapped the **exact Flye-input ONT file**,
`processing/qc/NCPPB_2436_filt_trim.fastq.gz`, to the complete
5,344,261-bp Medaka2 reference using minimap2 **2.31-r1302**
`-ax map-ont --secondary=yes -N 10 -t 8`, then samtools
sort/index (25 December 2026). Local alignment files:

- `short-read-first/local-reports/NCPPB_2436/ont_vs_medaka2.bam` (305 MB)
- `ont_vs_medaka2.bam.bai` (148 KB)
- `ont_vs_medaka2.flagstat.txt`

`samtools flagstat` found **48,322 primary alignment records**,
**48,321 primary mapped**, **630 secondary**, **449
supplementary**, 49,401 alignment records total (49,400 mapped).
The ~100% mapped statistic refers to ONT alignment **presence**,
not structural correctness. These are the same ONT molecules used to
generate the Flye assembly, so they provide raw-read structural
support but not a fully independent library.

New screen:
[`scripts/count_ont_junction_spanners.py`](../scripts/count_ont_junction_spanners.py).
For each requested **1-based boundary-after-base coordinate**,
it scans indexed ONT alignments, excludes secondary mappings,
requires >=300 bp of M/= /X aligned sequence on each side,
and deduplicates by read name. Counts primary-any-MAPQ,
primary-MAPQ>=20, supplementary, and total unique names.
It does **not** establish copy-specific placement or
independent evidence for a correct junction: high-similarity
inverted copies may attract ambiguous mapping; at least two
distinct uniquely anchored reads spanning a boundary are
preferable to high raw counts. Reads crossing the linearization
origin require a separate circularized-reference test.
The queried boundaries are **candidate alignments' endpoints**,
not necessarily proven physical repeat junctions.

Run without generating new large alignment files:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436
python3 scripts/count_ont_junction_spanners.py \
  --bam "$OUT/ont_vs_medaka2.bam" --chrom contig_1 --flank 300 \
  --boundary 5929 --boundary 6016 --boundary 23942 \
  --boundary 5314262 --boundary 5332199 \
  --boundary 5332285 --boundary 5338187 \
  --out "$OUT/ont_junction_spanners.tsv"
```

The leftmost start-of-chromosome match begins around base 38
and **cannot** be tested with 300 bp on the left inside the
linear reference. Later, check a circularized reference (end
joined to start) and the Flye graph, plus the precise read
alignments and their multi-mapping alternatives. Do not classify
a repeat as biologically real or an assembly artefact from this
single screen alone.

## NCPPB 2436: initial ONT junction-spanner counts (25 December 2026)

The user executed `scripts/count_ont_junction_spanners.py`
successfully after the indentation fix (`81282f24`). With
300 bp of aligned M/= /X sequence on each side of the tested
1-based boundary-after-base coordinates, excluding secondary
alignments and deduplicating read IDs, the observed results were:

| Boundary after reference base | Primary, any MAPQ | Primary, MAPQ>=20 | Supplementary |
|---|---:|---:|---:|
| 5,929 | 1 | 1 | 0 |
| 6,016 | 1 | 1 | 0 |
| 23,942 | 54 | 26 | 1 |
| 5,314,262 | 101 | 50 | 2 |
| 5,332,199 | 68 | 68 | 2 |
| 5,332,285 | 68 | 68 | 3 |
| 5,338,187 | 68 | 68 | 9 |

**Strong asymmetry:** there is only one qualifying primary
read near ~5.9–6.0 kb at the beginning, versus tens of reads
at most tested sites toward the opposite end. This is
consistent with the asymmetric Illumina depth/breadth, but
does not by itself establish assembly error, repeat copy
number, or a correctly supported chromosome structure.
The 5,929 and 6,016 sites correspond to ends of distinct
alignment blocks in the start-to-end similarity, not
necessarily independently verified biological repeat
junctions. Individual ONT molecules must be checked for
their unique flanking sequence and alternative placements.

**Important implementation limitation:** the current
`count_ont_junction_spanners.py` requires accumulated
aligned match bases on both sides; it does *not* yet
strictly demand that a single uninterrupted CIGAR match
block cross the coordinate. A long deletion/reference skip
can in principle be counted as spanning if enough match
sequence occurs on both sides. All figures above are
therefore a preliminary screen requiring CIGAR-level
validation. Also, even high MAPQ does not alone establish
unique chromosomal placement for ~99%-identical inverted
copies. The BAM used ONT reads from Flye's input set.

**Next step**: inspect CIGARs and read IDs supporting
the 5.9–6.0-kb region, contrast them with the 23.9-kb
boundary and a representative well-supported end boundary,
and validate whether their aligned segments really
bridge the coordinates without large reference gaps.
Inspect Flye's assembly graph and consider ONT alignment
to a correctly rotated/circularized reference for
the linearization junction. The final Pypolca assembly
has not yet been structurally validated.

## NCPPB 2436: read-level ONT CIGAR inspection suggests candidate breakpoint at position 15,823

The user examined up to 25 non-secondary ONT SAM alignments in
each of three regions against Medaka2:
`contig_1:5500-6500`, `23500-24500` and
`5331800-5332800`. The first region yielded only
one displayed alignment, read
`e48bbff3-9898-446f-b079-2e77d21cdaf4`,
primary MAPQ 60 starting at position 1, with a lengthy
gapped alignment across the poorly supported first region.
The sample from 23.5–24.5 kb includes numerous primary
alignments that begin at **exactly position 15,823**,
some with substantial leading soft clips, for example
`3259S`, `3961S`, `7232S`, `15623S`.
The end-region sample includes many MAPQ 60
alignments with more varied reference start positions.

**Candidate interpretation**: clustered reference alignment starts
at 15,823, overlapping the rise in Illumina coverage around
15–18 kb, may represent an alignment breakpoint or repeated
sequence boundary, not necessarily a genuine structural breakpoint.
The output was limited to first 25 alignments in each region
and cannot measure frequencies without a systematic count.
Soft-clipped read prefixes alone do not establish rearrangements
or misassembly; inspect the supplementary alignment chains for
these molecules and assess Flye's repeat graph.

**Next diagnostic**: systematically count nonsecondary ONT alignment
start coordinates within the first 30 kb, strand, MAPQ and leading
soft clips (and compare a control interval). Use the existing
indexed ONT BAM. Then inspect the read names and supplementary
alignments for starts at 15,823 and the single long alignment
starting at position 1, rather than printing enormous CIGARs.
The first 22 kb remains an unresolved structural-validation region.

## NCPPB 2436: eighteen ONT primary alignments start at precisely 15,823

The user ran a systematic diagnostic of non-secondary primary
ONT alignment starts within the first 30 kb of the Medaka2
chromosome. **Position 15,823 was the most common alignment
start, appearing in 18 primary records; all 18 carried
leading soft clips.** The next most frequent start was
26,323 (two records), while other starts in the printed
top 15 appeared once each. Nine of the 18 starts had
MAPQ 60; the remainder were MAPQ 1–12. The observed
leading soft-clip lengths spanned **365–15,762 bp** and
included long prefixes of 15,762, 15,623, 12,363,
10,039, 9,971, and 7,232 bp. This is a marked
alignment-start pileup at a specific coordinate,
not simply a consequence of the genome's 1-based
linearization point.

Together with the unusual Illumina depth before ~15 kb
and high-identity inverted similarity near both chromosome
ends, this provides a **candidate structural alignment
breakpoint at 15,823**. However, this coordinate is not
yet proven to be an actual rearrangement or genome
misassembly. We must determine where the clipped prefixes
align, whether individual ONT molecules have coherent
split-alignment chains, and whether alternate placements
occur in the chromosome-end inverted block.

### Next: inspect SA tags and supplementary records

The following is a diagnostic on existing ONT BAM;
no additional alignment is required. It reports primary
clip lengths, MAPQ, SA tags, and the entire-BAM
supplementary mappings of exactly these 18 read names,
without huge CIGAR printouts.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate genome-alignment
BAM=short-read-first/local-reports/NCPPB_2436/ont_vs_medaka2.bam
python3 - "$BAM" <<'PY'
import re, subprocess, sys
bam = sys.argv[1]
def lines(cmd):
    return subprocess.run(cmd, check=True, text=True, capture_output=True).stdout.splitlines()
reads = {}
for line in lines(['samtools','view','-F','0x900',bam,'contig_1:15000-17000']):
    f = line.split('\t')
    if int(f[3]) != 15823:
        continue
    m = re.match(r'(\d+)S', f[5])
    sa = next((x[5:] for x in f[11:] if x.startswith('SA:Z:')), '-')
    reads[f[0]] = (int(f[4]), int(m.group(1)) if m else 0, sa)
print('Primary reads at 15823:', len(reads))
for name,(mq,clip,sa) in sorted(reads.items(),key=lambda x:-x[1][1]):
    print('PRIMARY',name,'MAPQ',mq,'clip',clip,'SA',sa,sep='\t')
print('=== Supplementary alignments of those read IDs ===')
for line in lines(['samtools','view','-f','0x800','-F','0x100',bam]):
    f = line.split('\t')
    if f[0] in reads:
        print('SUPP',f[0],f[2],f[3],f[4],
              f[5][:40] + ('...' if len(f[5])>40 else ''),sep='\t')
PY
```

**Interpretation:** SA tags may be absent even if clipped
prefixes can map elsewhere. Supplementary mappings with
consistent read-coordinate orientation and copy-specific
anchors would be informative; competing low-MAPQ mappings
are not definitive. Consider re-aligning extracted
soft-clipped prefixes to the entire assembly, including
circularized/reference-rotated versions, if SA tags
do not resolve this. Retain the 18-read set and key
coordinates for repeat-aware validation.

## NCPPB 2436: all 18 ONT soft-clipped prefixes map at chromosome end

The user examined the SA tags and supplementary alignments of
the **18 independent ONT primary mappings beginning at Medaka2
position 15,823**. Every one of those 18 reads has a supplementary
alignment near the opposite end of the **same 5,344,261-bp
chromosome**, with alignment starts ranging from **5,328,510
to 5,343,908**. These supplementary records all report
**MAPQ 60**; the associated primary records have variable MAPQ
(1–60) and leading soft-clips 365–15,762 bp. Examples:

| Read prefix | Leading primary soft clip | Supplementary reference start | Supplementary strand |
|---|---:|---:|---|
| dac45553 | 15,762 bp | 5,328,510 | + |
| 7bf0094f | 15,623 bp | 5,328,531 | − |
| c6b975d0 | 12,363 bp | 5,331,919 | − |
| dba653bf | 10,039 bp | 5,334,239 | − |
| 068898b7 | 3,259 bp | 5,341,013 | + |
| 4d7e12e3 | 365 bp | 5,343,908 | − |

These results are highly suggestive of split-read connections
between the chromosome end and position 15,823. A potentially
incorrect linearization/circularization junction, including a
redundant assembled sequence at the beginning of the chromosome,
is now a **specific structural hypothesis**. However, these
SA tags alone **do not demonstrate adjacency**: alignments
could occupy overlapping or disjoint portions of an ONT molecule,
some have opposite strands, and inverted repeats can create
ambiguous mappings. No bases should yet be trimmed or assembly
sequence changed.

New reproducible follow-up script:
[`scripts/audit_ont_split_junction.py`](../scripts/audit_ont_split_junction.py).
For the same 18 primary molecules, it retrieves full SAM alignments,
calculates their original molecule query intervals (accounting
for reverse strand, hard and soft clipping), reference spans,
and query gaps or overlaps between primary and supplementary
segments. These are required to decide whether molecules
actually **bridge** the candidate junction rather than
merely having two unconnected mappings.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/audit_ont_split_junction.py
OUT=short-read-first/local-reports/NCPPB_2436
python3 scripts/audit_ont_split_junction.py \
  --bam "$OUT/ont_vs_medaka2.bam" \
  --start 15823 \
  --out "$OUT/ont_15823_split_chains.tsv"
```

**Validation priorities:** check query-collinear (or
properly oriented for inverted sequences) split read chains,
whether they provide independent unique-flank anchors,
and distinguish circular-junction continuity from
repeat-derived split alignments. Check Flye graph,
inspect chromosome-end similarity and compare structure
of the final Pypolca assembly. No change to deposited
or final assembly is justified before these checks.

## NCPPB 2436: 18 ONT molecules bridge contig end to reference 15,823 (strong structural evidence)

On 25 December 2026, the user successfully ran
`scripts/audit_ont_split_junction.py` using the existing
`ont_vs_medaka2.bam`. The result
`short-read-first/local-reports/NCPPB_2436/ont_15823_split_chains.tsv`
was created locally. All **18 candidate independent ONT read IDs**
have a primary alignment **starting at 1-based reference position
15,823** and one supplementary alignment ending at the **exact
last nucleotide (5,344,261)** of the Medaka2 chromosome.
Within each molecule the two alignments have **the same strand**;
17 of the 18 exhibit a **10-bp gap** between query-coordinate
alignment segments, and one a **13-bp gap**, with **zero
query overlap in all 18**. Mapping qualities at the primary
15,823 alignment range from 1–60; the opposite-end
supplementary mappings report MAPQ 60. Representative
paired alignment intervals:

| Read prefix | Primary reference segment (1-based) | Supplementary reference segment (1-based) | Both strands | Unaligned query gap |
|---|---|---|---|---:|
| 068898b7 | 15,823–31,182 | 5,341,013–5,344,261 | + | 10 |
| 7bf0094f | 15,823–46,000 | 5,328,531–5,344,261 | − | 13 |
| dac45553 | 15,823–45,987 | 5,328,510–5,344,261 | + | 10 |
| c6b975d0 | 15,823–55,939 | 5,331,919–5,344,261 | − | 10 |
| 4d7e12e3 | 15,823–28,821 | 5,343,908–5,344,261 | − | 10 |

**Interpretation**: coherent independent long-read molecules
strongly support a physical connection between the sequence
at the current contig's final base and its sequence beginning
at position 15,823, with a short query sequence (10–13 bp)
not represented in either alignment. This strongly suggests
that the assembly's first **15,822 bp** need structural
reassessment and may be a redundant or misassembled segment
associated with an incorrect circularization junction.
The evidence is much stronger than generic polishing-
indel enrichment, but **does not independently prove that
deleting precisely 15,822 bp yields a correct final chromosome**.

**Important caveat**: minimap2 may consistently leave short
unaligned query intervals at a split alignment due to
alignment heuristics and local differences, rather than
the chromosome genuinely lacking exactly ten bases.
Do not assume a ten-base insertion without examining read
sequences and alternative-reference alignment.

**Next actions, in order**:
1. Inspect Flye's retained `assembly_info.txt`,
   `assembly_graph.gfa` and `flye.log` for evidence
   of circular topology, repeats and assembly length.
2. Reconstruct an **alternative candidate** chromosome
   without bases 1–15,822 in a new local file, without
   overwriting any original or submitted assemblies,
   while recording how circularity and any 10-bp
   junction sequence were treated.
3. Align ONT reads and Illumina reads independently to
   original and candidate versions, ideally with
   circularly rotated references; test read coverage
   and spanning support at the new junction and inspect
   the observed 10–13-bp intervening read segments.
4. Compare the Flye assembly graph and original assembly
   consensus, assess unique-flank support and
   alternative copy placements; only then decide whether
   to revise deposited genome sequence.

**Do not replace the deposited sequence or interpret all
15,822 bases as proven spurious at this stage.**

## NCPPB 2436: Flye original assembly is explicitly NOT circular

The user examined the original Flye `assembly_info.txt`
under `ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436/`.
It reports:

```text
#seq_name  length   cov.  circ. repeat mult. alt_group graph_path
contig_1   5344263  90    N     N      1     *         -3,-2,1,2,3
```

**Critical correction to earlier hypothesis:** Flye marked the
contig **non-circular** (`circ. N`), not successfully
circularized. Its graph path traverses edges 3 and 2 in
reverse, then 1, 2 and 3 in forward orientation; that
repeated opposite-orientation use is highly consistent with
a graph-level inverted terminal-repeat/linear contig
resolution scenario. The final graph reportedly has three
edges, after eight repeats were resolved in a simplification
stage. This topology needs direct examination before asserting
a specific error mechanism. Hybracter/Medaka2 is
5,344,261 bp (2 bp shorter than Flye), hence the large
putative terminal anomaly was present in Flye output,
not simply introduced by the polishing stages.

The previous split-read analysis identified 18 independent
ONT molecules with complementary alignment blocks at the
terminal contig end and at 15,823, almost adjacent on read
coordinates (17 with 10-bp gap, one with 13-bp gap).
**Hypothesis revised**: an unresolved or incorrectly
linearized terminal repeat in the Flye graph may yield
redundant or unsupported sequence at the start, rather
than a well-established circularization artefact.
Neither the `circ. N` report nor graph-path syntax by
itself proves the bacterium's chromosome is linear; bacterial
chromosomes are commonly circular, and Flye's detection
can fail in complex terminal repeats. No sequence edit or
submission amendment yet justified.

### Next inspect the graph without printing multi-megabase sequences

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
FLYE=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2436
echo '=== Graph segments: ID, length, tags ==='
awk -F '\t' '$1=="S" {
  seq_len=($3=="*"?0:length($3))
  printf "S\t%s\tsequence_length=%d", $2, seq_len
  for(i=4;i<=NF;i++) if($i~/^LN:i:/ || $i~/^dp:f:/ || $i~/^KC:i:/)
    printf "\t%s",$i
  print ""
}' "$FLYE/assembly_graph.gfa"
echo '=== Graph links and paths (compact) ==='
awk -F '\t' '$1=="L" || $1=="P" {print substr($0,1,400)}'  "$FLYE/assembly_graph.gfa"
echo '=== Flye graph visualization DOT (tiny text) ==='
cat "$FLYE/assembly_graph.gv"
echo '=== Original Flye assembly stats ==='
seqkit stats "$FLYE/assembly.fasta"
```

Next compare graph edge lengths and orientation to the
approximately 23.8-kb high-identity inverted chromosome-end
blocks, determine graph overlap conventions, and interrogate
the 10-bp unaligned split-junction sequence. Any corrected
circular candidate must be saved as **a distinct local
trial assembly**, not used to overwrite or resubmit the
existing sequence without read-backed validation.

## NCPPB 2436: Flye graph confirms repeated inverted terminal edge traversals

On 25 December 2026 the user inspected the original Flye
`assembly_graph.gfa`, `assembly_graph.gv` and `assembly.fasta`.
The GFA segment lengths were:

| Edge | Length (bp) | DOT graph coverage | Occurrences in the selected Flye contig path |
|---|---:|---:|---|
| edge_1 | 5,279,094 | 78x | once (+) |
| edge_2 | 13,723 | 142x | twice (- and +) |
| edge_3 | 21,888 | 71x | twice (- and +) |

The GFA explicitly records
`P contig_1 edge_3-,edge_2-,edge_1+,edge_2+,edge_3+ *`.
Its links include `edge_1+ -> edge_2+`,
`edge_1- -> edge_2+`,
and `edge_2+ -> edge_3+` / `edge_2+ -> edge_3-`
(all with `0M` overlap in the GFA).
The DOT graph has only three edges. The final Flye
`assembly.fasta` is one 5,344,263-bp sequence, reported
non-circular (`circ. N`) in `assembly_info.txt`.
Summing the raw GFA segment lengths across the contig
path does not reproduce the FASTA length; do not assume
simple concatenation without examining graph/consensus
overlap and sequence generation. The terminal graph path
is **self-repeating in inverted orientation**, which strongly
supports a graph-resolution/terminal-extension explanation
for the reverse-complement chromosome-end similarity and
abnormal polishing behavior.

The coverage of graph edge_2 is about 1.8-fold edge_1,
whereas edge_3 has *lower* coverage than edge_1 despite
being traversed twice in the final path. Coverage is a
graph-derived measure, not a direct per-copy molecule count;
these data are suggestive, not sufficient to infer exact
copy number or correct path.

**Priority**: validate the inferred physical read-supported
junction: 18 ONT molecules join the contig end to
reference position 15,823 with 10–13 bp of sequence left
unaligned between the segments. Determine whether these
short query gaps carry a consistent sequence before
constructing a separate trial assembly. Added
[`scripts/extract_ont_split_gap_sequences.py`](../scripts/extract_ont_split_gap_sequences.py)
to extract the gap sequence from the primary read's
SAM sequence, normalize orientation to reference-plus
contig-end -> 15,823, and count distinct sequences.
It uses the existing 18-read split-chain TSV and ONT BAM
without new mapping and preserves originals:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/extract_ont_split_gap_sequences.py
OUT=short-read-first/local-reports/NCPPB_2436
python3 scripts/extract_ont_split_gap_sequences.py \
  --bam "$OUT/ont_vs_medaka2.bam" \
  --chains "$OUT/ont_15823_split_chains.tsv" \
  --out "$OUT/ont_15823_gap_sequences.tsv"
```

The sequence gap might reflect local minimap2 clipping/indel
placement rather than a biological insertion. Even a strong
gap consensus should be tested by remapping reads against
a *separate, unsubmitted* structurally corrected candidate,
and compared to both Flye graph topology and raw reads
before any deposition/replacement decision.

## NCPPB 2436: 17/18 ONT reads show the same 10-bp unaligned split-junction sequence

On 25 December 2026 the user ran
`scripts/extract_ont_split_gap_sequences.py` on the local
`ont_15823_split_chains.tsv` and `ont_vs_medaka2.bam`.
The newly created local output is
`short-read-first/local-reports/NCPPB_2436/ont_15823_gap_sequences.tsv`.
The sequence distribution, oriented end-of-reference toward
position 15,823, is:

| Gap sequence | Independent ONT molecules |
|---|---:|
| `GTGGCGCATA` (10 bp) | **17** |
| `GTGGCGCTGTACA` (13 bp) | **1** |

The exceptional 13-bp string is similar to the common
sequence and is compatible with basecalling or alignment
differences; that explanation is not yet proven. The near
unanimity and same-strand, adjacent split-read chains
provide unusually strong raw-read support for a **specific
alternate end-to-position-15,823 junction**. However,
the 10 bp could represent a missing consensus sequence,
alignment artifact, or a sequence already present at one
side of a shifted junction. **Do not yet claim that
exactly 10 bp must be inserted or that precisely 15,822
bp can simply be deleted**.

Next, inspect the final 100 bp of Medaka2 and the
100 bp on each side of reference position 15,823,
check whether the consensus `GTGGCGCATA` occurs
near either flank (or elsewhere), and compare against
the original Flye and final Pypolca assemblies.
If the evidence remains consistent, construct
two **new local experimental candidates**, one joining
the original suffix directly to original position 15,823,
and another containing the 10 bp at the proposed junction.
Map both original and independent Illumina data
to each candidate with proper circular-junction handling;
compare ONT split alignments and allele support near
the junction. Keep the published/deposited assembly
unaltered until this comparison has been completed.

## NCPPB 2436: proposed 10-bp junction sequence absent from either terminal 30 kb

On 25 December 2026 the user inspected the Medaka2 reference,
length **5,344,261 bp**, around the end and reference position
15,823. The consensus split-read gap sequence
`GTGGCGCATA` appeared **five** times in the entire
chromosome, but **none within 30 kb of either end**.
The proposed end-to-15,823 context is:

```text
original chromosome end:
...CGAACACCTGGGCAAACAGGCGGGCGACGATCTTGCGCTG
candidate 10-bp gap:
GTGGCGCATA
original chromosome from 1-based position 15,823:
GGGGTTCAGCCGACATACGTGTAAAAATAGCTCACAAAAT...
```

This is consistent with—but alone does not prove—the
ten bases being absent from the originally assembled
junction. The 18 independent split ONT reads provide
stronger direct evidence. Avoid claiming that a 10-bp
sequence absence elsewhere definitively proves the
correct assembly; short sequences commonly occur at
multiple internal locations.

### Reproducible, non-destructive trial assembly candidates

Added
[`scripts/build_ncppb2436_junction_candidates.py`](../scripts/build_ncppb2436_junction_candidates.py).
It uses the **original Medaka2 reference**, removes original
bases 1–15,822 *only from separate experimental candidates*,
and creates two trial chromosomal cycles:

- **direct:** reference bases 15,823–5,344,261 without added sequence;
  length **5,328,439 bp**.
- **gap10:** same retained sequence, plus the tentative
  `GTGGCGCATA` at the proposed circular junction;
  length **5,328,449 bp**.

Both are output as linear FASTAs rotated by 100,000 bp
into the retained chromosome so that the new junction
lies at an internal reference position and ONT reads can
map across it. The trial junction follows rotated base
**5,228,439** in both alternatives, and candidate
reference headers explicitly say `trial`. Both FASTAs
and a TSV manifest remain local, are not committed to Git,
and the generator refuses to overwrite an existing trial
FASTA. The rotation is purely for reference alignment,
not an assertion of biological origin.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/build_ncppb2436_junction_candidates.py
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/build_ncppb2436_junction_candidates.py \
  --reference "$REF" --out "$OUT"
cat "$OUT/candidate_manifest.tsv"
```

**Next steps**: map the same filtered/trimmed ONT reads to
each rotated candidate. At the internal test junction,
quantify continuous aligned molecules, local CIGARs, coverage,
read-base support for the 10-bp insertion, and any remaining
clipping/supplementary chains. Map the Illumina reads as an
additional line of evidence; their pre-existing poor mapping
near the original start is relevant, but they cannot
independently validate all ONT assembly structure.
Compare both candidates with the original Flye graph
and Pypolca sequence before any deposition decision.
Do not overwrite the original or update any NCBI record
on current evidence alone.

## NCPPB 2436: both local trial assembly references successfully generated

The user ran the versioned generator
`scripts/build_ncppb2436_junction_candidates.py` and
confirmed both unsubmitted, rotated FASTAs in local directory
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/`:

| Hypothesis | Sequence length | Internal candidate junction follows rotated base |
|---|---:|---:|
| `NCPPB_2436_trial_direct_rotated.fasta` | 5,328,439 bp | 5,228,439 |
| `NCPPB_2436_trial_gap10_rotated.fasta` | 5,328,449 bp | 5,228,439 |

Both candidates omit original Medaka2 chromosome bases
1–15,822 and start with original base 15,823 before a
100,000-bp circular rotation. Only the `gap10`
hypothesis adds `GTGGCGCATA` between the original
chromosome end and retained start. The manifest
`candidate_manifest.tsv` documents the parameters.

**Immediate test**: align exactly the Flye-input ONT reads
to each candidate, retaining supplementary/secondary
alignments, and measure primary molecule support across
the **internal** candidate junction; the putative read
continuity is a hypothesis until alignment results
are examined. Avoid direct comparison of whole-read
mapping percentages, since both references share >99%
of their sequence. Use reads with ≥300 bp matching
sequence on each side, inspect mapping qualities and
CIGAR operations at the junction, and compare local
insertions with the expected 10-bp sequence. Follow
with independent Illumina mapping and inspection of
the original Flye graph. Do not change deposited
assemblies on the current evidence.

Suggested commands:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
set -o pipefail
QC=ncppb-dec-26/hybracter-hybrid/processing/qc
READS="$QC/NCPPB_2436_filt_trim.fastq.gz"
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
for TAG in direct gap10; do
  REF="$OUT/NCPPB_2436_trial_${TAG}_rotated.fasta"
  BAM="$OUT/ont_trial_${TAG}.bam"
  minimap2 -ax map-ont --secondary=yes -N 10 -t 8 "$REF" "$READS" |
    samtools sort -@ 4 -m 1G -o "$BAM" -
  samtools index -@ 4 "$BAM"
  samtools flagstat "$BAM" > "$OUT/ont_trial_${TAG}.flagstat.txt"
  python3 scripts/count_ont_junction_spanners.py \
    --bam "$BAM" --chrom "NCPPB_2436_trial_${TAG}_rotated" \
    --flank 300 --boundary 5228439 \
    --out "$OUT/ont_trial_${TAG}.junction_spanners.tsv"
done
```

The existing spanning script tests ≥300 matched-reference
bases on each side, but **does not require an uninterrupted
CIGAR match block through the breakpoint**. This screen
cannot on its own distinguish the direct from the 10-bp
candidate; directly inspect insertion CIGAR or per-base
read support, and consider the impact of the shared
circular FASTA representation and different reference
lengths.

## NCPPB 2436: both trial junctions have 66 high-MAPQ ONT spanners

The user aligned the same **48,322 filtered/trimmed ONT reads**
to both rotated experimental references with minimap2
2.31-r1302 (`-ax map-ont --secondary=yes -N 10`),
then samtools sorted/indexed each local BAM. The
`count_ont_junction_spanners.py` results at **reference
boundary 5,228,439** were identical:

| Local candidate | Primary spanners, any MAPQ | Primary spanners MAPQ>=20 | Supplementary spanners |
|---|---:|---:|---:|
| `direct` (5,328,439 bp) | 66 | 66 | 2 |
| `gap10` (5,328,449 bp) | 66 | 66 | 2 |

The 66 reads show substantially better conventional
junction-spanning alignment representation at the
internally rotated candidate junction than at the
split ends of the unmodified Medaka2 reference.
**But equal counts cannot discriminate whether 10 bp
belong at the junction**, and the previous spanning
script permits insertions and deletions in CIGAR.
The change in reference rotation and representation
also matters; this is not a direct independent proof
that 15,822 bp are necessarily erroneous.

Added
[`scripts/audit_trial_junction_ont.py`](../scripts/audit_trial_junction_ont.py)
to compare candidate-specific ONT sequence evidence:
for primary MAPQ>=20 alignments with 100 reference-matching
bases on *each side* of the candidate locus, report
the local CIGAR insertion sequences around the direct
junction; for gap10, report the read strings covering
the ten reference bases and per-base support. Both
tests use the same ONT dataset and do not rerun mapping.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/audit_trial_junction_ont.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
python3 scripts/audit_trial_junction_ont.py \
  --bam "$OUT/ont_trial_direct.bam" \
  --chrom NCPPB_2436_trial_direct_rotated \
  --boundary 5228439
python3 scripts/audit_trial_junction_ont.py \
  --bam "$OUT/ont_trial_gap10.bam" \
  --chrom NCPPB_2436_trial_gap10_rotated \
  --boundary 5228439 --inserted GTGGCGCATA
```

A convincing result would show a predominant 10-base
insertion in the *direct* candidate and approximately
reference-matching read bases at all ten positions
in the *gap10* candidate. Even so, validate the
candidate against Illumina data, the Flye graph,
circularized/rotated alignment context, and other
parts of the chromosome before updating an NCBI record.
The local experimental FASTAs and BAMs must remain
uncommitted to Git.

## NCPPB 2436: ONT sequence audit decisively favours gap10 trial (25 December 2026)

The user ran `scripts/audit_trial_junction_ont.py` on the
two mapped ONT trial references, requiring MAPQ>=20
primary alignments with >=100 aligned reference bases
on each side of reference boundary 5,228,439.

| Measure | Trial direct (5,328,439 bp) | Trial gap10 (5,328,449 bp) |
|---|---:|---:|
| Anchored primary ONT molecules | 60 | 61 |
| Reads with precise `GTGGCGCATA` | **59** as a 10-bp insertion at boundary | **60** perfect matches across 10 reference bases |
| Outlier sequence | 1 13-bp insertion `GTGGCGCTGTACA` | 1 `GTGGCGCACA` (single position-9 difference) |
| Other nearby insertion calls | `TT` at offset -8 in one read | `TGT` at +7 in one read; `TT` at -8 in one read |

For the gap10 trial, per-position support is
61/61 matching at positions 1–8 and 10,
60/61 matching at position 9; all ten bases
are callable in 61 molecules. The two candidate
BAMs were generated independently by mapping the
**same** ONT reads to the alternative references,
so the molecule counts should not be added together
as independent observations. The consistency of
59/60 insertion observations in direct and
60/61 perfect matching observations in gap10
**strongly favours** `GTGGCGCATA` at the proposed
junction. It is possible that the single alternative
read reflects a sequencing error, but not yet proven.

**Current working reconstruction:**
trial `NCPPB_2436_trial_gap10_rotated`, **5,328,449 bp**,
original Medaka2 positions 15,823–5,344,261 retained
plus 10-bp proposed end-to-start junction sequence,
rotated by 100,000 bp. This remains **experimental,
not an approved replacement**. It is substantially
shorter than the Medaka2 5,344,261-bp version by
15,812 bp. Do not alter existing submissions.

**Next analysis:** align the same paired Illumina FASTQs
used by Hybracter to the gap10 and direct trial
references, then compare high-quality coverage of the
internal junction and the ten bases. Illumina evidence
comes from a different sequencing technology than ONT,
although it is the same sample used for polishing.
Assess proper-pair depth, junction-spanning read pairs,
per-base quality, and the full-genome coverage/breadth.
Then independently verify that the omitted original
prefix is not supported as a unique genomic structure
and whether Flye graph edge multiplicities explain
the discarded segment. Only after validation should
a final repolished circular reference be considered.

### Recommended next command: align independent Illumina reads

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
set -o pipefail
QC=ncppb-dec-26/hybracter-hybrid/processing/qc/fastp
R1="$QC/NCPPB_2436_1.fastq.gz"
R2="$QC/NCPPB_2436_2.fastq.gz"
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
for TAG in direct gap10; do
  REF="$OUT/NCPPB_2436_trial_${TAG}_rotated.fasta"
  BAM="$OUT/illumina_trial_${TAG}.bam"
  minimap2 -ax sr -t 8 "$REF" "$R1" "$R2" |
    samtools sort -@ 4 -m 1G -o "$BAM" -
  samtools index -@ 4 "$BAM"
  samtools flagstat "$BAM" > "$OUT/illumina_trial_${TAG}.flagstat.txt"
done
echo '=== Candidate Illumina flagstats ==='
for TAG in direct gap10; do
  echo "=== $TAG ==="
  grep -E 'primary mapped|properly paired' "$OUT/illumina_trial_${TAG}.flagstat.txt"
done
```

Subsequent: run a targeted high-quality pileup at
gap10 trial coordinates 5,228,440–5,228,449,
check pair-supported coverage across 5,228,439,
and compare direct trial insertion calls.
For a truly circular chromosome, original
FASTA linearization ends still need special treatment
(e.g. rotated replicates or duplicated terminus).

## NCPPB 2436: Illumina global mapping to both trial references completed

The user mapped the same paired-end `fastp` Illumina FASTQs
with minimap2 v2.31-r1302 `-ax sr` to the
`direct` and `gap10` rotated trial references
and sorted/indexed the BAMs at
`short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25/`.

| samtools flagstat metric | Direct candidate | Gap10 candidate |
|---|---:|---:|
| Primary mapped reads | 10,910,941 (99.77%) | 10,910,941 (99.77%) |
| Properly paired | 10,858,682 (99.29%) | 10,858,684 (99.29%) |

The difference in proper pairing (2 reads across
~10.9 million mapped reads) is negligible and **does
not independently discriminate candidate structures**.
Both references are otherwise identical; a global
mapping comparison was never expected to resolve the
10-bp junction. ONT results still strongly favour
`GTGGCGCATA` at the junction, but Illumina local
depth and nucleotide support have not yet been
quantified. No deposited assembly should be replaced yet.

Next inspect base quality-filtered, MAPQ-filtered
Illumina depth across the rotated junction and at the
ten proposed bases; then inspect local insertion CIGARs
on the `direct` candidate and determine whether
paired Illumina reads span the junction.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
for TAG in direct gap10; do
  CHR="NCPPB_2436_trial_${TAG}_rotated"
  BAM="$OUT/illumina_trial_${TAG}.bam"
  REF="$OUT/${CHR}.fasta"
  samtools faidx "$REF"
  echo "=== $TAG: Illumina base-quality-filtered depth (120 bp around junction) ==="
  samtools depth -aa -q 20 -Q 20 -r "$CHR:5228380-5228510" "$BAM" |
    awk 'NR==1{min=$3;max=$3} {sum+=$3;n++;if($3<min)min=$3;if($3>max)max=$3;if($3==0)zero++}
         END {printf "positions=%d mean=%.2f min=%d max=%d zero=%d\n",n,sum/n,min,max,zero}'
  echo "=== $TAG: local pileup depth ==="
  samtools mpileup -f "$REF" -q 20 -Q 20 -d 100000 \
    -r "$CHR:5228435-5228454" "$BAM" 2>/dev/null |
    cut -f 1-4
done
```

**Caveat**: a 10-bp inserted segment might be
supported by ONT but too short to uniquely anchor
Illumina read mappings. Illumina depth and base
agreement must be interpreted together with local
CIGAR and properly paired spanning-read evidence,
not as proof of correct global sequence structure.

## NCPPB 2436: local Illumina depth supports gap10 over direct junction

The user measured filtered Illumina depth using
`samtools depth -aa -q 20 -Q 20` over the 131-bp
rotated trial reference interval 5,228,380–5,228,510,
and printed a high-quality `samtools mpileup` depth
excerpt at 5,228,435–5,228,454.

| Metric | Direct trial | Gap10 trial |
|---|---:|---:|
| Mean depth across 131 bp | 194.1x | **216.6x** |
| Minimum depth | 122x | **159x** |
| Bases with zero depth | 0 | 0 |
| Depth at base 5,228,438 | 146x | 156x |
| Depth at base 5,228,439 (before junction) | **65x** | **158x** |
| Depth at base 5,228,440 | **11x** | **157x** |

Across all ten proposed gap10 reference bases
(5,228,440–5,228,449 inclusive), filtered
Illumina pileup depths were 155–160x, with
no sharp dip. In the direct trial reference,
depth sharply drops across the adjacency,
consistent with alignment perturbation when
the authentic ten-base sequence is missing.
The local data reinforce ONT junction
sequence evidence and favour gap10, but
**coverage alone does not measure base identity**:
a nucleotide-level check is still required.

Added the reproducible
[`scripts/summarize_ncppb2436_illumina_junction.py`](../scripts/summarize_ncppb2436_illumina_junction.py)
to parse quality-filtered `samtools mpileup`
and count actual reference matches, mismatches,
insertions and deletions at the local junction.
It accepts BAM/reference/chrom/boundary and
optional ten-base reference insertion and
uses MAPQ>=30 and baseQ>=30 by default.
Test both original candidate BAMs:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
python3 -m py_compile scripts/summarize_ncppb2436_illumina_junction.py
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
for TAG in direct gap10; do
    CHR="NCPPB_2436_trial_${TAG}_rotated"
    echo "=== ${TAG}: Illumina nucleotide audit ==="
    if [ "$TAG" = gap10 ]; then INSERT="GTGGCGCATA"; else INSERT=""; fi
    python3 scripts/summarize_ncppb2436_illumina_junction.py \
      --bam "$OUT/illumina_trial_${TAG}.bam" \
      --reference "$OUT/${CHR}.fasta" \
      --chrom "$CHR" --boundary 5228439 \
      --inserted "$INSERT" \
      | tee "$OUT/illumina_trial_${TAG}.junction_base_audit.txt"
done
```

**Next validation priorities:** examine exact Illumina
matching-base fractions across all 10 bp in gap10;
look for the 10-base inserted sequence anchored
after coordinate 5,228,439 in direct;
then assess whether the original omitted
15,822-bp sequence includes any unique,
independently read-supported material. Verify
whole-genome depth and circular continuity.
Both candidates remain experimental; no NCBI
replacement is justified yet.

## NCPPB 2436: Illumina base-level validation strongly confirms GTGGCGCATA (25 Dec 2026)

The user ran `scripts/summarize_ncppb2436_illumina_junction.py`
using MAPQ >=30, baseQ >=30 and the existing Illumina BAMs
against both trial sequences, capturing the outputs in
`illumina_trial_direct.junction_base_audit.txt` and
`illumina_trial_gap10.junction_base_audit.txt`.

**Direct reference (no 10 bp):** the pileup at base
**5,228,439** reports 54 reference-matching observations
and **42 insertion calls of exactly `GTGGCGCATA`**,
with no other insertion sequences reported at that
position. Depth drops to 1 at adjacent position 5,228,440
under these strict filters, illustrating the mapping
disruption caused by the absent bases.

**Gap10 reference:** the ten proposed bases
**5,228,440–5,228,449** have read-match counts
`156,153,154,157,155,153,153,153,153,151`,
respectively, equal to the reported pileup depth at
every base. No mismatches, inserted/deleted bases or
other symbols were reported at any of those ten
positions. Neighbouring bases were also fully matching
under these filters. This is very strong **independent
sequencing-platform corroboration** of the local
junction nucleotide sequence first inferred from
ONT molecules. These are filtered read observations,
not necessarily independent DNA fragments, because
overlapping paired mates may require additional
deduplication/overlap handling.

The **leading experimental sequence hypothesis** is
now the 5,328,449-bp `gap10` assembly. The direct
candidate is strongly disfavoured for the junction.
**Do not yet replace NCBI data**: the 15,822-bp
discarded Medaka2 prefix must be analysed for
uniqueness, redundancy, retained homologous sequence,
and read evidence of genuine genome structure. The
sequence could be an incorrectly resolved terminal
graph repeat, but graph topology and exact structure
remain incompletely validated.

### Next: investigate the omitted reference prefix

Make a separate FASTA of the original 15,822 bp,
align it to the proposed 5,328,449-bp candidate,
and inspect alignment coverage and orientation;
do not infer that a single local alignment
proves all removed bases are redundant. A self-
comparison against the old chromosome end may
also be informative. Summarise PAF alignments,
including query coverage, identity and reference
coordinates, and use follow-on short- and long-read
evidence to test any unmapped fraction.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
OUT=short-read-first/local-reports/NCPPB_2436/trial_junction_2026_12_25
REF=ncppb-dec-26/hybracter-hybrid/processing/complete/medaka_rd_2/NCPPB_2436/consensus.fasta
python3 - "$REF" "$OUT/omitted_prefix_15822.fasta" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = ''.join(line.strip() for line in p.open() if not line.startswith('>'))
assert len(s) == 5344261
q = s[:15822]
with Path(sys.argv[2]).open('w') as fh:
    fh.write('>NCPPB_2436_Medaka2_original_bases_1_to_15822\n')
    for i in range(0,len(q),80):
        fh.write(q[i:i+80]+'\n')
print('Extracted', len(q),'bp')
PY
minimap2 -x asm5 -c -N 20 \
 "$OUT/NCPPB_2436_trial_gap10_rotated.fasta" \
 "$OUT/omitted_prefix_15822.fasta" \
 > "$OUT/omitted_prefix_vs_gap10.paf"
echo '=== Aligned omitted-prefix blocks, sorted by query start ==='
sort -k3,3n "$OUT/omitted_prefix_vs_gap10.paf" |
 awk -F '\t' 'BEGIN{OFS="\t"; print "q_start0","q_end0","strand","target_start0","target_end0","matches","aligned_block","identity"} 
 {print $3,$4,$5,$8,$9,$10,$11,($11 ? $10/$11 : 0)}'
```

The target coordinates are on a rotated candidate
reference, and alignment coverage may be fragmented
by inverted repeats and rearrangements; inspect
their query intervals before drawing conclusions.
Further validation should include raw-read support
for unique portions, coverage across the candidate
whole genome, and bacterial chromosome circularity.

## NCPPB 2436: 98.8% of omitted 15,822-bp prefix aligns to an inverted retained homolog

The user extracted the original Medaka2 bases 1–15,822
as a *separate local diagnostic FASTA* and mapped them
to `NCPPB_2436_trial_gap10_rotated.fasta` with
minimap2 2.31 `-x asm5 -c -N 20`. Three reverse-
strand PAF alignments were reported:

| Omitted-prefix query [0-based start,end) | Aligned query interval (bp) | Target [0-based start,end), rotated gap10 candidate | Approx matches/block | Strand |
|---|---:|---|---:|---|
| 56–4,522 | 4,466 | 5,217,876–5,222,345 | 98.44% | − |
| 4,567–5,929 | 1,362 | 5,216,462–5,217,826 | 99.41% | − |
| 6,016–15,822 | 9,806 | 5,206,558–5,216,376 | 98.89% | − |

Thus 15,634 / 15,822 = **98.8% of the omitted
query bases occur within reported alignment intervals**;
188 bp are outside the three intervals (prefix 0–55,
gaps 4,522–4,566 and 5,929–6,015). This is *not*
99% exact redundancy: the matched blocks are
98.4–99.4% identical, and the omitted prefix may
include copy-specific variants and small unaligned
intervals. This strong inverted-homology signal
fits Flye's `-3,-2,1,2,3` graph path and
the original terminal-reverse-similarity observation.
**Working interpretation:** the original Flye assembly
probably extends incorrectly into inverted graph
edges. **Important alternative:** some part of
the divergent inverted repeat is genuine biological
sequence. The gap10 trial's end-to-position-15,823
junction is strongly ONT- and Illumina-supported,
but this does **not alone prove that no distinctive
prefix sequence should be retained elsewhere**.

Next examine primary alignments to the **original
Medaka2** reference, comparing depth of the suspect
original prefix with the terminal homolog at the
opposite end. Examine ONT and Illumina separately
and exclude secondary and supplementary alignments
to avoid double counting. The following short
summary provides 1-kb bins (or the shorter final
bin) of coverage within the original prefix,
with MAPQ>=20:

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
D=short-read-first/local-reports/NCPPB_2436
for DATA in illumina ont; do
  BAM="$D/${DATA}_vs_medaka2.bam"
  echo "=== $DATA: original Medaka2 bases 1-15822 ==="
  if [ "$DATA" = illumina ]; then Q=20; else Q=10; fi
  samtools depth -aa -G 0x900 -q 20 -Q "$Q" \
    -r contig_1:1-15822 "$BAM" |
    awk 'BEGIN{OFS="\t";print "bin_start","bin_end","mean_depth","zero_depth_pct"}
      {bin=int(($2-1)/1000); n[bin]++;sum[bin]+=$3;if($3==0)z[bin]++}
      END{for(i=0;i<=15;i++) if(n[i]) {
        end=(i==15?15822:(i+1)*1000)
        printf "%d\t%d\t%.2f\t%.1f%%\n",i*1000+1,end,
          sum[i]/n[i],100*z[i]/n[i]
      }}'
done
```

Important: the original reference's nonunique inverted
copies may attract reads to one copy preferentially;
even MAPQ-filtered depth is *not* absolute biological
copy-number proof. If depth is exceptionally low
over the omitted region while the retained homolog
is well supported, this strengthens the trimming
hypothesis. A stronger final check will analyse
copy-distinguishing SNPs/k-mers against original
reads, potentially including unmapped ONT reads,
and validate genome-wide coverage and structural
consistency before considering NCBI replacement.

## NCPPB 2436: original prefix has near-zero high-quality primary read depth (25 December 2026)

The user successfully completed a 1-kb-bin depth analysis
over original Medaka2 `contig_1:1-15822`, using existing
`illumina_vs_medaka2.bam` and `ont_vs_medaka2.bam`,
`samtools depth -aa -G 0x900 -q 20 -Q 20` (Illumina)
or `-Q 10` (ONT). Note the samtools **depth** flag
semantics: `-q` specifies **minimum base quality**
and `-Q` specifies **minimum mapping quality**.
The `-G 0x900` option removes secondary and
supplementary alignments.

Illumina depth is mostly **0.01–1.25x** across
each of the 16 bins, with **48.1–99.4%** zero-depth
positions in the first 15 bins; the terminal 822-bp
bin has 0.94x mean and 68.7% zeros.
ONT depth is **0.73–1.23x** across the first 12 kb,
increasing to **2.79x** (12–13 kb), **3.58x** (13–14),
**3.84x** (14–15), and **4.98x** (15–15,822);
ONT zero-coverage fractions are mostly about 7–27%
before 12 kb and close to zero over 12–15.8 kb.

These depths are profoundly lower than Flye's
reported ~90x whole-genome ONT coverage. Combined
with the 98.8% reverse-oriented homologous alignment
of the omitted sequence to the retained chromosome,
Flye's `-3,-2,1,2,3` graph path and the **independently
ONT- and Illumina-supported gap10 junction**, they
strongly favour an incorrectly represented terminal
extension or repeat resolution in the original
Flye-derived sequence. This is a
**hypothesis supported by evidence**, not yet a
proof of the exact biological copy structure.

Caveat: the original terminal sequences have a
divergent reverse-oriented homolog, and aligner
read-placement preferences and stringent MAPQ filters
can artificially reduce depth in one copy.
Comparing the original contig's *retained homolog*
(near 5,322–5,338 kb, corresponding to the rotated
trial target 5,206–5,222 kb) and an unrelated
well-supported chromosome interval is the immediate
control. Assess whole-candidate depth with Illumina
and ONT, investigate copy-specific allele support,
and check whether any of the 188 query bases
outside the three homologous alignment blocks
are uniquely supported. Do not alter the
original submitted genome or interpret a circular
chromosome as established from alignment alone.

### Next: control depth over homologous end and core (original BAMs)

The original reference is 5,344,261 bp. The
trial reference has been circularly rotated by
100,000 bp; to compare to the **original** BAM,
the trial target positions of the omitted-prefix
homolog map approximately to original positions
**5,322,381–5,338,168** (rotated trial 0-based
positions 5,206,558–5,222,345, plus an offset
of 115,823 to convert to original 1-based coordinates).

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate genome-alignment
D=short-read-first/local-reports/NCPPB_2436
for DATA in illumina ont; do
  BAM="$D/${DATA}_vs_medaka2.bam"
  if [ "$DATA" = illumina ]; then MQ=20; else MQ=10; fi
  echo "=== $DATA ==="
  for ENTRY in "discarded:1-15822" "homolog:5322381-5338168" "core:1000000-1015786"; do
    LABEL=${ENTRY%%:*}; RANGE=${ENTRY#*:}
    samtools depth -aa -G 0x900 -q 20 -Q "$MQ" \
      -r "contig_1:$RANGE" "$BAM" |
    awk -v label="$LABEL" '
      {n++; total+=$3; if($3==0)zero++}
      END{printf "%s\tpositions=%d\tmean_depth=%.2f\tzero_pct=%.1f%%\n",
                 label,n,(n?total/n:0),(n?100*zero/n:0)}'
  done
done
```

After this, examine reads supporting the distinguishing
variants in the excluded versus retained homolog.
A high-depth retained homolog and low-depth excluded
prefix would be consistent with erroneous terminal
graph extension; it would not by itself distinguish
a genuine but hard-to-map repeat from an error.

## NCPPB 2436 — paused 25 December 2026; handover and next steps

**Handover:** [NCPPB_2436_HANDOVER.md](NCPPB_2436_HANDOVER.md).
The user is taking a break, and all analysis should pause here until
they choose to resume. Do **not** change existing submitted assemblies.

The latest original-Medaka2 read-depth control compared the suspect
original 15,822-bp prefix, a 15,788-bp interval of its inverted retained
homolog, and a 15,787-bp unrelated chromosome core region, using
primary alignments only, minimum baseQ 20, and minimum mapping quality
20 (Illumina) or 10 (ONT):

| Original Medaka2 interval | Illumina mean depth | Illumina zero depth | ONT mean depth | ONT zero depth |
|---|---:|---:|---:|---:|
| Original 1–15,822 | **0.63x** | **68.9%** | **1.58x** | **10.8%** |
| Homolog 5,322,381–5,338,168 | **126.00x** | **6.9%** | **67.76x** | **0.0%** |
| Core 1,000,000–1,015,786 | **282.22x** | **0.0%** | **71.25x** | **0.0%** |

The extremely low depth of the omitted prefix and the homolog's
much stronger coverage reinforce the current interpretation of
an incorrectly assembled terminal graph repeat. Nevertheless,
the homolog's Illumina coverage is lower than the core, and
read-placement ambiguity means exact copy structure still requires
validation. The **5,328,449-bp gap10 trial remains the leading
experimental reconstruction**: its junction is strongly supported
by both sequencing platforms (42 exact Illumina 10-bp insertion
calls against the direct-join reference; 151–157 matching Illumina
observations per position against gap10; 60/61 anchored ONT reads
perfectly match gap10). It is not approved for NCBI replacement.

**Resume with:** assess distinguishing alleles of omitted vs retained
inverted sequence (including 188 bp outside mapped blocks),
fine-scale retained-homolog depth and candidate whole-genome QC,
then evaluate circular-aware final polishing and accession update.
All raw data, BAMs, and experimental FASTAs stay local; only
scripts, summaries and this handover are committed.


## Historical circular-contig audit

The initial 27 December 2026 scan identified 43 circular-labelled FASTA records across 16 historical isolates and eight project directories. These are provisional assembly records, not confirmed plasmids; filtered/unfiltered outputs overlap and chromosome-sized circular records occur. See [the dated inventory](HISTORICAL_CIRCULAR_CONTIG_SCREEN_2026-12-27.md) and [retrospective plasmid audit handover](RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md).
