# Retrospective plasmid-recovery audit — roadmap and handover

*Status: planned future workstream; documented 27 December 2026. Do not start bulk retrospective reassemblies until the current 46-genome survey is evaluated.*

## Scientific question

Across historical bacterial sequencing projects, how often are plasmids or other circular DNA elements supported by raw reads but absent from the submitted assembly, and how does this depend on the sequencing, read selection, plasmid assembler and assembly strategy?

**Separate four different endpoints:**
1. True plasmid sequences omitted from final reported assemblies.
2. Candidate sequences reconstructed internally but not emitted after a pipeline failure.
3. Unresolved plasmid-like or repeated/chromosomal DNA (uncertain origin).
4. No candidate found (a negative *screen*, not proof of plasmid absence).

**Do not conflate** Illumina polishing's nucleotide-level differences with small-replicon recovery, or interpret output contig count as plasmid count.

## Current motivating case: NCPPB 994

- Independent Illumina-only Unicycler contig 39, **15,957 bp**, `circular=true`, 3.94x relative assembly-graph depth.
- Original Hybracter final genome has **no plasmid sequences**; candidate produced no `minimap2 -x asm5` alignment to the final 5,092,155-bp chromosome.
- Hybracter/Plassembler's **internal** Unicycler GFA contains **the same complete circular nucleotide sequence** after reverse-complement and circular rotation, with one self-link; its hybrid finish subsequently failed because `plasmid_long.fastq` was not valid FASTA/FASTQ. Thus a **reporting/finishing failure**, not failure of internal short-read reconstruction.
- Competitive Illumina mapping: **100% breadth**, ~**1,402x** mean depth (about fourfold chromosome depth), ~MAPQ60; **1,333** high-quality alignments from **911 distinct read-pair templates** span the original circular junction, with balanced strands.
- Upstream Facility Filtlong ONT: **16,057 distinct read names** with high-MAPQ candidate alignments; Hybracter-selected ~100x ONT subset: **zero**. **16,055/16,057** candidate-aligning upstream reads are below the selected dataset's **observed 24,405-bp minimum length**. The installed Hybracter workflow invokes `filtlong --target_bases ... --min_mean_q ... --min_length ...`; verify actual per-run parameter values before claiming a hard length cutoff.
- **Biological status:** strongly supported circular DNA, **putative plasmid**; annotation, isolate origin, contamination controls and release decisions pending. Do not assert fully validated native plasmid.

See the [current Unicycler survey and detailed evidence](../docs/short-read-first-unicycler-dec-2026.md).

## Current cohort and required denominator discipline

The primary controlled study is **46 complete Hybracter genomes**: **23 NCPPB plus 23 Slovenian**. Six-sample Unicycler pilot finished; the rest of the project-wide Illumina-only survey was started in a detached screen session on **27 December 2026**. Check the final run TSV before declaring success.

NCPPB **1106 and 4353** were historical short-read rescue cases with *incomplete* Hybracter output, and **must not be included in the primary 46-genome denominator**. NCPPB 4353 has a provisional **40,955-bp** `circular=true` Unicycler contig (relative depth 1.95x); biological identity and comparison to prior assemblies pending. Interim grep in Slovenian isolate outputs found no circular-labelled records, but the survey was still in progress.

## Retrospective cross-project strategy

1. **Inventory before computing:** for each isolate, record project and repository, strain ID and synonyms, taxonomy, Illumina/ONT data accessions and on-disk locations, sequencing protocols, assembly software/versions, read selection settings, plasmid calls and their supporting graph/FASTA, current public assembly accession and submission status.
2. **Triage by information gain:** prioritize ONT-first/hybrid assemblies with available paired Illumina reads, plasmid-negative final output, known plasmid-finish failures, or long-read read-selection bias. Include previously plasmid-positive isolates as controls. Include historical short-read-only and ONT-only projects as comparison strata if appropriate data exist.
3. **Reuse existing assemblies:** check historical Unicycler/SPAdes/Plassembler outputs and graphs first; only run new Illumina-only assemblies where necessary. Launch in small batches, with controlled disk use, reproducible manifests, checksums and restart-safe output handling.
4. **Screen broadly:** retain `circular=true` records, small noncircular candidates and ambiguous GFA components. Compare each candidate against *the full original assembly* and plasmid assembler intermediate outputs to distinguish truly unrecovered from assembled-but-not-reported molecules.
5. **Validate independently:** competitive read coverage, read-pair junction evidence, upstream/selected ONT reads, marker genes (replication/maintenance), known plasmid similarity, cross-sample sequence comparisons to assess contamination, and any strain history.
6. **Summarize results:** use a version-controlled candidate registry with values `not_screened`, `candidate`, `junction_supported`, `plasmid_supported`, `rejected` or `unresolved`; retain negative screens and incomplete data flags. Stratify by taxonomic group, library protocol and assembler; report uncertainty rather than treating all calls as confirmed.
7. **Publication/submission governance:** preserve original submitted FASTAs, archive evidence, and only propose accession version 2 updates once thoroughly reviewed. Do not silently replace public genome assemblies.

## When to resume

**First:** check `short-read-first/plasmid_survey_all46_results.tsv` and `short-read-first/logs/plasmid_survey_all46.log` for completion, failed samples and disk-space stops. Inventory circular and noncircular candidates across all finished assemblies. Validate NCPPB 994 provenance and NCPPB 4353 independently.

**Then:** decide whether the screening/validation pipeline has acceptable false-positive rates and resource use. Build the cross-project sample and accession inventory, with project-specific handovers linking back to this central note. Only then initiate retrospective assembly runs.

**Coordination:** [central Unicycler roadmap](../docs/short-read-first-unicycler-dec-2026.md), [Illumina augmentation synthesis](ILLUMINA_AUGMENTATION_SYNTHESIS_2026-12-26.md), [facility executive summary](../reports/illumina-polishing-executive-summary.md).

**Scope guard:** taxonomy/genome assembly/plasmid presence and computational provenance; no need for pathogenesis-focused analysis.


## Historical Unicycler reconnaissance (27 December 2026)

A first shell scan of existing `*unicycler*/assembly.fasta` files found **43 circular-labelled FASTA records across 16 isolate identifiers in eight historical project directories**. These are records, not 43 independent plasmids: paired unfiltered/filtered assemblies contain overlapping or changed solutions, and one record is a 5.17-Mb chromosome-scale sequence. The detailed per-isolate inventory and caveats are in [Initial historical Unicycler circular-contig screen](HISTORICAL_CIRCULAR_CONTIG_SCREEN_2026-12-27.md).

Immediate sequence-level priorities include the 1,854-bp high-depth circular records in NCPPB_2997 and NCPPB_2998, multi-replicon candidates in NCPPB_3204/NCPPB_536/NCPPB_646, and reconciliation of assembly-version differences in NCPPB_2494/NCPPB_485. NCPPB_2063's chromosome-sized circular record must not be counted as a plasmid. The NCPPB_1827 header already carries plasmid-name/topology/completeness metadata worth checking against the source records.

This reconnaissance makes it practical to begin with existing assemblies/graphs and a sequence-aware manifest before launching historical reassemblies. The original grep glob is not an exhaustive project inventory; broaden the search systematically after capturing exact file paths, headers, checksums and read accessions.

## 30 December 2026 handover: 48-sample Unicycler output ready for audit

The user reports that the full Illumina-only Unicycler survey has finished. The driver printed `Counts: 48 total, 2 rescue candidates, 48 matched read pairs` and the displayed end-of-run rows were all `assembled` or `already_assembled`. The **complete TSV has not yet been independently inspected for failed samples**, so a success rate of 48/48 is provisional.

**Resume now:** pull GitHub and run `scripts/inventory_unicycler_plasmid_candidates.py` on `short-read-first/plasmid_survey_all46_results.tsv` to produce `short-read-first/plasmid_survey_all46_inventory_samples.tsv` and `..._candidates.tsv`, preserving exact sequence hashes and sample/cohort labels. This parser uses Python's standard library, not Biopython, and never overwrites existing outputs.

Separate **46 complete-hybrid primary cases** from **NCPPB 1106/4353 rescue cases**. Prioritize circular contigs absent from original Hybracter final assemblies, but also inspect small noncircular contigs and graph components; then reuse the NCPPB994 competitive Illumina/ONT validation workflow. Do not initiate the broader historical screening until the 46-genome candidate inventory has been assessed.


## 30 December 2026: full pilot-screen results and next decision

