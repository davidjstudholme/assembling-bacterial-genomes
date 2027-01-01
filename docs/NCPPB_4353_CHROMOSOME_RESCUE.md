# NCPPB 4353 — chromosome rescue (31 December 2026)

Organism recorded as Xanthomonas theicola; BioSample SAMN66384716, BioProject PRJNA1437458. SRA batch SUB16732187 processing acknowledged on 23 December; individual run accessions not established here. Draft genome SUB16735238, WGS, now Processing per user-provided portal screenshot 31 December (previously Queued 23 December). No accession established; reconcile this submission before any replacement or versioned update.

## Baseline and repeat ambiguity

User reproduced original Flye and Hybracter final stats. Original Flye contig_2 4,478,466 bp, 91x, path -1,2,1, noncircular; contig_3 266,158 bp, 87x, path 3, noncircular; contig_4 40,955 bp, 1222x, circular, repeat multiplicity 12. Final hybrid assembly 3 contigs, 4,785,576 bp vs original 4,785,579 bp, GC 68.17%, no Ns. Final 40,955-bp circular candidate exactly identical (circular rotation) to Illumina-only Unicycler contig24, plausible plasmid; validate independently before assigning biological status.

Local Flye GFA segments confirmed by user:
- edge_1 6,766 bp, inverted repeat;
- edge_2 4,464,943 bp;
- edge_3 266,158 bp;
- edge_4 40,955 bp circular self-loop.

GFA links (all 0M): edge_1+ -> edge_3- RC60; edge_1+ -> edge_3+ RC75; edge_1- -> edge_2- RC69; edge_1- -> edge_2+ RC65; edge_4+ -> edge_4+ RC1191. Reverse-complemented links implicit. Graph permits representative circular chromosome paths edge_2+,edge_1+,edge_3+,edge_1- or edge_2+,edge_1+,edge_3-,edge_1-. Both graph paths span 4,744,633 bp graph sequence before polishing, assuming two repeat copies and 0M overlaps. Link counts do not establish read support across both sides of the repeat or establish biological inversion polymorphism. Test competing configurations before choosing a representative.

## Available data and next actions

Working directory `short-read-first/chromosome-rescue/NCPPB_4353`. Original Flye `ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_4353`; original final assembly `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/incomplete/NCPPB_4353_final.fasta`. User located upstream Facility Filtlong `../project-12388/P0272_261208_12388/12_filtlong/12388_NCPPB_4353_PBM97466_pass_dtrim_filtlong.fastq.gz` (1.1G compressed), selected `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_4353_filt_trim.fastq.gz` (333M compressed), and matching cleaned Illumina mates in processing/qc/fastp plus original raw Illumina mates in project-12388/X0146/01_reads. Use upstream Facility ONT (already filtered, not raw) initially to map against four GFA segment sequences and count individual reads bridging edge_2 and edge_3 across the projected repeat length with sufficient unique flanks. Check all four endpoint pair classes, then assess repeat-copy consensus and competing configurations. Compare selected reads if useful. Do not simply concatenate exported contigs which already include repeat copies. No reconstruction, polishing or submission performed at this checkpoint.


## 31 December 2026: upstream ONT supports both inversion-compatible junction pairs

Facility Filtlong dataset: 172,950 reads, 1,448,553,611 bp, N50 14,878 bp, max 138,041 bp, mean 8,375.6 bp, Q20 92.04%, Q30 86.63% (SeqKit). Nominal yield ~305x relative to predicted chromosome (not measured mapped coverage). Graph edges extracted to `graph_edges.fasta`; minimap2 `-x map-ont -c --secondary=no -t 8` against all four edges, resulting in `ont_vs_graph_edges.paf`. Filter: MAPQ>=20, >=1000 bp target span on each unique component, <=1000 bp distance to appropriate graph terminus, adjacent query-ordered edge_2/edge_3 alignments, inferred repeat length (query gap minus unaligned target offsets) 4000–9000 bp. Distinct names per junction class from `repeat_bridges.tsv`:

| Junction | Read names | Path |
|---|---:|---|
| edge_2_L--edge_3_L | 31 | B |
| edge_2_L--edge_3_R | 51 | A |
| edge_2_R--edge_3_L | 51 | A |
| edge_2_R--edge_3_R | 28 | B |

A (edge_3+) total 102 junction/read-name observations and B (edge_3-) 59, ~63.4% vs ~36.6% of summed junction-specific counts, not directly an estimate of cells or a whole-chromosome phased haplotype proportion. Near-balanced complementary junction support strongly suggests two inversion-compatible configurations, but split mapping, actual repeat sequence, potential read artifacts and repeat-copy consensus still require checking. Next construct four explicit junction references with 3 kb unique flanks and 6,766 bp repeat, competitively map supporting reads and require a single alignment extending >=1 kb into both flanks, assess orientation and large gaps. Choose major path provisionally only after checking; do not treat inversion as fully proven, or modify original assemblies/submission.


