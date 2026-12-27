# Initial historical Unicycler circular-contig screen

*Preliminary reconnaissance, 27 December 2026. Based on the user's shell output from `grep circular */*unicycler*/assembly.fasta`; not a complete repository-wide audit.*

## Headline

The initial screen returned **43 circular-labelled FASTA records from 16 isolate identifiers across eight historical project directories**. Some records are from paired `.unfiltered.unicycler` and `.unicycler` outputs, so these are not 43 independent replicons. This is a useful starting inventory, not a plasmid count.

The output includes small candidates (about 1.8–9.6 kb), intermediate replicons (about 16–59 kb), larger circular molecules (about 80–136 kb), and one chromosome-sized circular record. Circularity labels are evidence about the assembly graph/topology, not taxonomic or biological identification.

## Records observed

| Project directory | Isolate | Circular-labelled record(s) observed |
|---|---|---|
| `Fera_sequencing_August_2024` | NCPPB-2922 | 37,899 bp; depth 1.46x |
| `Fera_sequencing_August_2024` | NCPPB-3927 | 46,699 bp; depth 2.43x |
| `PRJNA1130015-rhynchosiae` | NCPPB_1827 | plasmid-name=p3.7; topology=circular; completeness=complete (header metadata; length/depth not shown in grep output) |
| `PRJNA1130018-cyamopsidis` | NCPPB_2494 | unfiltered: 42,542 bp, 2.07x; filtered: 118,551 bp, 4.33x; 42,542 bp, 2.02x; 39,580 bp, 1.47x |
| `PRJNA1130018-cyamopsidis` | NCPPB_2997 | unfiltered: 98,133 bp, 1.82x and 1,854 bp, 33.58x; filtered: 98,073 bp, 1.83x, 56,115 bp, 4.92x and 1,854 bp, 36.30x |
| `PRJNA1130018-cyamopsidis` | NCPPB_2998 | 1,854 bp; depth 45.09x |
| `PRJNA1130018-cyamopsidis` | NCPPB_3204 | unfiltered: 106,202 bp, 1.31x and 64,492 bp, 2.33x; filtered: 106,202 bp, 1.32x, 64,492 bp, 2.38x and 1,858 bp, 29.66x |
| `PRJNA1131447-betlicola` | NCPPB_485 | unfiltered: 58,828 bp, 3.25x; filtered: 58,723 bp, 3.03x |
| `PRJNA1131453-cajani` | NCPPB_2063 | unfiltered: 31,875 bp, 3.14x; 28,499 bp, 3.03x; 9,244 bp, 7.54x. Filtered: 5,170,570 bp, 1.00x; 31,875 bp, 3.16x; 28,499 bp, 3.07x; 9,244 bp, 7.51x |
| `PRJNA1131458-khayae` | NCPPB_536 | unfiltered: 136,004 bp, 3.28x and 80,282 bp, 3.17x; filtered: 136,048 bp, 3.57x and 48,782 bp, 4.41x |
| `PRJNA1131458-khayae` | NCPPB_646 | unfiltered: 80,980 bp, 2.25x and 48,924 bp, 3.03x; filtered: 80,980 bp, 2.27x and 48,904 bp, 3.07x |
| `PRJNA742925` | NCPPB_2182 | 22,244 bp, 5.55x; 9,613 bp, 1.00x |
| `PRJNA742925` | NCPPB_2368 | 38,001 bp, 3.58x; 1,147 bp, 24.23x |
| `PRJNA742925` | NCPPB_2832 | 1,911 bp; depth 38.76x |
| `PRJNA742925` | NCPPB_570 | 23,350 bp, 0.33x; 16,639 bp, 0.60x |
| `PRJNA988133-Xcc` | WHRI_8978 | 39,907 bp; depth 3.43x |

*The table groups records by isolate for readability; it preserves the lengths and depths printed in the original grep output. Exact FASTA headers, file hashes, sequence identity and assembly-graph evidence still need to be captured programmatically.*

## Initial priorities

1. **NCPPB_2997 and NCPPB_2998:** the 1,854-bp high-depth circular records are strong small-replicon candidates for sequence-level comparison. Determine whether they are identical or near-identical, whether they have replication/maintenance features, and whether they are present in raw reads from each isolate. Their shared size alone does not establish identity or cross-sample transfer.
2. **NCPPB_3204, NCPPB_536 and NCPPB_646:** larger multi-replicon candidates; compare filtered and unfiltered assembly versions and investigate why candidate lengths or counts differ.
3. **NCPPB_2494 and NCPPB_485:** reconcile assembly-version differences before interpreting the records as biological differences.
4. **NCPPB_2063:** treat the 5,170,570-bp circular record as a likely chromosome-scale assembly record, not a plasmid candidate by size alone. The three smaller records warrant independent review.
5. **NCPPB_1827:** retain the explicit `plasmid-name=p3.7` header annotation as useful provenance, but verify the sequence and source record.

## Required next analysis

- Build a machine-readable manifest of every FASTA header in all historical Unicycler outputs, not just headers containing the word `circular`. Include path, project, isolate, assembly version, contig ID, length, depth, circularity/header metadata, sequence SHA256 and assembly file checksum.
- Compare candidate sequences across unfiltered/filtered assemblies using circular-aware identity (rotation and reverse-complement aware), then cluster near-identical sequences. Do not deduplicate on length.
- Check each candidate against the isolate's chromosome and all other contigs, existing plasmid databases/references, annotation and raw Illumina/ONT reads. Confirm circular-junction support and competitive coverage.
- Distinguish plasmid from chromosome, phage, integrative element, organellar sequence, contamination and graph artefact. Retain uncertain calls as unresolved.
- Record whether the sequence was already present in a public assembly, was present only in an intermediate assembly, or is genuinely absent from the released assembly. This distinction is central to the NCPPB 994 lesson.
- Expand beyond these glob-matched paths only after inventorying all project directories and sequencing datasets. The shell glob is a reconnaissance query, not evidence that all historical projects have been covered.

## Interpretation

This preliminary screen demonstrates that historical Unicycler assemblies already contain a useful set of candidate circular molecules and that a systematic audit can start with existing assemblies and graphs rather than immediately reassembling every historical sample. It does **not** establish that all 43 records are plasmids, nor that the current public genome assemblies omitted them.

See the [central retrospective plasmid audit handover](RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md) for the wider workflow and sequencing-project roadmap.