The complete 48-sample Illumina-only Unicycler run and inventory are now verified: **40 new assemblies plus 8 previous**, zero missing/invalid FASTAs, with **46 primary complete-Hybracter isolates** and **2 rescue isolates**. Circular-labelled contigs occurred in **NCPPB_994 and NCPPB_4273 (2/46 primary)** and **NCPPB_4353 (1/2 rescues)**; **none** were detected in 23 Slovenian primary-cohort assemblies. The screen produced **8,247 records** matching circularity or ≤200-kb length and therefore requires robust triage, not 8,247 individual plasmid validation attempts. Note that Hybracter already reported a **52,771-bp plasmid for NCPPB_4273**, making comparison to that sequence the immediate high-value check. The NCPPB_994 plasmid omission remains the mechanistic exemplar, but its identity as a native plasmid is still pending biological provenance checks.

Proceed with a sequence-aware comparison to full Hybracter outputs for the two primary circular contigs and the rescue candidate; next develop prioritization for small *noncircular* fragments (coverage, uniqueness, plasmid markers and graph components). Only after assessing the systematic primary cohort should we expand retrospective analyses.

## 30 December 2026: NCPPB 4273 matched positive control

The user's full-length FASTA comparison establishes that the 52,771bp `circular=true` Unicycler contig 21 of NCPPB 4273 is **exactly identical**, without reorientation, to Hybracter's already-reported `plasmid00001`. Both uppercase-sequence SHA256 hashes are `2ec6101c0392885959555ca2fc5c223440c13994f143104f5d030cea3ad7e3ab`. Graph depth is 1.26x; Hybracter's short-read plasmid copy-number estimate is 1.27x, long-read estimate 5.32x. This is a **true-positive agreement between assembly workflows, not a missed plasmid**.

Primary circular-labelled findings are therefore currently classified: NCPPB 4273 **present in Hybracter**, NCPPB 994 **absent from final Hybracter output despite Plassembler assembling it internally**. NCPPB 4353 rescue candidate remains outside the 46 denominator. The future audit must assess small noncircular candidate contigs before making any cohort-wide claim about missed-plasmid frequency.

## 30 December 2026: systematic 46-genome comparison identifies NCPPB 2371 as priority

The full primary-cohort comparison finished successfully: **46 genomes**, **7,364** candidate contigs evaluated against their corresponding *entire* final Hybracter genomes (all replicons), **six** screen-flagged contigs in **four** NCPPB isolates. NCPPB 994 circular contig 39 (15,957bp) is the previously documented output omission; NCPPB 4273 circular contig matches existing plasmid exactly and is not missing. The additional candidates are NCPPB 2371 contigs **22 (93,964bp), 28 (37,474bp), 53 (4,747bp)**, all with no `asm5` alignment, plus small partially unaligned contigs NCPPB 3374 41 (679bp unaligned) and NCPPB 631 57 (644bp unaligned). The NCPPB 2371 three-contig total is **136,185bp**, and graph depths ~0.93–0.98x. Because these are *noncircular* and normal-depth, treat them as possible unresolved sequence/contamination/assembly divergence rather than confirmed extra plasmids. Final TSV: `short-read-first/plasmid_survey_all46_hybracter_comparison.tsv` (local to server). Priority: inspect contig sequence statistics, Hybracter plasmids, graph context, paired-read mapping, and identity against reference collections; retain all negative and unresolved categories.

## 30 December 2026: NCPPB 2371 demonstrates substantial noncircular missing sequence

The competitive BWA-MEM Illumina alignment of NCPPB 2371 to original Hybracter chromosome plus its two reported plasmids **and** Unicycler contigs 22/28/53 shows **100% high-MAPQ coverage** of all three candidate sequences. At MAPQ≥20 the three candidate depths are **285.392× (93,964bp)**, **285.743× (37,474bp)** and **300.388× (4,747bp)**, against **313.88× chromosome**, **283.792× 285,923bp plasmid00001**, and **367.772× 51,767bp plasmid00002**. The 136,185bp of candidate sequence has **no detected asm5 or asm20 Minimap2 homology** to the entire Hybracter final output. This is strongly supported **missing sequence**, but the three contigs are *noncircular*; their plasmid identity, physical linkage, assembly accuracy and sample provenance are unverified. Follow up with **competitive ONT mapping of both upstream and selected long reads**, graph connectivity and potentially plasmid gene annotation, rather than declaring newly discovered plasmids. This expands the report beyond a narrow circular-only screen.

## 31 December 2026: return to small circular plasmid objective after NCPPB 2371 submission

NCPPB 2371 investigation resolved the three noncircular screen hits as an omitted chromosome region, not three plasmids. Restored 138,677-bp chromosome prefix and corrected former plasmid00001 classification, representative configuration A (5,253,422bp chromosome + 51,767bp already-reported plasmid, zero polishing changes, CheckM2 100%/0.22%, GTDB species X. euvesicatoria). Submitted SUB16754103, awaiting review. Do not include this as a newly recovered small circular plasmid. Detailed evidence in [central handover](../docs/short-read-first-unicycler-dec-2026.md).

Resume the original 46-genome survey; no new assemblies needed immediately. Candidate disposition:

| Cohort | Isolate | Unicycler contig | bp | Current status | Next decision |
|---|---|---|---:|---|---|
| Primary | NCPPB 994 | 39 | 15957 | strongly circular-junction-supported, omitted from final Hybracter despite identical Plassembler intermediate | establish isolate provenance and putative plasmid identity; review original submission status |
| Primary | NCPPB 4273 | 21 | 52771 | exact match to existing plasmid | positive agreement control |
| Primary | NCPPB 2371 | 22/28/53 | 136185 combined | resolved chromosome-derived omitted sequence | separate structural assembly case study |
| Primary | NCPPB 3374 | 41 | 5401 | partial alignment gap 679bp, noncircular | quick alignment triage |
| Primary | NCPPB 631 | 57 | 2507 | partial alignment gap 644bp, noncircular | quick alignment triage |
| Rescue | NCPPB 4353 | 24 | 40955 | unvalidated circular-labelled contig | compare against its own original incomplete assembly and verify independently |

Immediate priority: finish the NCPPB 994 provenance assessment (existing candidate FASTA and validation evidence, no rerun of Unicycler), check the separately stratified NCPPB 4353 circular candidate, and close out 3374/631 alignment-edge candidates before expanding historical audit. For the 46-primary denominator, one directly demonstrated circular element omitted from final Hybracter (NCPPB 994), but the screen is not a census of all possible missed plasmids. No confirmed missed-plasmid fraction beyond this screen-specific observation. Keep historical audit as next stage, not a broad reassembly yet.

**31 December 2026 follow-up reconnaissance:** NCPPB 994 standalone candidate FASTA exists, 15,957bp, GC 62.71%, no gaps; no existing .gff/.gbk/.faa in its candidate directory. NCPPB 4353's Illumina-only contig 24 is explicitly circular-labelled, 40,955bp, relative graph depth 1.95x. Original Hybracter final is `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/incomplete/NCPPB_4353_final.fasta`, with matching per-contig stats and summary TSV; exclude from primary 46 denominator. Next extract contig 24 and compare against entire incomplete reference, while obtaining annotation of NCPPB 994 candidate for replicon identity. Neither operation changes original assemblies.

## 31 December 2026: NCPPB 4353 circular sequence already present; NCPPB 994 preliminary annotation

NCPPB 4353 Unicycler contig 24 (40,955bp, GC 65.65%) compared to original incomplete Hybracter final (3 contigs, 4,785,576bp total, GC 68.17%). minimap2 2.24-r1122 asm5 -c --secondary=yes -N 10 returned two MAPQ60 exact alignments on same 40,955bp target contig00001: query [16273,40955) -> target [0,24682), query [0,16273) -> target [24682,40955), both +. Full-length exact circular rotation, therefore **already represented in Hybracter**, not a confirmed missed sequence. Independent plasmid vs other circular-element identity is separate from sequence-presence question. Rescue stratum, outside 46 denominator. PAF `short-read-first/plasmid-candidates/NCPPB_4353/contig24_vs_hybracter.paf`.

NCPPB 994 candidate annotated with Prokka 1.15.6 in prokka_env, Prodigal 2.6.3 meta mode, translation table 11; 20 CDS, 16 hypothetical, zero tRNAs/rRNAs/CRISPRs reported. No TSV hits for text pattern plasmid|replication|partition. No identifiable plasmid replication/partition annotation in this screen; absence of labels does not exclude plasmid identity nor establish phage/other alternative. Review full annotation summary, compare candidate to other samples for provenance, and retain supported circular-element classification until plasmid status established. Output `short-read-first/plasmid-candidates/NCPPB_994/prokka_candidate39/NCPPB994_candidate39.*`.