## 31 December 2026: explicit junction-reference mapping corroborates both configurations

User generated four 12,766 bp junction references (3 kb edge_2/edge_3 flanks plus full 6,766 bp edge_1 repeat in the path-specific orientation), then mapped the same upstream Facility Filtlong ONT dataset with minimap2 `-x map-ont -c --secondary=yes -N 10 -t 8`. Single PAF alignment must be MAPQ>=20, nmatch/alignment-block-length >=0.95, target start <=2000, end >=10766 (>=1 kb of both unique flanks), CIGAR present and no single I/D/N operation >500 bp. Distinct read names per target and strand:

| Junction | Forward | Reverse | Distinct |
|---|---:|---:|---:|
| A_left | 26 | 22 | 48 |
| A_right | 22 | 27 | 49 |
| B_left | 22 | 8 | 30 |
| B_right | 15 | 13 | 28 |

A = 97/155 (62.6%) vs B = 58/155 (37.4%) of summed junction-specific read-name observations. Compare earlier split-edge test A 102, B 59. Both methods are applied to the same ONT library and are corroborative computational tests, not independent preparations; counts are not phased whole-chromosome molecules or proportions of cells. Both configurations have support on both strands and both complementary junctions. B_left has strand imbalance, but nonzero support in both orientations. Strong evidence for inversion-compatible alternative local adjacencies spanning both inverted repeats; cannot establish whole-molecule phasing or discriminate true biological inversion from shared library/sample provenance without further evidence. No exact repeat copy consensus proven. Files `junction_references.fasta`, `ont_vs_junctions.paf`, `junction_validation_summary.tsv` remain on server.

Proceed with provisional graph paths A and B (4,744,633 bp each before further polishing/verification) with edge_2 midpoint as temporary start, allowing both repeat joins to remain internal. Keep final 40,955 bp plasmid candidate separately and verify its circular correspondence with graph edge_4. Choose A as representative because it has majority junction support, retain B for comparative analysis. Establish repeat-copy sequence accuracy, read coverage including original closure, dnaA/oriC orientation, CheckM2 and taxonomy before considering NCBI. Do not replace original draft or alter existing submission pending reconciliation.


## 31 December 2026: both provisional graph reconstructions generated; A completely covered by ONT

User reconstructed both graph paths with two 6,766 bp repeat copies; temporary start at floor(len(edge_2)/2)=2,232,471 (0-based) within edge_2. Local `candidate_A_v0.fasta` and `candidate_B_v0.fasta` each contain 4,744,633 bp chromosome and 40,955 bp plasmid candidate (total 4,785,588 bp, GC 68.17%, no gaps). Final Hybracter contig00001 and graph edge_4 verified exact circular/RC-aware identity (boolean True); candidate files retain final Hybracter plasmid sequence unchanged. Candidate total is 12 bp greater than original final Hybracter output; graph assembly content is not yet base-level polished or copy-resolved. A is provisional representative based on majority junction support; B preserved separately.

User mapped upstream Facility Filtlong ONT reads to A + plasmid using minimap2 `-ax map-ont --secondary=no -t 8`, sorted/indexed with samtools. `samtools coverage -q 20 -Q 20` reported:

| Replicon | Length | Reported reads | Covered bases | Breadth | Mean depth | Mean base Q | Mean MAPQ |
|---|---:|---:|---:|---:|---:|---:|---:|
| chromosome_A | 4744633 | 167777 | 4744633 | 100% | 263.925 | 45.1 | 60 |
| plasmid_candidate | 40955 | 7517 | 40955 | 100% | 1916.48 | 44.6 | 60 |

Approximately 7.3-fold plasmid:chromosome depth ratio in this ONT dataset, not absolute biological copy number. Coverage tool read counts need not be distinct names. 100% breadth does not validate circular adjacency, repeat-copy-specific bases or correct orientation of individual molecules. Next rotate both sequences and map ONT to explicitly check original FASTA boundary spanning reads; inspect repeat copy-specific evidence from anchored reads before short-read polishing; orient at dnaA after structural verification, perform independent QC and reconcile SUB16735238. No original sequence/submission modifications.


## 31 December 2026: direct ONT support for circular assembly boundaries

