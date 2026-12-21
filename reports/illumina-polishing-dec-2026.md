# Contribution of Illumina short-read polishing after ONT assembly

> **For a concise answer to Paul's question, read the [one-page executive summary](illumina-polishing-executive-summary.md) first.** The remainder of this report retains the chronology, methods and detailed exploratory findings.

**Briefing for Paul, Sequencing Facility — 21 December 2026**

## Terminology

This report uses **single-nucleotide difference (SND)**, or **single-base substitution**, for an aligned difference between successive assembly stages of the same isolate. Such differences are not biological single-nucleotide polymorphisms (SNPs), nor can we assume that every polishing change is a verified correction. The MUMmer `dnadiff` output field is literally named `TotalSNPs`; when describing its numerical values we use **SNDs**. Indel bases are reported as bases affected, not necessarily distinct indel events.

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


## Additional rationale for Illumina sequencing: plan B if ONT fails

The comparisons above evaluate **polishing after a successful ONT-based assembly**. They do not capture a second practical benefit of sequencing the same samples with Illumina: when the ONT run produces insufficient usable reads or fails completely, Illumina data may still permit **short-read-only draft assembly** (for example using a suitable short-read assembler), provided there is enough Illumina coverage and quality. This can salvage the project or provide an interpretable draft without immediately repeating the long-read experiment. It is not itself hybrid polishing, and it cannot be evaluated by the number of polishing SNDs or indel bases.

An Illumina-only assembly is typically more fragmented than a successful ONT/hybrid assembly and may not resolve long repeats, chromosome circularisation or plasmid topology. Adequate Illumina data are not guaranteed to rescue every sample; contamination or poor DNA quality may affect both technologies. For the Facility's decision, the **failure/low-yield frequency, cost of resequencing, and value of a usable draft** should be considered alongside the measurable nucleotide-refinement benefit. Two incomplete NCPPB hybrid assemblies were omitted from the completed-isolate comparisons; this is a reason to examine their underlying QC and potential Illumina-only recoverability, **not evidence yet that they were rescued**.

## Batch-level sequencing economics and assembly triage

For moderate-to-large sample batches, the relevant cost comparison is **pre-emptive dual-platform sequencing of all samples** versus sequencing ONT first and requesting Illumina later on a case-by-case basis. Batching may reduce handling, scheduling and per-sample costs, and pre-emptive Illumina avoids a second submission or run when ONT output is inadequate. This is a practical argument for Illumina that is independent of how many SNDs its polishing stages introduce. It is not a measured cost-effectiveness result: actual run prices, batch composition, turnaround times, ONT failure frequencies, sequencing repeat costs and downstream requirements must be considered.

A suggested triage scheme is:

1. **ONT dataset adequate:** assemble using the ONT-first Hybracter workflow and use available Illumina reads for polishing; review completeness, read support, contamination and plasmid recovery.
2. **ONT run failed or too little usable ONT data, Illumina adequate:** initiate an **Illumina-only short-read-first draft assembly** (e.g. a documented SPAdes or Unicycler short-read workflow), rather than forcing a low-coverage long-read assembly. Evaluate read coverage, contamination, assembly fragmentation, completeness and likely plasmid recovery. The draft may suffice for species identification, gene-content surveys and some comparative genomics; it will not necessarily support complete-genome claims or fine-scale structural inferences.
3. **Neither dataset adequate:** flag the isolate for sample/QC review and possible resequencing, rather than reporting a low-confidence genome.

The **short-read-first rescue path** is not equivalent to ONT-first hybrid polishing, and the two outputs should be labelled accordingly in metadata and any manuscript. In the NCPPB batch, the two incomplete Hybracter samples are candidates for assessing this strategy; the existing evidence does not establish that Illumina-only assemblies of them have already succeeded.

## Small plasmids: use a complementary short-read-first assembly even when ONT succeeds