Current primary-cohort result: one detected circular output omission (994), one identical already-reported circular plasmid (4273), 2371 chromosome omission resolved; pending partial noncircular hits 3374/631. Rescue circular 4353 already represented. Do not generalize to all plasmids or claim biological absence in screen-negatives.

## 31 December 2026: NCPPB 994 predicted ParB and cohort comparison

Full Prokka TSV clarifies that earlier keyword grep missed the gene annotation `parB` / Protein ParB (477bp CDS). The other three named predictions were single-stranded DNA-binding protein, nucleoid occlusion protein (noc), and putative DNA invertase (bin3); 16 hypothetical CDS. Predicted ParB is compatible with plasmid maintenance, not diagnostic of plasmid identity; no explicitly annotated replication initiator, and functions remain automated predictions. Together with extensive independent read support and circular junction, the 15,957bp element is a strong putative plasmid candidate, not a definitively established biological plasmid.

User ran minimap2 -t 4 -x asm10 -c --secondary=no, query candidate39, separately against each existing Unicycler assembly FASTA in NCPPB and Slovenian project directories; combined `short-read-first/plasmid-candidates/NCPPB_994/contig39_vs_cohort.paf`. Only hit: NCPPB_994 contig39 self-match, 15,957/15,957 exact MAPQ60. No detectable close match to other screened assembled sequences; check log for per-run completion, not evidence ruling out low-abundance contamination or divergent homologs. This supports strain specificity within the screened assembly cohort. Next quickly triage the remaining two partial noncircular flags (NCPPB 3374 contig41 and 631 contig57) with more permissive asm20 full-reference comparison before expanding historical inventory. Keep 994 classified as strongly supported omitted circular element/putative plasmid; no assembly update submitted.

## 31 December 2026: remaining primary-cohort noncircular flags largely align to existing replicons

Retargeted candidate alignments with minimap2 2.24-r1122 asm20 -c --secondary=yes -N 10 to each full original Hybracter assembly:
- **NCPPB 3374 contig41:** 5,401bp, 52.69% GC. Multiple ambiguous MAPQ0 partial alignments on the 6,187,160bp chromosome; query [2473,5216) maps to six separate loci (~86.6% PAF match fraction), in both orientations; [209,1746/1870/2106) similarly maps to nearby portions of the same six loci. Repeated/divergent chromosomal sequence is strongly suggested; do not identify specific repeat type (e.g. rRNA) without annotation. Not an independent circular plasmid candidate; unaligned sequence unresolved.
- **NCPPB 631 contig57:** 2,507bp, 61.99% GC. One exact MAPQ60 1,883bp alignment query [0,1883) to [0,1883) of existing 3,039bp plasmid00003. 624bp residual suffix remains unexplained by this alignment, not evidence of another circular plasmid. Check sensitive local nucleotide similarity against the full assembly and distinguish existing-plasmid variant/assembly fragmentation from novel sequence. PAFs in each sample's candidate directory, `contig41_vs_hybracter_asm20.paf` and `contig57_vs_hybracter_asm20.paf`.

The circular-labelled cohort survey and follow-up establishes only one detected omitted circular element (994, putative plasmid), 4273 exact already-reported plasmid, 4353 exact circular rotation of existing incomplete-Hybracter contig (separate rescue stratum). 2371 is chromosomal omission; 3374 and 631 remain partial noncircular discrepancies, not independent novel circular replicons. Conduct one sensitivity check, then expand historical inventory without overstating cohort completeness or resolving ambiguous sequence by assumption.

## 31 December 2026: final targeted BLASTN triage and transition to historical inventory

User ran local BLASTN -task blastn -dust no -evalue 1e-5 against full original assemblies. NCPPB 3374 contig41: six nearly identical ~2,944-column alignments covering query 2302–5230 at ~85.46–85.53% identity plus six nearby alignments of query 203–1746/1901 (~85.5–87.5%), and short repeats. Supports multicopy/divergent chromosomal repeat interpretation; specific repeat identity and remaining discrepancies unresolved, not a new independent circular plasmid. NCPPB 631 contig57: single BLASTN hit query 1–1899 to plasmid00003 1–1899, 99.789% identity; residual 608bp suffix unaligned. Not sufficient evidence for another plasmid, residual discrepancy remains unresolved (keep for later separate assembly QC). Outputs `contig41_vs_hybracter.blastn.tsv` and `contig57_vs_hybracter.blastn.tsv` under corresponding candidate directories.

Primary 46-genome screen: one detected omitted circular element (NCPPB994, strong putative plasmid), one circular plasmid recovered by both workflows (NCPPB4273); not an exhaustive missed-plasmid frequency estimate. One rescue circular element (NCPPB4353) was already represented. NCPPB2371 resolved as chromosomal omission. Move to historical existing Unicycler output inventory before new assemblies, see [historical reconnaissance](HISTORICAL_CIRCULAR_CONTIG_SCREEN_2026-12-27.md). Start with ~1–2kb high-depth candidates in NCPPB2997, 2998, 3204, 2368, 2832; include assembly version and full paths, deduplicate by circular-aware sequence identity and compare against corresponding complete final/public assembly rather than comparing lengths alone. No new NCBI submission.

## 31 December 2026: historical circular inventory generated

User generated `short-read-first/historical-audit/circular_inventory.tsv` by scanning `*/*unicycler*/assembly.fasta` for circular=true or topology=circular; columns source FASTA path, contig ID, actual length, GC percentage, SHA256 of uppercase sequence as written, full header. User output confirms 43 records across 16 isolate identifiers and 8 project directories; ten records <=10kb (including duplicates from filtered/unfiltered versions). This glob is not an exhaustive historical inventory. Small records:

| Isolate | Assembly version | Contig | bp | GC % | Relative depth |
|---|---|---:|---:|---:|---|
| NCPPB1827 | unicycler | 63 | 3765 | 52.48 | not in header; p3.7 metadata |
| NCPPB2997 | unfiltered | 14 | 1854 | 56.90 | 33.58x |
| NCPPB2997 | filtered | 10 | 1854 | 56.90 | 36.30x |
| NCPPB2998 | unicycler | 26 | 1854 | 56.90 | 45.09x |
| NCPPB3204 | filtered | 6 | 1858 | 57.00 | 29.66x |
| NCPPB2063 | unfiltered | 5 | 9244 | 57.82 | 7.54x |
| NCPPB2063 | filtered | 4 | 9244 | 57.82 | 7.51x |
| NCPPB2182 | unicycler | 233 | 9613 | 67.40 | 1.00x |
| NCPPB2368 | unicycler | 36 | 1147 | 65.65 | 24.23x |
| NCPPB2832 | unicycler | 163 | 1911 | 60.91 | 38.76x |

The three 1854bp records have different raw hashes but equal length and GC; likewise the paired 9244bp records. Test exact circular rotations and reverse complements before inferring sequence differences. Compare 1858bp candidate separately (length differs). Then identify full original/public assembly for each isolate to classify represented vs omitted. No new assembly or submission performed.

## 31 December 2026: circular-aware identity resolves small historical duplicate records

User verified lengths and sequence-only SHA256 against inventory and compared equal-length small circular records using exact rotation/reverse-complement rotation. All three 1,854bp records are **identical circular sequences**: NCPPB2997 unfiltered contig14 vs filtered contig10 reverse-complement rotation; NCPPB2997 unfiltered contig14 vs NCPPB2998 contig26 reverse-complement rotation; NCPPB2997 filtered contig10 vs NCPPB2998 contig26 forward rotation. NCPPB2063 9,244bp unfiltered contig5 vs filtered contig4 likewise exact forward rotation. Output `short-read-first/historical-audit/circular_identity.tsv`. Thus ten small circular FASTA records reduce to seven distinct exact circular sequences under this screen, but sequence identity across isolates is not proof of shared biology rather than contamination; retain separate isolate observations. 1,858bp NCPPB3204 candidate is different length; relationship untested. Next locate corresponding original/final assembly versions and accession provenance for NCPPB2997/2998/3204 first, then compare candidates to full replicon sets and verify support if omissions detected. No new sequence deposition.


## 31 December 2026: three related small circular elements absent from historical Hybracter outputs