User rotated candidate_A_v0 chromosome left by 100,000 bp and plasmid candidate left by 20,000 bp to place original FASTA boundaries at 0-based coordinates 4,644,633 and 20,955 respectively. Mapped upstream Facility Filtlong ONT reads to rotated whole-genome reference using minimap2 2.24-r1122 `-x map-ont -c --secondary=no -t 8`. Required one alignment MAPQ>=20, match/block-length >=0.95, >=1 kb reference span either side of original boundary, CIGAR present and no I/D/N operation >500 bp. Counts from `circular_closure_support.tsv`:

| Replicon | Forward | Reverse | Distinct names |
|---|---:|---:|---:|
| chromosome_A | 108 | 107 | 215 |
| plasmid_candidate | 875 | 897 | 1770 |

This supplies strong, strand-balanced support for both original boundary adjacencies, in addition to previously verified repeat junctions and 100% coverage. It does not itself establish exact sequence or whole-molecule phase. Local `candidate_A_rotated.fasta` and `candidate_A_rotated_ont.paf` retained. Next compare repeat copies using A_left/A_right reads spanning unique flanks and full repeat, examine per-copy alleles/indels before accepting duplicated graph repeat consensus or Illumina polishing; then orientation and final QC. No sequence or NCBI changes.


## 31 December 2026: preliminary flank-anchored repeat-copy indel evidence

User extracted A_left 48 and A_right 49 previously validated full-repeat junction read names from competitive PAF, retrieved original upstream ONT FASTQ records via SeqKit, and separately aligned each group to its own 12,766 bp junction reference using minimap2 2.24-r1122 `-x map-ont -c --cs=long --secondary=no -t 4`. Preliminary screen using `cs` operations, MAPQ>=20, identity>=0.95 and target span >=1 kb beyond both repeat ends, one best nmatch alignment per read, position/allele screen >=5 names and >=25% approximate depth at depth>=10, no per-base quality filter. Output `repeat_copy_variant_screen.tsv`:

| Copy | Junction coordinate (reported 1-based) | Event | Names | Forward | Reverse | Approx depth |
|---|---:|---|---:|---:|---:|---:|
| A_left | 3001 (insertion before first repeat base) | +cagccgacata (11 bp) | 46 | 26 | 20 | 48 |
| A_left | 9765 | -a (1 bp) | 48 | 26 | 22 | 48 |

No reported A_right events. These are strong preliminary boundary-indel signals, not yet validated copy-specific alleles; reported Python regex in pasted terminal output appears to contain excess escaping of the substitution marker, so unparsed cs tokens could shift coordinates and omit substitutions. Revalidate with strict full-token parse and PAF span check; screen all four A/B junction contexts including nearby unique flanks, examine strand-specific support and exact sequence context; do not modify candidate sequences until confirmed. If exact reported indels alone were confirmed, their net effect would be +10 bp in A, but this is not a final corrected length. No NCBI changes.


## 31 December 2026: strict cs parsing confirms six repeat-boundary indel observations

User recovered B_left 30 and B_right 28 full-junction reads and separately remapped `--cs=long` to respective junction references. Revised parser tokenized full cs string including substitutions, asserted exact PAF target and query span consumption for every retained alignment, and screened repeat plus +/-200 bp flanks (positions [2800,9966) 0-based). Validated read counts A_left 48, A_right 49, B_left 30, B_right 28. Output `repeat_copy_variant_screen_v2.tsv`:

| Junction | Reported 1-based coordinate (insertion is before this base) | Event | Names | Forward | Reverse | Approx depth |
|---|---:|---|---:|---:|---:|---:|
| A_left | 3001 | +cagccgacata | 46 | 26 | 20 | 48 |
| A_left | 9765 | -a | 48 | 26 | 22 | 48 |
| A_right | 9767 | +tatgtcggct | 48 | 22 | 26 | 49 |
| B_left | 3001 | +agccgacata | 28 | 20 | 8 | 30 |
| B_left | 9765 | -a | 28 | 22 | 6 | 30 |
| B_right | 9766 | +gtatgtcggct | 27 | 15 | 12 | 28 |

All detected recurrent events are at or immediately adjacent to repeat boundaries. A and B each have 21 bp inserted and one base deleted (net +20 bp; predicted corrected chromosomal length 4,744,653 bp). Insertion motifs are closely related and reverse-complement-related across inversion contexts; apparent one-base shifts may reflect alignment placement and flank sequence context rather than genuine sequence differences. Shared left deletion at invariant edge_1- to edge_2+ boundary is present in both configurations. No recurrent internal repeat substitutions reported at present thresholds, not proof of exact identity. Independently count raw read motifs with both exact unique/context flanks and old versus corrected local sequence, assert reference alleles and map junction references uniquely into each candidate before applying provisional patches. Validate patched paths, then polish/QC. No actual sequence correction or NCBI submission change yet.


