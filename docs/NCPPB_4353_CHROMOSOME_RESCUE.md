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