For PRJNA1130018-cyamopsidis, all three original Hybracter outputs are in FINAL_OUTPUT/incomplete: NCPPB2997 (4,356,161 bp; 56 contigs), NCPPB2998 (3,293,349 bp; 49 contigs), NCPPB3204 (5,093,142 bp; 10 contigs). Keep this incomplete-assembly stratum separate from the primary 46 complete-genome cohort. Existing submission records refer to SUB15769269; released assembly accessions have not been established by this comparison.

Local BLASTN (default task, -dust no) of NCPPB3204 filtered contig6 (1,858 bp) against doubled NCPPB2997 filtered contig10 (1,854 bp) aligns all 1,858 query bases in reverse orientation at 99.785% identity, zero mismatches and four gap columns (subject 2682–829). Thus the two length variants differ by four inserted bases in total in this alignment, not necessarily a single insertion. NCPPB2997 and 2998 variants were already shown to be exact circular equivalents.

BLASTN of each doubled candidate against its own filtered, unfiltered and final Hybracter assemblies (-dust no -evalue 1e-5) found:

| Isolate | Length | Filtered Unicycler | Unfiltered Unicycler | Final Hybracter |
|---|---:|---|---|---|
| NCPPB2997 | 1854 | exact full length, contig10 | exact full length RC rotation, contig14 | no hit |
| NCPPB2998 | 1854 | exact full length, contig26 | no hit | no hit |
| NCPPB3204 | 1858 | exact full length, contig6 | no hit | no hit |

Local outputs: `short-read-first/historical-audit/cyamopsidis/2997_vs_3204.blastn.tsv` and `small_circular_elements_vs_assemblies.txt`. Three isolate-level assembly omissions, two exact circular sequence variants of one closely related sequence family. These are assembly-level findings only: circular graph labels, depth and high sequence similarity do not establish biological plasmid identity, independent occurrence, or the reason for loss. In particular, the filtered/unfiltered differences call for verifying the actual input reads and historical run parameters before assigning a causal role to read filtering or read technology. Check original read provenance and whether the shared element occurs in unrelated libraries; avoid treating three isolates as independent confirmed plasmids without validation. No assembly update or sequence deposition performed.


## 31 December 2026: original historical Unicycler input provenance verified from logs

All six runs for NCPPB2997/2998/3204 were hybrid Unicycler v0.4.8 with SPAdes 3.13.1 (11–12 November 2025), not Illumina-only assemblies. Each paired comparison has the same declared long-read FASTQ and differs in the short-read file names: unfiltered `<SRR>_1.fastq.gz` and `<SRR>_2.fastq.gz` versus preprocessed `<SRR>_1_val_1.fq.gz` and `<SRR>_2_val_2.fq.gz`. The suffix suggests Trim Galore processing, but exact tool/version/options require separate provenance. Both historical logs for each sample give the same original output directory name (unfiltered directory evidently renamed or copied later; do not infer exact relocation procedure). Input paths from the command lines:

| Isolate | Short-read run | Long-read FASTQ run | Internal depth filter: preprocessed contigs/bp removed | Internal depth filter: unfiltered contigs/bp removed |
|---|---|---|---:|---:|
| NCPPB2997 | SRR29655432 | SRR30037605 | 26 / 10,408 | 158 / 62,116 |
| NCPPB2998 | SRR29655431 | SRR30037604 | 107 / 46,119 | 402 / 160,014 |
| NCPPB3204 | SRR29655430 | SRR30037603 | 10 / 3,915 | 1,348 / 526,897 |

All selected k=127. Preprocessed/unfiltered selected-graph contig counts respectively 381/418, 394/394, 473/593. These depth-filter removal counts are aggregate; they do not demonstrate removal of any particular candidate. This comparison establishes association with preprocessing and assembly workflow, not the biological origin of the element or causal attribution to ONT selection. Next examine retained early SPAdes graphs (`001_best_spades_graph.gfa`, generated after internal depth filtering and before graph cleaning/long-read bridging) if present, for candidate representation before long-read use; lack of a hit there cannot distinguish never assembled from earlier removal. Preserve original files and record only candidate-level summaries.


## 31 December 2026: candidate sequences in early short-read SPAdes graphs

User queried doubled final candidate sequences against all segment sequences extracted from the retained `001_best_spades_graph.gfa` files (BLASTN -task blastn -dust no -evalue 1e-5). These graphs precede long-read bridging but follow internal depth filtering. Output `short-read-first/historical-audit/cyamopsidis/small_elements_vs_early_spades_graphs.tsv`.

| Isolate | Preprocessed graph | Unprocessed graph |
|---|---|---|
| NCPPB2997 | segment83, 1,981 bp, entirely exact to doubled 1,854 bp candidate | segments99 (1,519 bp),145 (583 bp),316 (133 bp), exact matches; several additional 127 bp hits |
| NCPPB2998 | segment90, 1,981 bp, entirely exact to doubled 1,854 bp candidate | segment95, 1,981 bp, entirely exact to doubled candidate; additional segment188 (318 bp) has a 130 bp 99.231% match |
| NCPPB3204 | segment84, 1,985 bp, exact alignments to doubled 1,858 bp candidate spanning the entire segment collectively | longest exact segment138, 700 bp, numerous shorter exact/near-exact matches |

For each preprocessed graph, the single candidate-bearing segment length equals final circular length plus 127 bp (selected k). This is consistent with a terminal k-mer overlap in a circular graph segment; inspect original segment end equality and GFA link topology before inferring an isolated self-loop. The NCPPB2998 unprocessed graph also contains a full-length equivalent candidate-bearing segment despite no detectable final assembly hit, indicating disappearance after the saved graph stage. The 2997 and 3204 unprocessed graphs distribute candidate sequence across multiple segments; short exact HSPs are not themselves proof of a single valid graph path. NCPPB2997 ultimately recovered the circle; NCPPB3204 did not. This supplies evidence that the candidate sequences can be represented by short-read graph assembly before long-read scaffolding. It does not establish independent biological plasmid identity or graph connectivity. Next inspect segment terminal 127 bp identity and incident GFA links, then trace retained intermediate graphs if necessary. No sequence changes or new deposition.


## 31 December 2026: terminal overlaps and graph topology verified

User inspected original early GFA segment sequences and all links incident on selected nodes; output `short-read-first/historical-audit/cyamopsidis/candidate_graph_topology.txt`. Each preprocessed graph has one isolated self-loop with identical first/last 127 bp and a + to + link with 127M overlap: NCPPB2997 segment83 (1981 bp), NCPPB2998 segment90 (1981 bp), NCPPB3204 segment84 (1985 bp). Deducting the terminal overlap gives 1854, 1854 and 1858 bp respectively, consistent with final circular contigs. This verifies circular graph structure before long-read bridging, not necessarily independent biological plasmid identity.

Unprocessed NCPPB2997 graph contains an oriented cycle 99+ -> 316+ -> 145+ -> 99+, each link 127M; segment lengths 1519,133,583 bp yield cycle length 1854 bp after deducting three overlaps. Additional links incident on segments145/316 indicate branching (171+ ->145-, 316+ ->175-, 316- ->177+). The final circle was recovered despite these branches. Exact path sequence has not yet been independently reconstructed. Unprocessed NCPPB2998 graph segment95 (1981 bp) has identical terminal 127 bp, self-loop 95+ ->95+ (127M), and branch 95+ ->188+ (127M); 297+ ->188- is another link. In contrast, preprocessed segment90 is isolated. The unprocessed candidate was lost from final assembly; this graph difference suggests additional connectivity, but does not establish causal loss or whether connections reflect biological homology or read/graph artefact. NCPPB3204 unprocessed segment138 (700 bp) lacks identical termini and has 127M links 192+ ->138+ and 422+ ->138-. Full unprocessed candidate path remains unresolved.

All five NCPPB2998 unprocessed graph stages retained: 001_best_spades_graph.gfa, 002_overlaps_removed.gfa, 003_bridges_applied.gfa, 004_final_clean.gfa, assembly.gfa. Next trace candidate sequence and its incident links across these saved stages to localise disappearance (without assuming stage-specific causation). No assembly modifications.


## 31 December 2026: NCPPB2998 circular element disappears during final graph cleaning

User traced doubled 1854-bp candidate against all five retained unprocessed hybrid Unicycler graph stages with BLASTN (-task blastn -dust no -evalue 1e-5), inspecting links incident on full-length matches. Local output `short-read-first/historical-audit/cyamopsidis/NCPPB_2998_unfiltered_graph_progression.txt`.