## 31 December 2026: alignment-independent exact-motif evidence supports all six boundary edits

User counted raw FASTQ read names in each previously flank-assigned ONT group containing exact 20 bp flanks plus old or proposed allele, with reverse-complement motif search. No base-quality filter applied; neither category can also include other read errors. Output `repeat_boundary_exact_support.tsv`:

| Junction | 1-based junction pos | Ref | Alt | Old only | Corrected only | Both | Neither | Corrected + | Corrected - |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| A_left | 3001 | - | CAGCCGACATA | 0 | 43 | 0 | 5 | 24 | 19 |
| A_left | 9765 | A | - | 0 | 47 | 0 | 1 | 26 | 21 |
| A_right | 9767 | - | TATGTCGGCT | 0 | 42 | 0 | 7 | 19 | 23 |
| B_left | 3001 | - | AGCCGACATA | 0 | 25 | 0 | 5 | 18 | 7 |
| B_left | 9765 | A | - | 0 | 27 | 0 | 3 | 21 | 6 |
| B_right | 9766 | - | GTATGTCGGCT | 0 | 25 | 0 | 3 | 13 | 12 |

Strong raw-read evidence in both orientations for all local corrections, with no old-only or ambiguous exact matches. These are computational cross-checks using the same ONT read groups (not independent sequencing or biological replication). Appropriate to generate provisional corrected A_v1 and B_v1, each predicted 4,744,653 bp chromosome + unchanged 40,955 bp plasmid = 4,785,608 bp. Map each complete original junction reference uniquely into the corresponding v0 chromosome; check reference context, apply in descending coordinate order with insertion before reported 1-based position; preserve original v0 FASTAs and write a coordinate/allele audit. Verify patched junction sequences and lengths. Compare A/B, then use Polypolish/Pypolca on representative A following established NCPPB2371 procedure and inspect any repeat-associated changes against anchored ONT evidence. No corrections actually applied as of this checkpoint; no NCBI changes.


## 31 December 2026: patched A/B v1 sequences and first Illumina polishing result

User executed asserted unique-junction placement and descending-coordinate patch script; all corrected junction sequence checks succeeded. Both v1 chromosomes 4,744,653 bp (+20 bp each), plasmid candidate retained 40,955 bp, total 4,785,608 bp, GC 68.17%, no gaps. Local `manual_corrections_v0_to_v1.tsv`:

| Configuration | Junction | v0 1-based position | Ref | Alt |
|---|---|---:|---|---|
| A | A_left | 2505397 | - | CAGCCGACATA |
| A | A_left | 2512161 | A | - |
| A | A_right | 2239239 | - | TATGTCGGCT |
| B | B_left | 2505397 | - | AGCCGACATA |
| B | B_left | 2512161 | A | - |
| B | B_right | 2239238 | - | GTATGTCGGCT |

Insertions before stated base; deletions at stated base. `candidate_A_v1.fasta` and `candidate_B_v1.fasta` preserve v0 separate. Minimap2 2.24-r1122 `-x asm5 -c --secondary=no` B query vs A target, equal coordinates in both chromosomes; exact match lengths for all three chromosome alignments: [2505424,4744653) plus 2,239,229 bp; [0,2239096) plus 2,239,096 bp; [2232472,2512183) minus 279,711 bp (0-based half-open). The overlapping alignments reflect inverted-repeat ambiguity; test direct exact equality of B and the segment-reversed A at the full minus alignment, not necessarily uniquely identifiable biological inversion boundaries. Plasmid full-length exact 40,955 bp match.

Representative A v1 independently Illumina-polished by BWA 0.7.18-r1243-dirty `mem -t 8 -a` for each fastp mate separately; Polypolish 0.6.0 filter and polish defaults (fraction_invalid 0.2, fraction_valid 0.5, max_errors 10, min_depth 5), 25,464,852 high-quality end-to-end alignments retained. Chromosome mean depth 342.7x, 38 zero-depth positions (99.9992% breadth), **9 positions changed** (algorithm estimate not number of true errors), final length 4,744,646 bp (net -7). Plasmid depth 662.5x, 2 zero-depth positions (99.9951%), no changes, 40,955 bp. Total v2 4,785,601 bp, 0 gaps, GC 68.17%. Output `illumina_polishing/candidate_A_v2_polypolish.fasta`; 3min24s polish time. Pypolca 0.3.1 available but not run. Next identify exact sequence changes via full-alignment cs, locate them relative to confirmed repeat/junction alleles, and review position-specific evidence before accepting v2 or using Pypolca. No NCBI changes. Source: user-uploaded terminal output 31 December 2026.