The role of short-read assembly is not limited to failed ONT runs. **Small plasmids may be missed in long-read-first assemblies**, due either to library-preparation bias or long-read assembler behaviour. Published work finds that small plasmids (especially <20 kb) can be underrepresented in **ONT ligation** libraries, while **rapid** preparations are less susceptible to this particular bias; see [Wick et al., *Recovery of small plasmid sequences via Oxford Nanopore sequencing*](https://pmc.ncbi.nlm.nih.gov/articles/PMC8549360/). Published studies also describe recovery of plasmids from Illumina-only or short-read-first Unicycler assembly graphs that were absent from ONT-only assemblies ([Wick & Holt, *Assembling the perfect bacterial genome using Oxford Nanopore and Illumina sequencing*](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010905); [*Long read genome assemblers struggle with small plasmids*](https://pmc.ncbi.nlm.nih.gov/articles/PMC10272865/)).

The ONT library used for project 12388 was prepared with a rapid barcoding kit, so the specific ligation-associated depletion should **not** be assumed for this dataset. Nevertheless, a **parallel short-read-first assembly/graph inspection** is justified when small plasmids matter, including for isolates whose Hybracter chromosome assembly is complete. Compare circular short-read contigs and assembly-graph paths with Hybracter plasmid predictions, examine Illumina and ONT read coverage, and evaluate repeats and possible cross-barcode contamination before declaring an additional plasmid. Small-plasmid recovery and plasmid structure are **separate study outcomes** from chromosome SND/indel polishing counts. The present dataset has not yet demonstrated additional recovered plasmids.

This creates a third practical value of Illumina: **plasmid discovery**, complementing **base-level consensus refinement** and **fallback draft assembly** when ONT yield is inadequate.

## Interpretation and recommendation

Illumina does contribute additional, usually small modifications to the chromosome consensus after ONT/Medaka polishing, and most observed Slovenian edits coincide with improved ALE read-support scores. This is evidence of added sequence refinement, especially involving small indels, **not proof of the actual error rate or of the cost-effectiveness of hybrid sequencing for every isolate**.

A rigorous decision on whether to sequence Illumina reads routinely requires paired ONT-only versus hybrid runs (same isolates and comparable computational workflows), an independent high-confidence reference or validation, plus accuracy, gene-frame integrity, plasmid recovery, sequencing cost and turnaround time. In the meantime, the current data support retaining Illumina where small base-level errors matter **and as a short-read-only contingency when ONT yield is inadequate**, while evaluating which isolates need it routinely.

**Reproducibility:** docs/hybracter-polishing-qc.md and the existing si-dec-2026/polishing-qc/results-all QC outputs.


## Follow-up: predicted gene consequences (21 December 2026)

We additionally compared Prodigal gene predictions made on the Medaka-2 and
final Pypolca chromosomes (same annotation program and the existing stage
metrics). **14 of the 23 chromosomes had different numbers of predicted
coding sequences** after Illumina polishing: 10 had fewer CDS, four had more,
and nine had unchanged CDS counts. Across chromosomes, the total declined by
20 predicted CDS. Eight chromosomes had fewer predicted proteins under 100
amino acids, two had more, and 13 were unchanged.

This matters because even one small indel may affect several gene predictions.
However, a changed CDS count does **not** demonstrate the rescue of a
frameshift or improved biological annotation: matching loci and short-read
evidence need to be examined before making that conclusion.

Cases prioritised for local validation: sample 17 (one deletion, five fewer
predicted CDS); sample 13 (two deletions, six more CDS); sample 20 (seven
substitutions plus one insertion, unchanged CDS count); and sample 28 (one
deletion, one additional CDS, and slightly worse ALE support). The existing
Prodigal outputs can be compared by coordinates, with care about sequence
rotations and changed reading frames.

The derived per-sample data are in
[gene_prediction_changes.tsv](../si-dec-2026/polishing-qc/results-all/gene_prediction_changes.tsv),
produced with
[compare_polishing_gene_predictions.py](../scripts/compare_polishing_gene_predictions.py).
Methods and limitations:
[hybracter-polishing-gene-effects.md](../docs/hybracter-polishing-gene-effects.md).

**Updated interpretation:** The facility's hybrid sequencing provides
measurable post-ONT sequence refinement that sometimes alters predicted
genes. We still cannot infer how many actual errors were corrected, whether
the changed gene calls are more accurate, or whether the incremental
benefit justifies the additional sequencing cost without an independent
ONT-only versus hybrid benchmark.


## New question: does ONT yield or read quality affect Illumina's contribution? (21 December 2026)

This is now a priority analysis, rather than a resolved finding. The two Hybracter input manifests specify an expected genome size of 4.8 Mb and example post-filter ONT QC outputs show about 480 Mb (approximately 100x) of retained ONT sequence. This suggests that the assembled ONT input was standardised to a fixed read budget. Consequently, correlation between post-filter ONT volume and number of Illumina edits may be uninformative even if the original sequencing yields differed substantially.

The repository contains ONT read-length summaries and read counts, plus reported ONT and Illumina coverages. It does not yet establish the original per-isolate ONT yield or direct basecalling Q-score distributions. We have added a reproducible join/correlation script: [ont_polishing_covariates.py](../scripts/ont_polishing_covariates.py), with a study plan: [ONT coverage and quality](../docs/ont-polishing-coverage-quality.md). The analysis should be run on the full Hybracter output and interpreted cautiously; no association is reported yet.

For Paul's final decision about whether Illumina is worth generating, the strongest evidence would be independently validated assembly accuracy across replicated ONT downsampling levels, with controlled read-quality differences, rather than simply polishing counts. The briefing and covering email should be finalised after this analysis and the NCPPB net sequence comparisons are complete.


## ONT input quantity/read length versus additional Illumina polishing (21 December 2026)

The local covariate script was run successfully across 48 project samples. For 23 isolates per project it could join stagewise Illumina polishing comparison-block counts to filtered ONT read metrics (NCPPB: 23; Slovenian: 23). A further two NCPPB assemblies were incomplete and are not included in these correlations. Slovenian net sequence-edit data were available for 23 samples; NCPPB net sequence-edit calls were not yet available.

Exploratory Spearman coefficients (rho):

| Predictor | NCPPB: gross blocks (n=23) | Slovenian: gross blocks (n=23) | Slovenian: net edits (n=23) |
|---|---:|---:|---:|
| Retained ONT bases (post filtering) | -0.450 | +0.013 | +0.105 |
| ONT read N50 | -0.205 | -0.097 | +0.023 |
| ONT average read length | -0.137 | -0.088 | +0.023 |
| Illumina read coverage | -0.059 | -0.073 | -0.172 |
| ONT coverage | NA: no variation | NA: no variation | NA: no variation |

The NCPPB retained-ONT-bases versus gross-block correlation is moderately negative. The Slovenian dataset shows no analogous pattern, so it would be premature to infer that higher ONT yield reduces the need for Illumina. Even in NCPPB, the post-filtering read quantity appears to have been capped around 100x (see above); modest differences near a filtering threshold, outliers, chromosome length and biological/sample differences could influence the association. Read N50 showed only weak associations and is not a proxy for basecalling quality. The measured ONT coverage was constant, so its effect cannot be estimated at all here.

**What is still needed:** Original pre-filter ONT yield and read-level Phred Q-score information from the Sequencing Facility; net sequence alignments for the NCPPB chromosome assemblies; plots with individual samples/outliers; and a controlled ONT downsampling experiment with independent validation to establish whether more/better ONT reads materially reduce the value of additional Illumina sequencing. Do not compare the 23 NCPPB gross difference-block counts directly with the 23 Slovenian net-edit counts as if the metrics were interchangeable.

Command: `python3 scripts/ont_polishing_covariates.py ncppb-dec-26 si-dec-2026 --counts polishing-analysis/stage_counts.tsv --out polishing-analysis/ont_vs_polishing.tsv`. The source TSV is currently on the local server; commit the small derived TSV when reviewed if it is to become part of the permanent analysis record.

## Outlier review of Hybracter comparison blocks (21 December 2026)

The project-level stage summary was sorted by reported Illumina comparison
blocks, with filtered ONT yield and read N50 taken from each Hybracter
seqkit output. All 23 NCPPB samples had approximately 479.59-479.98 Mb
of ONT data retained. In Slovenian isolates this was approximately
479.14-479.86 Mb. These exceptionally narrow ranges further support
the interpretation that the assembler uses an approximately fixed
post-filtering ONT read budget, not varying original sequencing yield.

| NCPPB isolate | Gross Illumina difference blocks | Retained ONT (Mb) | ONT read N50 (bp) |
|---|---:|---:|---:|
| NCPPB_2436 | 301 | 479.59 | 12,965 |
| NCPPB_2755 | 141 | 479.87 | 29,493 |
| NCPPB_2982 | 110 | 479.84 | 30,257 |
| NCPPB_2388 | 87 | 479.84 | 34,813 |
| NCPPB_761 | 66 | 479.98 | 33,744 |
| NCPPB_1593 | 0 | 479.93 | 32,915 |

Five isolates contributed **705 of the 765** gross reported Illumina
difference blocks (92.2%) across the 23 NCPPB isolates. NCPPB_2436
alone contributed 301 (39.3%). In contrast, the largest Slovenian count
was eight blocks in sample 20. **These are not net variant counts** and
cannot be compared directly with net alignment edits.

Because retained ONT read volume varies by less than 1 Mb around a
480 Mb target, the negative NCPPB Spearman coefficient (rho=-0.450,
based on the unrounded source TSV) does not provide convincing
evidence that additional original ONT sequencing yield reduces
Illumina polishing. The exceptionally high counts in a few NCPPB
assemblies may arise from unusual genomic context, sequencing quality,
alignment behaviour or batch effects, and warrant direct inspection.

**New priorities:** inspect the Polypolish and Pypolca comparison
reports for NCPPB_2436, NCPPB_2755, NCPPB_2982, NCPPB_2388
and NCPPB_761; classify exact edits by genomic location, repetitive
sequence and coding context; compare the Medaka-2 and final
chromosomes to distinguish net corrections from reversals; retrieve
**unfiltered** ONT yield and Phred Q-score statistics from the
Sequencing Facility. If the sequencing runs were drawn from
different taxonomic groups, stratify by genome attributes before
attributing associations to the sequencing technology.

The comparison output was printed from the locally generated
`polishing-analysis/ont_vs_polishing.tsv` file. To preserve an auditable
record, this small TSV should be committed to GitHub after reviewing
the local working-tree state.


## Sequencing Facility QC records located (21 December 2026)

The original uploaded Facility report **P0272_261208_12388_nanoplot_output_by_sample.html** has been located and inspected. It includes sample-specific read-length, bases-by-read-length and **read length versus average read quality** (Phred-like Q-score) plots, including NCPPB_2436, NCPPB_1593, NCPPB_2755, NCPPB_2982 and Slovenian isolate 20. Thus ONT quality data exist and can be inspected now; the earlier suggestion to ask the Facility for the same QC plots was unnecessary. Unlike a numerical TSV, this particular HTML report embeds the plots as images: do not invent precise per-sample quality statistics from their appearance.

Facility notes **12388-long-reads-bioinformatics.md** document rapid adapter ligation library SQK-RBK114.96, PromethION FLO-PRO114M flowcells PBM97466/PBM98794, on-machine super-accurate basecalling model v5.2.0 400bps (Dorado Server 7.13.9, Dorado v1.3.2), adapter removal with Dorado CLI v1.2.0+f9443bb8, Filtlong v0.3.1 (reads shorter than 500 bp removed), and NanoPlot 1.43.0 QC. These are laboratory processing facts, not sample-level read quality estimates.

Preliminary visual inspection of read-length-versus-quality plots for NCPPB_2436 (301 Illumina comparison blocks) and NCPPB_1593 (0 blocks) shows broad, overlapping quality distributions; there is no defensible simple numerical Q-score difference established by visual comparison. The original length plots also differ, but the reported ONT read N50 is already available quantitatively from Hybracter QC.

**Next rigorous step:** find or generate the underlying per-sample NanoPlot summary statistics (yield/read Q scores), ideally from original post-Dorado/pre-Hybracter FASTQs or their companion NanoPlotStats.txt outputs; match samples to PBM97466/PBM98794 flowcells and investigate whether high polishing counts track Q-score distributions or known library-preparation issues. If the reports remain image-only, numerical measurements must be recomputed from retained FASTQ rather than estimated from plots. Separate raw read QC from the approximately 480 Mb capped Hybracter read input.


## Original Dorado sequencing-summary analysis: ready to run (21 December 2026)

Per-isolate compressed sequencing-summary files were confirmed on the sequencing server in `project-12388/P0272_261208_12388/09_QC_reports/`. Example headers contain the exact fields `passes_filtering`, `sequence_length_template` and `mean_qscore_template`. A sampled NCPPB_2436 read was marked TRUE and had mean Q22.37; an NCPPB_1593 sampled read was marked FALSE and had Q8.25. **Single reads are not representative of sample quality.** The summaries contain both pass and fail reads, which must be handled separately.

A reusable Python standard-library script, [summarise_dorado_qc.py](../scripts/summarise_dorado_qc.py), now calculates original yield, pass/fail yield, median mean-read Q, proportions of reads and bases carried by reads with mean Q>=20/30, and read-length distribution from every matched compressed summary. It then joins the summary with Hybracter polishing counts and calculates preliminary project-specific Spearman correlations. Exact run instructions and caveats are in [dorado-qc-illumina-polishing.md](../docs/dorado-qc-illumina-polishing.md). **The results of this new script have not yet been generated on the sequencing server**, so no Q-score association is claimed here.

NCPPB_2436 provides an additional caution: of 187 extracted Polypolish comparison context regions, 46 are placed within 0-10 kb and 14 within 10-20 kb. That is 60/187 (~32%) of extracted context regions in the first 20 kb, not 60/300 individual edit events; distinguish assembly-origin alignment behaviour from genuine error hotspots before interpreting them.

The derived polishing summary tables were successfully rebased and pushed to GitHub at commit `8bd16f80`. The new ONT QC script is committed after that push and can be obtained via `git pull --ff-only` on a clean checkout.


## Original Dorado ONT read-quality association results (21 December 2026)

The new `scripts/summarise_dorado_qc.py` was run on the facility's compressed read-level sequencing summaries, with 25/25 NCPPB and 23/23 Slovenian QC files matched. Polishing comparison-block outcomes are available for 23 complete NCPPB and 23 Slovenian isolates. Net sequence-edit outcomes are available for the 23 Slovenian isolates, but **not** yet for NCPPB. The source table, `polishing-analysis/dorado_read_quality.tsv`, has been generated **locally** and should be reviewed/committed to GitHub to preserve a reproducible record.

Exploratory Spearman rank correlations (rho, n=23 per nonmissing outcome):

| ONT predictor from original sequencing summary | NCPPB gross comparison blocks | Slovenian gross comparison blocks | Slovenian net edit events |
|---|---:|---:|---:|
| Total ONT read yield (bp) | -0.0105 | -0.1490 | +0.0179 |
| Pass-read yield (bp) | -0.0105 | -0.1490 | +0.0179 |
| Median pass-read mean Q-score | -0.2073 | +0.0822 | +0.1606 |
| Percentage of pass bases within reads of mean Q >=20 | -0.3841 | -0.0031 | +0.0284 |
| Pass-read N50 | -0.5325 | -0.1400 | -0.0313 |

**Interpretation:** NCPPB Illumina comparison-block counts tend to be lower with longer original pass-read N50 and with a greater proportion of bases in high-mean-Q reads, but not with original total/pass sequencing yield. Corresponding associations are weak or absent in the Slovenian dataset. No association has yet been demonstrated between ONT read quality and independently validated correction of sequence errors. The NCPPB polishing blocks are **not** the same as net nucleotide edits and could be concentrated in a few problematic genomic regions, especially NCPPB_2436. We must assess outlier robustness and the possible influence of species/genome features or sequencing batch before inferring a mechanism or statistical significance.

The equality of reported total-yield and pass-yield coefficients is worth checking against the underlying TSV: it might reflect identical ranks across these particular samples and is not itself evidence of a bug. We should also confirm how many ONT sequencing-summary rows fail filtering, and ensure sample-to-barcode and pass/fail aggregation are correct. Q20-based fractions refer to the **mean Q of each read**, not individual base Q values.

**Immediate next work:** publish the derived sample-level aggregate QC TSV; inspect NCPPB_2436 and comparator sample QC values; run a leave-one-out rank-correlation sensitivity check for the NCPPB results and plot polishing blocks against pass-read N50 and high-Q read fractions. Complete NCPPB net sequence comparisons, then revisit the report to Paul.

## Sensitivity analysis and individual ONT QC comparisons (21 December 2026)

The committed leave-one-out analysis script was run against the 48 Dorado-summary sample records. For the 23 NCPPB genomes with reported Illumina comparison counts, **pass-read N50 versus gross Illumina comparison blocks** had Spearman rho=-0.5325. Removing any one sample yielded rho between -0.59587 and -0.46487 (minimum after removing NCPPB_1786; maximum after removing NCPPB_2436). Thus, the negative rank association is not solely a consequence of the NCPPB_2436 outlier, but could still reflect heterogeneous taxa, sample characteristics, chromosomal context or other confounders. The corresponding fraction of pass bases carried by reads with mean Q>=20 had rho=-0.38414 and leave-one-out range -0.57752 to -0.33164.

In Slovenian isolates the analogous associations were weak. Gross blocks versus pass-read N50: rho=-0.14003 (leave-one-out -0.24587 to -0.03041); versus fraction of pass bases in reads with mean Q>=20: rho=-0.00308 (leave-one-out -0.12423 to +0.10509). Slovenian **net edit events** versus pass-read N50: rho=-0.03133; versus Q20-read-base fraction: +0.02843 (both close to zero).

Representative original Dorado pass-read quality metrics:

| NCPPB sample | Gross Illumina blocks | Median mean-read Q | Pass bases in mean-Q>=20 reads | Pass-read N50 (bp) |
|---|---:|---:|---:|---:|
| NCPPB_2436 | 301 | 23.3097 | 83.327% | 11531 |
| NCPPB_2755 | 141 | 23.2160 | 81.712% | 12288 |
| NCPPB_2982 | 110 | 23.0265 | 81.864% | 11863 |
| NCPPB_2388 | 87 | 22.4784 | 78.976% | 14165 |
| NCPPB_761 | 66 | 22.8295 | 80.445% | 13130 |
| NCPPB_1593 | 0 | 23.1796 | 82.685% | 15098 |

NCPPB_2436 has **higher** median mean-read Q and high-Q-read-base percentage than NCPPB_1593, despite exhibiting 301 versus zero reported polishing blocks. Hence mean read Q alone is not a plausible general explanation for the striking difference. Differences in original pass-read N50 remain a possible contributor, but correlations cannot identify a cause.

**Critical remaining measurement:** NCPPB outcomes are *gross reported differences*, not net SND/indel events. Polypolish reports include multiple substitutions and indels per displayed context block, and NCPPB_2436 has unusually dense context regions in its first 20 kb. A complete independent Medaka-2 versus final Pypolca chromosome alignment, with locus-level and genome-wide change classification, is needed before drawing strong conclusions for Paul's sequencing-strategy question.

The generated `polishing-analysis/dorado_read_quality.tsv` and `polishing-analysis/dorado_outlier_sensitivity.tsv` remain on the server until explicitly committed; the script and interpretation methods are already versioned.

## NCPPB whole-assembly net SND/indel results and ONT QC associations (21 December 2026)

MUMmer `dnadiff` successfully compared ONT Medaka2 with hybrid Pypolca assemblies for all 23 complete NCPPB isolates (output on the bio-xanthomonas server: `polishing-analysis/ncppb_net_dnadiff.tsv`). Every sample reported 100.0% alignment coverage in both directions. Review detailed reports before assuming every alignment is unambiguous. Two isolates had zero aligned differences; 21 had at least one.

Across 23 samples, the resulting differences totalled **675 aligned SNDs and 124 indel bases (799 in aggregate)**, not 799 independently validated error corrections. The five largest totals were NCPPB_2436 (227 SNDs + 74 indel bases = 301), NCPPB_2755 (142 + 0 = 142), NCPPB_2982 (110 + 2 = 112), NCPPB_2388 (97 + 6 = 103), and NCPPB_761 (64 + 2 = 66). Together these five account for 724/799=90.6% of the aligned differences. This is substantially stronger than relying on stagewise reported comparison-block counts. NCPPB_2436's 301 net differences coincide numerically with its 301 reported stagewise blocks, but an exact match of totals is not evidence of positional concordance or true corrections.

To explore relationships to original ONT sequencing QC, the net total per isolate (SNDs + indel bases) was joined by sample ID to the **committed** `polishing-analysis/dorado_read_quality.tsv` and tie-aware Spearman correlations recomputed for the 23 complete NCPPB isolates. Preliminary results (descriptive, no p-values) are:

| Original ONT QC predictor | Spearman rho versus NCPPB net differences | Leave-one-out rho range | rho after excluding NCPPB_2436 |
|---|---:|---:|---:|
| Pass-read N50 | -0.5167 | -0.5861 to -0.4469 | -0.4469 |
| Pass bases in reads with mean Q >=20 (%) | -0.5152 | -0.7261 to -0.4818 | -0.7261 |
| Median pass-read mean Q | -0.3122 | -0.4549 to -0.2631 | -0.4549 |
| Original total yield (bp) | -0.0369 | -0.1199 to +0.1022 | +0.1022 |

The original **pass yield** has the same observed Spearman rho as total yield (-0.0369) for this set. These correlations were computed from the user-supplied `dnadiff` per-sample results and repository Dorado metrics; the NCPPB summary TSV is **not yet committed**. Importantly, a greater proportion of high-mean-Q reads and longer original reads both associate with fewer net polishing differences; total yield shows essentially no association. This remains observational: association with *amount of changes*, not independently verified correctness. Potential confounding includes taxonomic differences, GC, repeats, chromosome architecture, alignment ambiguities and sequencing batch.

**Next:** commit the small NCPPB `dnadiff` summary TSV after review. Exclude the full `polishing-analysis/dnadiff-work/` directory from Git. Compare SND and indel distributions and loci (especially the first 20 kb in NCPPB_2436) against independent Illumina/ONT mapped-read evidence and gene predictions; check 100% coverage and one-to-one alignments explicitly. The final message to Paul should distinguish quantitative changes from validated improvements.


## Planned short-read-first test across three December projects (21 December 2026)

A repeatable Illumina-only Unicycler planning/execution workflow is now available at [short_read_first_unicycler.py](../scripts/short_read_first_unicycler.py), documented in [short-read-first-unicycler-dec-2026.md](../docs/short-read-first-unicycler-dec-2026.md). The **first phase** focuses on incomplete Hybracter isolates NCPPB_1106, NCPPB_4353, Xcc-Murray HA14_1, HA14_2 and LPO1_4. Xcc-Murray 527 is also flagged for a separate assembly review: its Hybracter output is marked complete but spans approximately 10.8 Mb in two contigs. **Second phase:** run short-read-first assemblies for the 23 completed Slovenian isolates and other NCPPB/Xcc isolates to test recovery of candidate small plasmids missed by ONT-first assembly. Short-read assemblies are **not yet run or validated**; neither a rescue rate nor additional small-plasmid recovery can currently be claimed. Their assessment will provide a distinct empirical basis for the batch-economics argument, separate from base-level polishing statistics.


### Initial Illumina-only rescue result: NCPPB_1106 (21 December 2026)

A short-read-only Unicycler v0.5.1 assembly using the existing project-12388 Illumina pair produced **6,264,407 bp across 303 contigs** (N50 **76,771 bp**, longest contig **238,113 bp**, GC **58.49%**) for NCPPB_1106, whereas the incomplete Hybracter output contained **158,339 bp across five contigs**. CheckM2 v1.1.0 reported **100.0% estimated completeness and 0.56% estimated contamination** (specific neural-network model; 5,733 predicted CDS). This is compelling initial evidence for the **contingency value of Illumina-only assembly** when ONT-based assembly is unsuccessful, but it is a **fragmented draft**, not a closed genome. Species identification, independent read QC and contig-level contamination review are still needed. No circular contigs were indicated by Unicycler, and high-depth short graph segments must not be presumed plasmids. **Software warning:** CheckM2 emitted an `InconsistentVersionWarning` because a model saved with scikit-learn 1.6.1 was loaded using 1.10.0; verify compatibility and rerun if necessary before treating quality figures as final. The quality report is local at `short-read-first/checkm2-NCPPB_1106-v2/quality_report.tsv` and is **not yet tracked in GitHub**.


### Follow-up to Paul's question about Slovenian isolate 17

The **five fewer predicted CDS in isolate 17 are a net annotation-count difference, not evidence of five contiguous lost genes or a disrupted operon**. Direct comparison of the existing Medaka-2 and Pypolca Prodigal GFFs, accounting approximately for the one-base coordinate shift, found **4,212 unchanged CDS coordinates**, **18 unmatched original predictions** and **13 unmatched final predictions**. Altered predictions occur at dispersed loci; some are boundary shifts rather than entire gene losses. The exact deletion site, affected proteins and any gene-function/operon implications remain to be validated. See [sample 17 locus-review note](../docs/slovenian-17-prodigal-locus-review.md).