| Stage | Candidate-bearing segment | Full-length identity | Incident links |
|---|---|---|---|
| 001_best_spades_graph | 95, 1981 bp incl. terminal overlap | 100% | 95+ ->95+ and 95+ ->188+, 127M |
| 002_overlaps_removed | 95, 1854 bp | 100% | 95+ ->95+ and 95+ ->219+, 0M |
| 003_bridges_applied | 95, 1854 bp | 100% | 95+ ->95+ and 95+ ->219+, 0M |
| 004_final_clean | no detectable hit | — | — |
| assembly.gfa | no detectable hit | — | — |

Thus candidate sequence and branch survive both overlap removal and long-read bridge application, and disappear between saved stages 003 and 004 (final graph cleaning), before final assembly. BLAST warnings flag empty subject sequences at stages 002/003; exact full-length segment95 alignments are nevertheless present. The original preprocessed run initially has an isolated circular component and recovers the final candidate, whereas unprocessed run retains an additional link. Association is strong, but the specific final-cleaning operation that removed segment95 and whether the branch itself caused loss are not yet demonstrated. Inspect end of original run log for explicit messages before attributing mechanism. This is an assembly workflow observation, not proof of biological plasmid status. No genome sequence changed.


## 31 December 2026: NCPPB2998 log review and next historical candidates

The last 140 lines of the preprocessed Unicycler log explicitly list 004_final_clean.gfa component2 as complete: 1 segment, 1 link, 1,854 bp (component1 incomplete, 98 segments/124 links, 5,008,906 bp). The final rotation table lists segment26, 1854 bp, 45.09x depth, no starting dnaA/repA gene found. This verifies retained circular graph component but is not a comprehensive replication-gene search. The corresponding unprocessed log tail begins within Pilon output, later reports `java.lang.OutOfMemoryError: Java heap space` and nonetheless subsequently logs saving final assembly files. This polishing failure is a separate QC caveat and does not account for loss of the candidate, already absent from 004_final_clean.gfa. The supplied tail does not give the precise final-cleaning removal operation for the unprocessed graph; do not infer it from the exception or the branch alone. Candidate-level case study is sufficiently established for now; proceed with the remaining small historical circular candidates NCPPB2368 (1147 bp, contig36) and NCPPB2832 (1911 bp, contig163), locating their actual source and corresponding final assemblies first. No new sequence submission.


## 31 December 2026: NCPPB2368 historical omission already represented in submission FASTA; NCPPB2832 Illumina-only

For NCPPB2368 (PRJNA742925), original Unicycler 87 contigs, 4,968,886 bp; original incomplete Hybracter 26 contigs, 5,102,197 bp; `submitted-assemblies/NCPPB_2368_final.fasta` 27 contigs, 5,103,353 bp. Doubled candidate BLASTN (-task blastn -dust no -evalue 1e-5) established:
- Unicycler contig36, 1,147 bp, circular=true, depth24.23x, GC65.65%: no detectable hit in original Hybracter; exact full-length match to contig36 in submission FASTA. Fifth detected isolate-level circular-element omission counting primary and historical strata separately (primary complete NCPPB994; historical incomplete NCPPB2997/2998/3204/2368). The omission already appears corrected in the local submission FASTA; no new submission/update recommended on this basis alone. Biological plasmid status unconfirmed.
- Unicycler contig18, 38,001 bp, circular=true, depth3.58x, GC61.59%: original Hybracter contig00022 (37,992 bp) has 37,987 bp 100% identity contiguous alignment to doubled query, and an additional 6,647-bp contig00004 has partial homology. Thus larger element substantially represented, not wholly missing. Submission FASTA includes exact full-length 38,001-bp contig18 and still contains homologous contig00004. Total length difference 1,156 bp is consistent with 1,147 bp addition plus 9 bp net length increase for larger contig, but verify all record-level changes via sequence identity comparison. Avoid assuming 6,647-bp contig redundant or independent without evidence.
- Output `short-read-first/historical-audit/NCPPB_2368/circular_elements_vs_assemblies.txt`.

NCPPB2832 (PRJNA742925) inventory identifies contig163, 1,911 bp, depth38.76x, GC60.91%, circular=true. Local files `PRJNA742925/NCPPB_2832.unicycler/assembly.fasta` and `submitted-assemblies/NCPPB_2832.unicycler.fasta`; no matching Hybracter final file found in targeted search. assembly_runs.tsv labels this Unicycler assembly short_only (271 contigs, 5,170,013 bp). Existing local submission records associate SUB16681625, SAMN42278575, JCIGBU000000000, GCA_062139415.1, release confirmed by correspondence dated 2026-12-27 (not independently rechecked in this step). Do not count as a Hybracter omission; verify circular candidate representation in local submission FASTA, then continue remaining historical circle audit. No new sequences or submission records modified.


## 31 December 2026: exact comparison of NCPPB2368 and NCPPB2832 submission FASTAs

User compared uppercase nucleotide sequences as multisets (ignoring headers/line wrapping but not rotations or strand) between original NCPPB2368 incomplete Hybracter and local submission FASTA. Only original record not retained exactly: contig00022 (37,992 bp). Only new/changed submission records: Unicycler contig18 (38,001 bp) and contig36 (1,147 bp). All other 25 original records exactly retained, confirming replacement and addition account for the entire +1,156 bp net length change. No further assembly correction indicated specifically for the previously omitted 1,147-bp circle.

NCPPB2832 doubled contig163 against local submission FASTA yielded two equivalent 1,911-bp exact 100% alignments to contig163 (each copy of doubled query). Thus the circular sequence is represented unchanged in local submission FASTA, not evidence of a Hybracter omission. Output `short-read-first/historical-audit/NCPPB_2832/contig163_vs_submission.tsv`.

Next remaining historical <=10kb candidates: NCPPB1827 (3765 bp), NCPPB2063 (9244 bp, exact filtered/unfiltered rotation), NCPPB2182 (9613 bp, header depth 1.00x; interpret cautiously). Identify their full original/alternative/submission assembly provenance and compare sequences before classifying representation. Five detected isolate-level omissions unchanged: one primary complete and four historical incomplete Hybracter outputs. No new submission or genome modification.


## 31 December 2026: completion of initial historical <=10 kb candidate triage

User compared remaining doubled circular queries to appropriate local reference FASTAs via BLASTN -task blastn -dust no -evalue 1e-5. Per-reference outputs `short-read-first/historical-audit/NCPPB_{1827,2063,2182}/contig{63,4,233}_comparison_N.tsv`, indices in order below.

- **NCPPB1827** (PRJNA1130015-rhynchosiae), 3,765 bp contig63, historical header named p3.7: zero alignments in original incomplete Hybracter, for-submission/NCPPB_1827_final.fasta, or reformatted.NCPPB_1827_final.fasta; exact full-length match in for-submission/NCPPB_1827.unicycler.fasta (also partial divergent matches to another contig). This is an assembly-level omission, but the original Hybracter run is globally very incomplete (catalogue 363,471 bp/19 contigs vs Unicycler 5,192,742 bp/168 contigs). Keep it separate from evidence of specific small-plasmid loss in otherwise adequate assemblies. Current repository submission summary chooses Unicycler provisionally and records SUB15769242/SAMN42180188, NCBI header-error notification 2026-12-11, subsequent correction/status unknown; avoid duplicate submissions and verify existing selection/portal before any update. Do not infer which local FASTA was actually submitted or released.
- **NCPPB2063** (PRJNA1131453-cajani), 9,244 bp contig4: exact full-length reverse circular rotation to Hybracter plasmid00003 and reformatted submission FASTA; exact reverse rotation to CP167837.1 in the downloaded GCA_041475655.1 NCBI genome FASTA. Strong positive comparison, not an omission.
- **NCPPB2182** (PRJNA742925), 9,613 bp contig233: 53 reported HSPs (includes duplicate alignments from doubled query) in each December 2026 complete Hybracter and short-only Unicycler reference; leading hits are divergent partial chromosome/contig1 matches (716 columns at 80.447% identity, 1,375 at 69.164%, 482 at 79.253%). No full-length close match demonstrated; do not classify as confirmed circular plasmid or matched-input omission. Historical short-only assembly is 9,478,660 bp/529 contigs and has purity/identity QC flags in repository, while recent Hybracter is 4,904,238 bp/one contig. Historical candidate depth1.00x. Cross-project inputs not established; historical assembly may represent a mixture or other issue. Keep deferred pending independent identity/provenance QC; no assumption of contamination demonstrated by these alignments alone.

### Consolidated historical small-circle sequence audit