## 1 January 2027: exact inversion identity established; Polypolish changes outside repeat regions

User directly verified `B == A[:2232472] + reverse_complement(A[2232472:2512183]) + A[2512183:]` for the manually curated v1 chromosomes (0-based half-open interval 279,711 bp). Test returned **True**. Thus a single exact segment inversion suffices to transform the entire A_v1 chromosome into B_v1, with no other nucleotide differences. The inversion span includes repeat sequence and is one valid representation, not proof of exact recombination breakpoint coordinates. Together with read support for both complementary junction sets it provides strong evidence for inversion-compatible chromosome configurations in this library; no whole-molecule phase or independent biological replication assumed.

User aligned A_v2 Polypolish vs A_v1 via minimap2 2.24-r1122 `-x asm5 -c --cs=short --secondary=no -t 4`. Parser checked whole-contig forward spans and complete cs tokenization/target span. Seven net indel events affecting nine bases, all outside protected repeat +/-~1 kb regions (v1 zero-based windows 2231472–2240248 and 2504406–2513183; screen not proof of uniqueness):

| v1 position, 1-based | Ref | Alt |
|---:|---|---|
| 332262 | G | - |
| 554167 | - | G |
| 1699579 | G | - |
| 2194322 | GG | - |
| 2580701 | C | - |
| 3225961 | C | - |
| 3814666 | GG | - |

Eight bases deleted in six events, one base inserted in one event (net -7 bp); zero substitutions and no plasmid changes. Insertion before cited base. The nine affected-base count reconciles the Polypolish stage report; these are proposed changes, not independently demonstrated corrections or confirmed homopolymer contexts. Proceed to Pypolca careful mode using A_v2 and same fastp pairs, then audit net A_v1-to-final differences and examine ONT/Illumina support at changed positions, including repeat-copy-specific evidence if any new changes occur there. No original assembly/submission changes.


## 1 January 2027: Pypolca careful mode completed; candidate changes pending adjudication

Pypolca 0.3.1 `run -a "$POL/candidate_A_v2_polypolish.fasta" -1 "$R1" -2 "$R2" -t 8 -o "$POL/pypolca_careful" --careful` completed at 00:24:19 (371.07 s). Pre-polishing report: 0 substitution errors, 5 indel-error bases, input 4,785,601 bp, estimated QV 59.81 (rounded consensus quality 100.0%, not a demonstration of perfection). Output `illumina_polishing/pypolca_careful/pypolca_corrected.fasta`: 4,744,645-bp chromosome, 40,955-bp plasmid, total 4,785,600 bp (net -1), no gaps. Identical plasmid length does not establish sequence identity.

Two indel-containing VCF records with alternate genotype (positions relative to A_v2):

| Position (1-based) | REF | ALT | Alt forward/reverse | REF observations | DP |
|---:|---|---|---:|---:|---:|
| 3812624 | CTCCCCCCCGCCGCAA | CCTCCCCCCCCGCCGCAA | 0/11 | 0 | 21 |
| 3905206 | TCCCCCCCCCCCCCCCCCCCCCGCGGTCGGC | TCCCCCCCCCCCCCCCCCCGCGGTCGGC | 0/25 | 0 | 41 |

Both are in C-rich contexts outside the known inversion regions; alternate support is exclusively reverse strand. The first is complex (net +2 bp); the second net -3 bp. An additional alternate-genotype SNP at 2316402 (G>A; RO 312, AO 81, both reference and alternate mean MAPQ 0, all alternate observations reverse, effectively zero QUAL) is not necessarily incorporated; Pypolca reports zero substitutions. Genotypes do not by themselves establish the applied changes. Direct comparison of output versus input and read-level validation are required. Keep A_v2 as provisional representative pending adjudication; preserve all versions, do not automatically accept Pypolca edits. Exact allele-spanning motifs on independent ONT and Illumina data, with strand and quality stratification, are an initial check; absence of exact support in a long homopolymer is inconclusive. No assembly submission changed. Source: user-uploaded shell transcript, 1 January 2027.

### Exact applied alleles and raw-read motif screen

1 January 2027: user applied the two indel-containing VCF alleles (3812624 and 3905206) in descending v2 coordinates and directly compared both resulting sequences with the Pypolca output. Both matched exactly; plasmid unchanged by direct sequence comparison. The alternate-genotype SNP was not applied. Thus no additional Pypolca sequence differences are present.

Exact 20-bp-flank + allele + 20-bp-flank raw-read string search, forward/reverse relative to v2 chromosome orientation:

