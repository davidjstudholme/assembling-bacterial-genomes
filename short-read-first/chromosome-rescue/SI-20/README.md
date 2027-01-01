# SI-20 (CZ-AB-23-16): chromosome rescue

**1 January 2027 — submitter approved reconstructed assembly for analysis.** The submitter also explicitly authorised public GitHub FASTA archival ahead of the scheduled NCBI embargo date. NCBI correction and final release remain unconfirmed; do not publish unreleased accession identifiers. BioProject PRJNA1582809; BioSample SAMN66383398; existing submission SUB16738035.

## Original assembly and graph

Hybracter produced one 5,126,392 bp contig (64.97% GC; circular=False despite Complete=True). Flye reported contig_3 (5,126,394 bp, 94x, circ=N), path 3,1,-2,1,-2,1. Terminal 50 kb-versus-50 kb minimap2 asm5 yielded no hits. The final assembly_graph.gfa contained edge_3 (5,112,729 bp, dp=94), edge_1 (3,222 bp, dp=230), edge_2 (3,001 bp, dp=145); graph_final.gfa before final polishing had backbone dp=72. Relative depth 230/72=3.19 and 145/72=2.01 supports repeat multiplicity. The links permit a closed traversal, but graph connectivity alone does not prove closure. Summed traversal length: 5,128,397 bp.

## Independent Illumina assembly

Unicycler 0.5.1, Illumina-only (normal, 12 threads): 123 contigs, 5,061,220 bp, N50 177,142 bp. Its loop bridge 69 -> -76,74,-76,74,-76 -> 31 had estimated loop counts 2.12 and 2.09. Minimap2 2.24-r1122 asm5: segment 76 matches edge_1 over 3,061 bp, segment 74 matches edge_2 over 3,001 bp, both 100% identity. Graph boundary differences account for differing edge lengths; traversal patterns agree modulo orientation.

Unicycler contig 7 (191,031 bp) matches the original chromosome exactly over query [0,70728), [70839,74971), [76976,191031), to reference [5051421,5122149), [5122260,5126392), [0,114055), respectively. All coordinates zero-based half-open. Inserting contig 7 [74971,76976) (2,005 bp) between old chromosome ends and rotating by 1,000,000 bp created candidate v0 (5,128,397 bp). The patch matches an existing 2,005 bp copy at 100% and a partial 1,980 bp copy at 100%. The remaining 111 bp interval at v0 [4122149,4122260) differed from the Unicycler sequence at 25 positions (not necessarily 25 SNPs). Replacing it with contig 7 [70728,70839) produced v1, with exact continuous 191,031 bp correspondence at [4051421,4242452).

## Read validation

Input: 1.48 Gbp Illumina and 2.47 Gbp filtered ONT, nominal depth ~289x and ~482x, ONT N50 5,293 bp. Minimap2 map-ont against v0 found no full-array-spanning alignments even without flanks. Approximate expected count from mapped read lengths and uniform random starts: 0.99 across 15,668 bp; 0.44 with 1 kb flanks. Long overlapping reads support the array (e.g. 21,462 bp span, 99.399% identity, MAPQ 60; starts 130 bp inside array and extends 5,924 bp beyond; another 16,400 bp span, 99.451%, MAPQ 60, anchors left and ends 1,990 bp before the array end). No individual molecule with both unique flanks was demonstrated.

59/59 distinct comparable ONT reads preferred v1 over v0 at the 111 bp interval (311 bp test window; median edit bases 24 versus 0). Illumina mapping against v1: 98.69% primary mapped, 97.19% properly paired. MAPQ>=0, BQ>=20 mean coverage: left flank 208.52x, array 213.99x, corrected interval 214.67x, patch 215.12x, right flank 212.34x; zero uncovered positions across 25,668 bp. At MAPQ>=30, most repeat positions lack unique short-read coverage, consistent with mapping ambiguity.

Jellyfish 2.2.10, canonical 31-mers in raw Illumina reads; 16,259 selected distinct markers. Local single-copy flank median 199. Markers increasing 1->2 copies (141) have median 413 (2.075x); 2->3 copies (1,980) median 607 (3.050x); unchanged 2->2 (2,985) median 409 (2.055x), 3->3 (1,117) median 612 (3.075x). Counts support reconstructed multiplicity independently of read placement, not independently of the Illumina dataset used by Unicycler. Overlapping k-mers are correlated, local GC bias not explicitly modelled.

Comparative repeat screen among 23 Hybracter Complete=True Slovenian assemblies: 17 have 2/1 substantial hits to edge_1/edge_2; five (4,10,14,17,26) 0/0; original SI-20 2/2. Candidate v1 has 3/2. Hits use >=80% query coverage, >=95% identity; counts are not definitive copy numbers. Colocalisation/order in other isolates unverified. Expanded A-B-A-B-A array (~15.7 kb versus hypothesised A-B-A ~9.4 kb) plausibly accounts for closure failure; read length, not total yield, appears limiting.

## Nucleotide screen and finalisation

bcftools haploid call against v1: six SNP calls, depths 1–2 (not accepted); one poly-C indel, depth 11, AD 1,8, QUAL 134.361. At 1-based anchor 617622, 20 C vs 17 C. Exact-flank Illumina fragments: 16 C (1), 17 C (2), none 20 C. Diagnostic raw 31-mer median counts: 16 C 4.5, 17 C 8, 20 C zero. Of 441 ONT reads selected, 384 exact-flank tract observations: modal 17 (60), median 19, 20 C (46); 57 unresolved. Broad ONT distribution and low Illumina support mean residual uncertainty. Adopt 17 C as best-supported estimate, not unequivocal proof; v2 differs from v1 only by three-base deletion (5,128,394 bp).

Dnaapler 1.4.0 (MMseqs2 20.ae60e, Pyrodigal 3.7.1) found forward dnaA at input coordinate 2,176,791 with 442/442 AA identical to Q8PEH5. Direct sequence comparison verified forward rotation offset 2,176,790 (0-based), no other sequence changes. Final local file `SI-20_candidate_dnaA.fasta` SHA256 `f4b06b348c855ca95e3084aca3e9e95555fcd14c38600a3911915d9ae87f4e22`.

CheckM2 1.1.0, validated environment: original 100% complete, 0.25% contamination, 4,405 predicted CDSs; reconstructed 100%, 0.31%, 4,408 CDSs. Both coding density 0.853. Small predicted differences do not establish biological contamination or gene gain.

![Evidence for SI-20 rescue](evidence_summary.svg)

The approved reconstruction is strongly supported, but biological circularity is inferred without a uniquely anchored full-array-spanning molecule. A 17 C tract remains a best-supported estimate. Preserve original and intermediate versions; registry selection verified following FASTA archival. No NCBI replacement, amended submission type, or release is confirmed. 