Ten circular-labelled records <=10 kb (eight isolate-level observations; seven distinct exact circular sequences, due to within-isolate duplicated runs for 2997 and 2063 and exact inter-isolate identity for 2997/2998). Threshold is a discovery screen of retained historical outputs, not a denominator of all isolates. Sequence recovery and graph evidence do not necessarily establish biological replicon status.

| Isolate | bp | Historical Unicycler records | Hybracter comparison | Local submission/public evidence | Classification |
|---|---:|---|---|---|---|
| NCPPB1827 | 3765 | 63 | no hit; globally very incomplete Hybracter | exact in Unicycler submission candidate, absent from Hybracter submission candidates; existing submission status unresolved | global assembly failure, separate stratum |
| NCPPB2997 | 1854 | filtered10, unfiltered14 (exact rotation/RC) | no hit, incomplete | submission status unresolved | circular sequence omission; short-read graph isolated after preprocessing |
| NCPPB2998 | 1854 | filtered26 (exact to 2997) | no hit, incomplete | submission status unresolved | circular sequence omission; unprocessed graph loss at final cleaning |
| NCPPB3204 | 1858 | filtered6 | no hit, incomplete | submission status unresolved | related circular sequence omission; short-read graph isolated after preprocessing |
| NCPPB2063 | 9244 | filtered4 and unfiltered5 (exact rotation) | exact full-length reverse rotation to plasmid00003, complete | exact reverse rotation in downloaded public CP167837.1/GCA_041475655.1 | recovered by both workflows |
| NCPPB2182 | 9613 | 233 | divergent partial hits to recent chromosome; no close full-length match demonstrated | historical assembly purity/identity QC unresolved | cross-project comparison, ambiguous, do not count as omission |
| NCPPB2368 | 1147 | 36 | no hit, incomplete | exact in local submission FASTA | omission already corrected in local submission preparation |
| NCPPB2832 | 1911 | 163 | no matching Hybracter assembly | exact in local submission FASTA | short-only recovery, no paired omission comparison |

Across primary and historical screens there are six observed circular-sequence absences from existing Hybracter outputs (one primary complete NCPPB994, five historical incomplete including the globally failing NCPPB1827; 26,435 bp across the six isolate observations). Report strata separately and do not interpret this as six confirmed missing biological plasmids; NCPPB1827 not evidence of a selective small-element omission in an otherwise adequate assembly. NCPPB2182 and 2832 excluded from omission counts. Primary positive comparison NCPPB4273; rescue positive NCPPB4353; NCPPB2371 chromosomal omission separately resolved. This closes first-pass historical <=10kb triage; next prioritise independent validation/provenance of strongest omitted circular elements and decide whether to broaden survey beyond this size threshold. No sequence changes or NCBI submissions performed.


## 31 December 2026: retained preprocessing reports and missing local read files

Original historical Illumina mate-1 trimming reports for SRR29655432 (NCPPB2997), SRR29655431 (NCPPB2998), SRR29655430 (NCPPB3204) confirm Trim Galore 0.6.10, Cutadapt 4.4, paired-end mode, Phred cutoff 30, ASCII+33, minimum pair read length 20 bp, auto-detected Illumina adapter, minimum adapter overlap 1 bp, maximum error rate 0.1, gzip output. Cutadapt individual mate command parameters `-j 1 -e 0.1 -q 30 -O 1 -a AGATCGGAAGAGC`; these are report provenance, not a reconstructed complete Trim Galore command.

| Isolate | R1 input reads | R1 input bp | R1 adapter calls | R1 quality-trimmed bp | R1 retained bp |
|---|---:|---:|---:|---:|---:|
| NCPPB2997 | 2222335 | 555583750 | 665829 (30.0%) | 6591488 (1.2%) | 535685195 (96.4%) |
| NCPPB2998 | 496455 | 124113750 | 157430 (31.7%) | 1515550 (1.2%) | 118213497 (95.2%) |
| NCPPB3204 | 2208244 | 552061000 | 1090081 (49.4%) | 7271404 (1.3%) | 493755194 (89.4%) |

These are R1 intermediate Cutadapt summary statistics, not final paired-end validation counts; adapter calls with one-base minimum overlap should not be interpreted as measured proportion of genuinely adapter-contaminated reads. NCPPB2998 has substantially fewer reads than the other two. Targeted search under ~/PROJECTS for all six run accessions returned only six trimming report text files (matched broad FASTQ glob), no original FASTQ/SRA files. Other storage locations unsearched. Original SRA accessions remain available as identifiers; no downloads attempted. Before any optional retrieval, check disk space and SRA Toolkit availability; prioritise short-read datasets and preserve raw input provenance. No changes to assemblies or submissions.


## 31 December 2026: original Illumina reads retrieved and count-verified

User retrieved the three historical short-read runs via SRA Toolkit 3.1.1 prefetch (normalized files with full base-quality scores, validated downloads), fasterq-dump --split-files -e 6, gzip -1. Local directory `short-read-first/historical-audit/cyamopsidis/reads/` with download.log and read_stats.tsv, retained sra/ (~780 MB), fastq/ (~1.4 GB), tmp/ empty. No long reads retrieved.

| Isolate | Run | Read pairs | Total bases in both mates | Read length |
|---|---|---:|---:|---:|
| NCPPB2997 | SRR29655432 | 2,222,335 | 1,111,167,500 | 250 |
| NCPPB2998 | SRR29655431 | 496,455 | 248,227,500 | 250 |
| NCPPB3204 | SRR29655430 | 2,208,244 | 1,104,122,000 | 250 |

All mate counts match retained original R1 trimming reports exactly; this is read-count verification, not a byte-for-byte comparison with the previously deleted FASTQs. Next validate read support for original candidate circular junctions with appropriately rotated reference candidate in context of entire corresponding assembly; count distinct high-MAPQ read templates, consider ambiguity and independent library provenance. Same sequencing material as assembly, not independent biological replication. Do not commit FASTQ/SRA or BAM files; retain concise summaries. No assembly change or submission.


## 31 December 2026: Illumina read support for historical small circular elements

Using recovered original paired-end reads, user rotated only the candidate sequence by half its length within its own complete set of Unicycler assembly contigs, renamed candidate_circle, and mapped reads with BWA-MEM 0.7.18-r1243-dirty, sorted/indexed BAM via samtools. Original FASTA junction is internal at 0-based boundary927 (2997/2998) or929 (3204). `samtools coverage -q 20 -Q 20 -r candidate_circle` and distinct-template counting across >=30 reference bp each side in a single CIGAR M/=/X operation (MAPQ>=20, exclude 0xF04) yielded:

| Isolate | Candidate bp | Mapped reads (coverage tool) | Breadth % | Mean depth | Mean base Q | Mean MAPQ | Spanning alignments | Distinct read names | Forward | Reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NCPPB2997 | 1854 | 59926 | 100 | 6978.02 | 36.3 | 59.9 | 6116 | 5054 | 3030 | 3086 |
| NCPPB2998 | 1854 | 15499 | 100 | 1741.38 | 36.3 | 60 | 1449 | 1203 | 679 | 770 |
| NCPPB3204 | 1858 | 49929 | 100 | 5131.84 | 36.4 | 60 | 726 | 720 | 65 | 661 |

Outputs `short-read-first/historical-audit/cyamopsidis/read_mapping/candidate_coverage.txt`, `junction_support.tsv`, rotated references and BAMs. Strong same-library support for circular adjacency in all three, not independent biological replication. Distinct read names are templates, not deduplicated molecules (no UMI/duplicate marking), and M may contain mismatches; exact high-quality junction sequence confirmation remains useful. NCPPB3204 shows marked strand imbalance (65 forward vs661 reverse; ~91% reverse) plus fewer junction alignments despite high whole-candidate depth. Investigate local depth, aligned start diversity and exact Q20 junction anchors before equating support with other two. Do not infer absolute plasmid copy number from coverage or exclude cross-library contamination. No sequences changed or new submission.


## 31 December 2026: per-base depth profile localises NCPPB3204 junction anomaly

User generated per-base depth with samtools depth -aa -q20 -Q20 -r candidate_circle from corresponding rotated-reference BAMs and R PDF `short-read-first/historical-audit/cyamopsidis/read_mapping/candidate_depth_profiles.pdf` plus per-isolate `NCPPB_<ID>_candidate_depth.tsv`. Uploaded plot visually inspected: NCPPB2997 junction lies on high plateau (~7,700x), NCPPB2998 junction near ~1,800x with a separate broad downstream dip, NCPPB3204 has pronounced broad trough centred around original junction (boundary929), sharp local minimum approximately several hundred to ~1,000x from visual plot, surrounding plateau ~5,000–6,500x. These are approximate plot-read values, not exact TSV statistics. Together with marked reverse-strand excess in spanning reads this supports unusual local coverage, not absence of junction support. No mechanism inferred. The original junctions are arbitrary assembly coordinates and the three profiles are not necessarily homologous-coordinate aligned. Next count exact high-quality 60bp junction anchors and distinct aligned start positions by orientation from BAMs, then test sequence-variant support if needed. Preserve same-library versus independent-replication distinction; no sequence changes.