| Coordinate | Dataset | v2 forward/reverse | v3 forward/reverse |
|---:|---|---:|---:|
|3812624|ONT|10/2|2/20|
|3812624|Illumina R1|0/0|0/5|
|3812624|Illumina R2|0/0|0/0|
|3905206|ONT|11/16|14/19|
|3905206|Illumina R1|0/0|0/3|
|3905206|Illumina R2|0/0|0/0|

Only one exact v3 reverse R1 record at 3812624 had every motif base Q20 or higher; zero all-Q20 motif matches in other categories. These are read-record counts, not independent molecule counts, and are restricted to two exact allele strings. At 3812624 the direction-dependent ONT preference (forward v2, reverse v3) is particularly concerning for systematic sequencing error. At 3905206 both alleles occur with both orientations and a modest overall v3 excess. Sparse, one-direction Illumina exact matches do not resolve either site. Neither proposed correction accepted yet. Next enumerate all intervening strings between short exact flanking anchors by platform/read mate/orientation, including other homopolymer lengths, examine quality, and compare with v2/v3; use v2 provisionally pending resolution. Source: user's terminal output. No submission changes.

### All-allele flanking-anchor screen (1 January 2027)

A 15-bp-anchor screen of the raw read sets enumerated all intervening allele strings. At 3905206 (mixed-base anchors GCAATCGCCGCGCAA and ATGACCCGGTACAGC), ONT forward 114 and reverse 134 unambiguous anchor-spanning records: v2 11/19, v3 17/19, other 86/96; numerous intermediate and longer/shorter variants. None of the reported ONT v2/v3 allele strings was all-Q20. Illumina R1 reverse 7 records (4 v3, 3 all-Q20 among those 4; 3 other); R2 reverse 1 other; zero forward records, zero v2. Evidence mildly favours v3 but dispersed ONT lengths and sparse strand-biased Illumina support do not establish a definitive consensus. At 3812624 the chosen left anchor was 15 consecutive Cs, within the long homopolymer traversing the VCF boundary. This is an invalid fixed-coordinate anchor: multiple potential positions and exclusion of ambiguous hits cause biased allele recovery. The observed 14 forward/9 reverse ONT other matches and zero Illumina matches are not interpretable as allele preferences. Repeat this site with anchors outside both complete C tracts, enumerate lengths of C runs separated by T, compare both orientations and quality. Retain v2 provisionally; the precise lengths at these sites are unresolved, not structural uncertainty. Source: user terminal transcript. No submission changes.

### Re-anchored double-homopolymer screen and representative consensus decision (1 January 2027)

At v2 coordinate 3812624, anchors outside both C tracts were CGACCGTGACCTATGGCG and GCCGCAACATGGCCACGC, each occurring once across the two v2 replicons in either orientation combined. Full v2 allele C16-T-C7; v3 C17-T-C8. With these valid anchors, ONT exact support v2 10 forward/2 reverse, v3 3 forward/21 reverse, and diverse other lengths/strings. Neither exact v2 nor v3 ONT allele was all-Q20 internally. Illumina R1 reverse: 2 exact v3 records, both internally all-Q20; no v2 or other Illumina anchor-spanning records in this screen. This corrects the invalid homopolymer-internal anchor analysis. The ONT strand-dependent length bias remains evident (e.g. forward mode C14-T-C7, reverse mode C17-T-C8), so read counts alone do not establish the true allele.

For 3905206 mixed-base anchor screen, v3 was supported by 36 ONT and 4 Illumina R1 reverse records (3 internally all-Q20), versus 30 ONT and zero Illumina for v2; numerous other lengths. Both sites remain difficult and the Illumina counts are sparse and strand-biased. On balance, recommend A_v3 as the representative consensus for final QC, because both Pypolca alleles receive some high-quality exact Illumina evidence with properly positioned anchors, neither v2 allele does, and aggregate ONT exact counts modestly favour v3. This is a best-supported choice, not proof of either true homopolymer length; no claim of experimentally independent replicate validation. Retain A_v1, A_v2 and Pypolca output, and document both possible alleles. A_v3 chromosome 4,744,645 bp, plasmid 40,955 bp, total 4,785,600 bp. Final steps: local dnaA/dnaN/gyrB/recF annotation for rotation/orientation, verify sequence equivalence, final QC, record assembly checksums and reconcile with existing NCBI submission before any update. No submission or original files changed. Source: user terminal output, 1 January 2027.

### Prokka marker annotation and orientation plan (1 January 2027)

Prokka annotation of selected A_v3 finished successfully at 00:42:14 (2.20 min) despite SSH disconnection; output `prokka_candidate_A_v3/NCPPB_4353.gff`. User confirmed these chromosome_A CDS coordinates (1-based inclusive, all reverse strand): gyrB 4607190–4609637, recF 4609751–4610851, dnaN 4611156–4612256, dnaA 4612576–4613913. The dnaA CDS is 1,338 bp and is the single named dnaA in the reported marker screen. Plan: reverse-complement chromosome, then rotate at zero-based offset 130732 (=4744645−4613913) so dnaA occupies bases 1–1338 in the forward orientation; projected dnaN 1658–2758, recF 3063–4163, gyrB 4277–6724. dnaA is a conventional coordinate origin, not experimental evidence for oriC itself. Preserve plasmid sequence and orientation exactly, retain prior versions, verify orientation by reversible sequence transformation and matching lengths; then final QC. Rotation not yet confirmed executed. Source: user terminal output. No NCBI submission changes.

### dnaA-oriented representative generated (1 January 2027)

User successfully reverse-complemented and rotated the selected A_v3 chromosome by 130732 bp, starting at the annotated dnaA start. Output `short-read-first/chromosome-rescue/NCPPB_4353/NCPPB_4353_candidate_A_v3_dnaA.fasta`. Verified exact reversible transformation = True, dnaA 1338 bp beginning ATG ending TAA, chromosome 4,744,645 bp, unchanged plasmid 40,955 bp, total 4,785,600 bp, 2 replicons, zero sequence gaps, GC 68.17%. SHA-256 `847c831811e199161416d87dc38498b035e95bc0b05f80de130de4ed129989b9` (also saved locally as `reoriented_consensus.sha256`). This is the selected QC candidate, not yet an NCBI submission. Next final read mapping, circular junction checks and CheckM2, then reconcile existing SUB16735238 before submission action. Source: user terminal transcript.

### Final competitive read mapping (1 January 2027)

Temporarily rotated A_v3 dnaA-oriented chromosome by 100000 bp and plasmid by 20000 bp for internal placement of original FASTA end/start junctions, now after bases 4644645 and 20955 respectively. Reference `final_qc/rotated.fasta`; competitive ONT minimap2 map-ont --secondary=no and paired fastp Illumina BWA mem 0.7.18-r1243-dirty; BAM sorted/indexed. User reported samtools coverage -q 20 -Q 20:

| Dataset | Replicon | Read alignments reported | Covered bases | Breadth % | Mean depth | Mean base Q | Mean MAPQ |
|---|---|---:|---:|---:|---:|---:|---:|
| ONT | chromosome | 167784 | 4744645 | 100 | 263.925 | 45.1 | 60 |
| ONT | plasmid | 7559 | 40955 | 100 | 1916.49 | 44.6 | 60 |
| Illumina | chromosome | 11176157 | 4666079 | 98.3441 | 327.382 | 40.4 | 59.6 |
| Illumina | plasmid | 198590 | 40955 | 100 | 672.543 | 40.5 | 59.9 |

All 4,785,600 bp have qualifying ONT coverage. 78,566 chromosome positions lack qualifying short-read coverage at MAPQ/baseQ20; distinguish multi-mapping or base-quality filtering from absent physical short-read coverage with relaxed thresholds. ONT coverage alone is not a demonstration of every junction or base-level correctness. Next count distinct continuous high-quality ONT reads spanning the internalized circular ends, and run CheckM2 in the detected checkm2-validated environment. No assembly or submission modification. Source: user terminal transcript.

### Final read-based and CheckM2 QC passed (1 January 2027)

Illumina competitive coverage threshold sensitivity (chromosome / plasmid, all bases of plasmid covered in each case):

| Minimum MAPQ | Minimum base Q | Chromosome covered bases | Chromosome breadth % | Chromosome mean depth | Plasmid mean depth |
|---:|---:|---:|---:|---:|---:|
|0|0|4744645|100|353.695|686.303|
|0|20|4744645|100|350.389|680.060|
|20|0|4666284|98.3484|330.532|678.621|
|20|20|4666079|98.3441|327.382|672.543|

All reference bases have Illumina Q20 coverage when low-MAPQ alignments are included. The apparent 78,566-bp deficit at MAPQ/baseQ20 is attributable to the MAPQ filter at that base quality, not absent short-read coverage. This is consistent with ambiguous/repetitive mapping, though the individual regions have not been classified.

Final original FASTA end/start junctions internally positioned on temporary rotated reference, distinct ONT read names from single continuous alignments spanning at least 1 kb each side, MAPQ>=20, estimated identity >=95% (1-NM/alignment length), no individual I/D/N >500 bp, unmapped and secondary excluded:

| Replicon | Junction after base | Forward | Reverse | Distinct reads |
|---|---:|---:|---:|---:|
| chromosome_A |4644645|103|124|227|
| plasmid_candidate |20955|875|897|1770|