## 31 December 2026: exact high-quality junction test distinguishes NCPPB3204

User applied MAPQ>=20 primary non-QCfail/nonduplicate/non-supplementary alignment selection (exclude 0xF04), contiguous 60-reference-base anchor spanning original junction (30bp each side within a single M/=/X operation), exact reference match across all 60 bases plus every base Q>=20, distinct read names and distinct aligned 5-prime coordinates by strand. Local output `short-read-first/historical-audit/cyamopsidis/read_mapping/exact_junction_support.tsv`.

| Isolate | Strand | Spanning alignments | Exact Q20 alignments/templates (within strand) | Distinct aligned 5-prime positions | Maximum reads at one position |
|---|---|---:|---:|---:|---:|
| 2997 | + | 3030 | 1661 | 168 | 55 |
| 2997 | - | 3086 | 1985 | 185 | 43 |
| 2998 | + | 679 | 426 | 107 | 29 |
| 2998 | - | 770 | 460 | 112 | 21 |
| 3204 | + | 65 | 0 | 0 | 0 |
| 3204 | - | 661 | 1 | 1 | 1 |

Strong exact-junction support across both strands and many start sites for 2997/2998. NCPPB3204 only one exact all-Q20 alignment among 726 geometrically spanning alignments; markedly different from other two despite high average depth. Previous permissive spanning counts cannot certify exact junction sequence. Exact criterion conflates base qualities and sequence mismatches, and excludes reads with indels within anchor; assess separate quality-only/exact-only pass counts and per-position high-quality base disagreements before inferring local assembly error or biological heterogeneity. Treat 3204 candidate as strongly abundant and circular graph-labelled but exact junction/length variant unresolved. No correction, biological identity claim, or new deposition.


## 31 December 2026: NCPPB3204 low-quality junction anchors explain stringent test failure

Among 726 contiguous MAPQ>=20 60bp spanning alignments, separating exact sequence from all-base Q20 filter: forward 65 spanning /14 exact regardless Q /0 all-Q20 /0 exact-and-Q20; reverse 661 spanning /134 exact regardless Q /2 all-Q20 /1 exact-and-Q20. Thus 148/726 (20.39%) exactly match the local assembly sequence without quality filtering (both orientations), whereas only 2/726 (0.28%) meet all-base quality criterion. The exact Q20 result is primarily limited by base quality; do not interpret it as 725 sequence-discordant reads. High-quality per-base disagreement screen among this selected set found two flagged position/strand pairs (1-based rotated coordinates): 926 reverse reference A, A114/T38 (25% alternate); 945 forward reference C, C3/G9 (75% alternate with only 12 Q20 observations). These do not establish consistent strand-balanced alternative alleles or justify a correction; indel-crossing alignments were excluded. This supports some exact junction sequence evidence despite local low quality/coverage and strand bias. Next localise the four gap bases between NCPPB3204 and NCPPB2997 in circular coordinates (they need not coincide with junction), then evaluate variant-specific read support if feasible. Output `read_mapping/NCPPB_3204_junction_disagreements.txt`. No genome edits or new deposition.


## 31 December 2026: four-base historical variant is a local cytosine indel

User aligned full 1858bp NCPPB3204 candidate to doubled 1854bp NCPPB2997 candidate with BLASTN, parsing full-length alignment columns. The only four gap columns are C bases at original NCPPB3204 positions 27–30 inclusive, corresponding to rotated positions 956–959 inclusive (1-based). All four lie at the right edge of the 60bp exact-junction test interval (rotated 900–959, original junction boundary929), so the length difference and junction-quality anomaly are spatially associated, not demonstrated to be causally linked. Check total contiguous C-run length in both candidate sequences, and count reads matching both exact flanks plus observed run length directly from original FASTQs in both orientations, with/without Q20 across motif (separately report read/template counts). Do not infer genuine strain-specific insertion or sequencing/assembly error until supported, and do not modify sequences. Output `short-read-first/historical-audit/cyamopsidis/3204_vs_2997_detailed_alignment.tsv`.


## 31 December 2026: raw Illumina reads support different dominant C-tract lengths

User confirmed four-C difference is within a 15-C tract in NCPPB3204 versus 11-C tract in NCPPB2997/2998. Counted exact 20bp flanks and variable homopolymer tract length directly in both mates of retrieved raw FASTQs (forward/reverse-complement motifs, no mapping/reference allele selection), distinct read names per tract length and Q20 across entire motif. Local `short-read-first/historical-audit/cyamopsidis/C_run_length_support.tsv`.

| Isolate | C-run length | Forward reads | Reverse reads | Distinct templates | All-Q20 templates |
|---|---:|---:|---:|---:|---:|
| 2997 | 8 | 2 | 0 | 2 | 0 |
| 2997 | 9 | 0 | 3 | 3 | 1 |
| 2997 | 10 | 65 | 59 | 101 | 36 |
| 2997 | 11 | 661 | 1357 | 1848 | 473 |
| 2997 | 12 | 8 | 49 | 56 | 14 |
| 2998 | 9 | 1 | 0 | 1 | 1 |
| 2998 | 10 | 11 | 12 | 21 | 5 |
| 2998 | 11 | 148 | 343 | 464 | 114 |
| 2998 | 12 | 3 | 20 | 22 | 5 |
| 2998 | 13 | 0 | 1 | 1 | 0 |
| 3204 | 12 | 0 | 3 | 3 | 2 |
| 3204 | 13 | 0 | 12 | 12 | 3 |
| 3204 | 14 | 0 | 60 | 60 | 7 |
| 3204 | 15 | 0 | 213 | 213 | 2 |
| 3204 | 16 | 0 | 16 | 16 | 0 |
| 3204 | 17 | 0 | 3 | 3 | 0 |

Modal raw template-length observations: 11C 1848/2010 (~91.9%) in 2997, 11C 464/509 (~91.2%) in 2998, 15C 213/307 (~69.4%) in 3204. Denominators are sums of per-length distinct read names, potentially overlapping between lengths, not unique molecules. Q20 mode 11C in 2997/2998 (473/524;114/125); NCPPB3204 all 307 matching templates are reverse orientation, only 14 all-Q20 across exact flanks and run (mode 14C 7; 15C 2); absence of 11C exact-flank observations in 3204 is evidence for a longer tract in that library, not proof of precise 15C biological length given systematic quality/strand effects. 2997/2998 support stronger and consistent across qualities/orientations. This association distinguishes the libraries but cannot exclude systematic sequencing artefact, shared contaminant, or other sample-provenance problem. No change to assemblies. Consider independent ONT sequence support using original run accessions, particularly whether short elements appear in original long-read libraries; ONT homopolymer lengths also error-prone and should not alone resolve exact tract length. No new sequence submission.


## 31 December 2026: original ONT libraries support all three omitted cyamopsidis circular elements

User retrieved original long-read runs with SRA Toolkit 3.1.1 (normalized SRA with full quality scores, prefetch validation successful), fasterq-dump --split-spot -e 6 and gzip -1, in `short-read-first/historical-audit/cyamopsidis/ont_reads/`. SeqKit statistics and extracted counts agree with fasterq-dump reports. Competitive mapping against each previously prepared rotated whole-Unicycler-assembly reference (candidate renamed candidate_circle) used minimap2 2.24-r1122 `-x map-ont -c --secondary=no -t 8`. The original assembly junction is internal at 0-based boundary 927 (2997/2998) or 929 (3204).

| Isolate | ONT run | Reads | Bases | Read N50 (bp) | Candidate PAF records | Distinct candidate names | MAPQ>=20 names | Junction-span names | Max MAPQ>=20 read length (bp) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NCPPB2997 | SRR30037605 | 13545 | 38250844 | 12021 | 43 | 22 | 22 | 15 | 2613 |
| NCPPB2998 | SRR30037604 | 11476 | 32650569 | 12752 | 13 | 7 | 6 | 3 | 2321 |
| NCPPB3204 | SRR30037603 | 34977 | 109062410 | 9455 | 292 | 146 | 145 | 73 | 3709 |