Combined with prior graph-bridge evidence and exact structural transformations, these support the circular representative chromosome and circular plasmid; the alternative inversion evidence remains separately documented.

CheckM2 1.1.0 ran on the unrotated-for-QC, dnaA-oriented selected consensus (`checkm2-validated`, 8 threads), 08:56:44 to 08:59:07, successful. Completeness 100.0%, contamination 0.07%, Neural Network (Specific Model), translation table 11, coding density 0.842, N50 4,744,645 bp, genome 4,785,600 bp, 4,467 predicted CDS, two contigs, no additional notes. These are model estimates, not proof of absolute absence of contamination. Source: user terminal output. Final QC passed; representative sequence remains unchanged, with known residual homopolymer and inversion-phase limitations. Prepare submission package, reconcile existing SUB16735238 before changing NCBI.

### NCBI-formatted complete genome FASTA prepared (1 January 2027)

User generated `short-read-first/chromosome-rescue/NCPPB_4353/ncbi_submission/ncppb-dec-26_NCPPB_4353_complete.fsa` from the validated dnaA-oriented A_v3 representative, replacing only definition lines. Chromosome ID `chromosome` with location=chromosome; plasmid ID `plasmid` with plasmid-name=unnamed (no established plasmid identity assigned); both organism=Xanthomonas theicola, strain=NCPPB 4353, topology=circular, completeness=complete. User confirmed sequence identity via cmp of seqkit sequence-only output, 2 records, 4,785,600 bp total, zero gaps, chromosome 4,744,645 bp, plasmid 40,955 bp, GC 68.17%. Submission FASTA SHA-256 `0cd97272703989e55ce622bd7ecac85d29339db0282ca0cb0d873f502b5e4b64`, saved in `ncbi_submission/submission_fasta.sha256`. Header formatting follows NCBI genome submission guide https://www.ncbi.nlm.nih.gov/genbank/genomesubmit/ ; intended existing BioProject PRJNA1437458, BioSample SAMN66384716, confirm organism metadata and current status of SUB16735238 in portal before replacing/updating existing submission; no new NCBI submission made. Source: user terminal output.

### Public GitHub assembly archive verified (1 January 2027)

With the user's explicit approval of public availability before NCBI release, ten gzip-compressed FASTA assemblies were created on bio-xanthomonas with `gzip -n -9`, covering original Flye and Hybracter baselines, A/B v0 and v1, A_v2 Polypolish, A_v3 Pypolca, final dnaA-oriented representative and the final NCBI-formatted FASTA. Each was checked with `gzip -t`, byte-for-byte comparison of decompressed contents with the original, and SHA-256 verification of the compressed files before pushing. Total local archive ~13 MB. Pushed archive commit [796b8374](https://github.com/davidjstudholme/assembling-bacterial-genomes/commit/796b8374086ce9e342c7be17b5f82011c1847d7a); remote commit file list and both manifest/checksum files verified via GitHub connector (not a fresh binary download and rehash).

- [Archived assemblies](https://github.com/davidjstudholme/assembling-bacterial-genomes/tree/796b8374086ce9e342c7be17b5f82011c1847d7a/short-read-first/chromosome-rescue/NCPPB_4353/archived_assemblies)
- [Submission-ready compressed FASTA](https://github.com/davidjstudholme/assembling-bacterial-genomes/blob/796b8374086ce9e342c7be17b5f82011c1847d7a/short-read-first/chromosome-rescue/NCPPB_4353/archived_assemblies/ncppb-dec-26_NCPPB_4353_complete.fsa.gz)
- [Manifest of source paths and uncompressed checksums](https://github.com/davidjstudholme/assembling-bacterial-genomes/blob/796b8374086ce9e342c7be17b5f82011c1847d7a/short-read-first/chromosome-rescue/NCPPB_4353/archived_assemblies/manifest.tsv)
- [Compressed SHA256SUMS](https://github.com/davidjstudholme/assembling-bacterial-genomes/blob/796b8374086ce9e342c7be17b5f82011c1847d7a/short-read-first/chromosome-rescue/NCPPB_4353/archived_assemblies/SHA256SUMS)

The remote manifest records the previously established exact uncompressed submission FASTA SHA-256 `0cd97272703989e55ce622bd7ecac85d29339db0282ca0cb0d873f502b5e4b64`, and final dnaA-oriented FASTA SHA-256 `847c831811e199161416d87dc38498b035e95bc0b05f80de130de4ed129989b9`. Original local files remain intact. No raw reads/BAMs or NCBI changes were included. Original WGS submission SUB16735238 still processing as shown by user on 1 January; wait and reconcile existing submission before updating. Computational rescue concluded.