Junction span = at least one MAPQ>=20 PAF alignment extending >=100 reference bp each side of the original junction, counted by distinct read name. It is not an exact base-level or gap-free junction test. Split alignments can produce multiple PAF records for the same read. NCPPB2997 read SRR30037605.1552/1 covers the entire candidate in two same-strand alignments; SRR30037605.144/1 has multiple candidate alignments including an orientation reversal, so do not infer tandem copies or biological multimers from split records alone. The three ONT libraries total 180 Mb, corresponding to nominal whole-genome yields ~7.65x, 6.52x and 21.81x using a 5 Mb denominator (not measured chromosome depth). Distinct MAPQ>=20 candidate read fractions are 0.162%, 0.052% and 0.415% respectively; these are read fractions, not copy number or directly comparable with Illumina coverage.

All three candidate sequences are supported by both Illumina and ONT libraries, including original circular-junction adjacency. This is strong cross-technology evidence for the omitted sequences, not independent biological replication, proof of physical plasmid topology, or confirmation of exact NCPPB3204 C-tract length. Possible common contaminant/provenance issues remain; historical Hybracter assemblies were incomplete and these are not additional cases from the 46 complete-genome primary cohort. ONT information was available in the archived runs; the cause of omission is not established as long-read selection, and earlier graph analysis identified preprocessing/cleanup differences. Next quantify per-read candidate breadth and competing alignments, then consolidate the report for the Sequencing Facility. Outputs `ont_reads/ont_read_stats.tsv`, `ont_mapping/ont_candidate_summary.tsv`, per-isolate whole-assembly and candidate PAFs (local server). No new sequence submission or changes to genome assemblies.


## 31 December 2026: near-full-length ONT support completes initial circular-element validation

User calculated per-read unions of target and query PAF coordinate intervals for MAPQ>=20 candidate alignments, avoiding double-counting overlaps. Output `short-read-first/historical-audit/cyamopsidis/ont_mapping/ont_full_length_support.tsv` lists read name, read length, candidate/query coverage fractions, strands and alignment count. At the >=90% candidate-span threshold: NCPPB2997 **10** reads, NCPPB2998 **3**, NCPPB3204 **60** (73 total). Of the 73, many have near-complete query alignment and lengths close to the candidate size; multiple mixed-strand or split alignments also occur. Query/target span union does not establish base-level identity, exact homopolymer length, tandem repeats or true physical circle topology. Competitive mapping used the whole assembly; an explicit separate per-read competing-alignment audit was not performed. Strong agreement between independent sequencing technologies supports sequence presence, not independent biological samples.

This completes the defined initial 46-complete-hybrid circular screen, targeted noncircular triage, first-pass historical <=10kb inventory and planned ONT confirmation for the three historical cyamopsidis elements. Biological replicon identity, contamination/provenance, exact 3204 tract length, submission reconciliation and a wider historical survey remain separate open questions. No change to genome assemblies or submissions. A concise facility briefing consolidates the three benefits of Illumina data: [31 December 2026 report for Paul](ILLUMINA_ADDED_VALUE_REPORT_2026-12-31.md). No further broad reassembly recommended without a new scope decision.


## 1 January 2027: published precedent for Xanthomonas miniplasmids and their omission from genome assemblies

Very small indigenous plasmids in Xanthomonas were known well before genome sequencing. The term *miniplasmid* is useful as a descriptive size class, not a taxonomic or replication-family designation. The following primary publications were checked against their journal/PubMed abstracts or full text; historical organism names are reproduced as used in the papers, not adopted as new species assignments.

| Reference | Relevant observation | Relevance to this audit |
|---|---|---|
| [Dittapongpitch & Ritchie (1993)](https://doi.org/10.1094/Phyto-83-959) | Four size classes of indigenous miniplasmids (estimated 1.7, 1.8, 2.28 and 2.5 kb) in strains then designated *X. campestris* pv. *vesicatoria*. Hybridization differentiated the two smaller from the two larger size classes. | Direct historical precedent for natural replicons of the size of the cyamopsidis candidates; the existence of different size classes also cautions against inferring a shared origin from size. |
| [Weng et al. (1996)](https://ejournal.sinica.edu.tw/bbas/content/1996/2/bot372-01.pdf) | Characterized the naturally occurring approximately 1.8-kb cryptic plasmid pXV64 in *X. campestris* pv. *vesicatoria*; authors reported approximately 200–350 copies. | Small plasmids can occur at strikingly high abundance, compatible with the high read depths observed here. Our mapping depths are not direct estimates of biological copy number. |
| [Baldini et al. (1999)](https://doi.org/10.1006/plas.1999.1404) | Described native multicopy miniplasmid pXG33 (1,738 bp) from *X. campestris* pv. *glycines*, with sequence-based evidence for rolling-circle replication. | Demonstrates established natural miniplasmids within another historically named Xanthomonas pathovar. No replication-family assignment has been established for our candidates. |
| [Kim et al. (2006)](https://doi.org/10.1016/j.plasmid.2006.03.001) | Determined the sequence of native plasmid pXAG82 (1,315 bp) from *X. axonopodis* pv. *glycines* strain 8ra. | Establishes an even smaller natural example and provides context for the later omission of this plasmid from a long-read genome assembly. |
| [Carpenter et al. (2019)](https://doi.org/10.1093/gbe/evz085) | In PacBio genome sequencing of *X. axonopodis* pv. *glycines*, the authors recognized that size selection could exclude small extrachromosomal molecules; separately recovered and Sanger-sequenced approximately 1.8-kb plasmids of 12-2 and EB08. Their reassembly of strain 8ra did not capture the previously sequenced pXAG82 (approximately 1.3 kb). | Especially pertinent published precedent: even apparently complete long-read bacterial genome assemblies can omit previously known small plasmids. The study concerns PacBio and library-size selection, not Hybracter or the cause of omission in our particular datasets. |

### Implications for the three historical cyamopsidis candidates

- NCPPB 2997 (1,854 bp), NCPPB 2998 (1,854 bp) and NCPPB 3204 (1,858 bp) fall within the historical Xanthomonas miniplasmid size range. Strong read support across both sequencing technologies makes **candidate miniplasmid** a useful working description; retain the conservative original classification as omitted small circular sequence until biological identity/provenance is resolved.
- The identity of 2997/2998 and close similarity of 3204 are our observed sequence comparisons, not evidence of identity with pXV64, pXG33, pXAG82, or pXAG2. A similar length or high coverage alone is not diagnostic. The precise 3204 homopolymer length remains uncertain; potential shared provenance/contamination is not excluded.
- NCPPB 994 (15,957 bp) is a separate, larger omitted putative plasmid and not a miniplasmid sensu the <3 kb operational usage of Dittapongpitch & Ritchie. Retain separate size classes and primary/historical survey denominators.
- Literature precedent adds context, not additional positives in our detection denominator. No new sequence comparisons, assemblies or NCBI submissions were performed for this literature update; specific relatedness of our candidates to the published replicons remains untested.

### Full references

1. Dittapongpitch V, Ritchie DF (1993). Indigenous Miniplasmids in Strains of Xanthomonas campestris pv. vesicatoria. *Phytopathology* 83:959–964. https://doi.org/10.1094/Phyto-83-959
2. Weng S-F, Lin N-T, Fan Y-F, Lin J-W, Tseng Y-H (1996). Characterization of the 1.8-kb plasmid pXV64 from Xanthomonas campestris pv. vesicatoria. *Botanical Bulletin of Academia Sinica* 37:93–98. [Journal PDF](https://ejournal.sinica.edu.tw/bbas/content/1996/2/bot372-01.pdf).
3. Baldini RL, Tahara ST, Rosato YB (1999). A rolling-circle miniplasmid of Xanthomonas campestris pv. glycines: the nucleotide sequence and its use as a cloning vector. *Plasmid* 42:126–133. https://doi.org/10.1006/plas.1999.1404
4. Kim J-G, Choi S, Oh J, Moon JS, Hwang I (2006). Comparative analysis of three indigenous plasmids from Xanthomonas axonopodis pv. glycines. *Plasmid* 56:79–87. https://doi.org/10.1016/j.plasmid.2006.03.001
5. Carpenter SCD, Kladsuwan L, Han S-W, Prathuangwong S, Bogdanove AJ (2019). Complete Genome Sequences of Xanthomonas axonopodis pv. glycines Isolates from the United States and Thailand Reveal Conserved Transcription Activator-Like Effectors. *Genome Biology and Evolution* 11:1380–1384. https://doi.org/10.1093/gbe/evz085
