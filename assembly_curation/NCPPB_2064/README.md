# NCPPB 2064 — approved reconstructed genome

**Approved by David Studholme on 2 January 2027 as preferred analysis assembly.** Exact server FASTA observed in investigator's terminal results; archival and registry integration pending verified server transfer.

- BioProject PRJNA1437458; BioSample SAMN56511367 (recent sequencing runs).
- Expected final file: `NCPPB_2064_candidate_dnaA.fasta`.
- File SHA256: `4b47e149d51a36d2e085fc720b9ca056e5b057948e0f19d6cd8f16ff3d7d68a0`.
- 3 replicons, 5,399,245 bp, 64.52% GC; no gaps.
- Original assembly remains unchanged; NCBI submission/accession status is separate.

## Results

| Replicon | Original bp | Curated bp | Change |
|---|---:|---:|---:|
| chromosome00001 | 5269038 | 5293503 | +24465 |
| plasmid00001 | 77750 | 77757 | +7 |
| plasmid00002 | 27985 | 27985 | 0 |
| total | 5374773 | 5399245 | +24472 |

See the [rescue evidence and proportional illustration](../../short-read-first/chromosome-rescue/NCPPB_2064/README.md).

CheckM2 1.1.0: 100% completeness in both, estimated contamination 0.55% original / 0.59% curated; CDS 4582 / 4601. Dnaapler 1.4.0 identified dnaA (442 aa, 100% coverage, 99.77% identity), reverse complemented and rotated V4 (offset 3829606 in reverse complement, zero-based). Exact circular sequence equivalence and plasmid preservation passed. V4 file SHA256 before reorientation: `72149a37920078ee9efad33dd15896884634f07b9f214b774a1e16edf2e31490`.

## Limitations

No single Nanopore read joins both unique outer flanks of the entire 57,795 bp tandem array. Its structure is inferred from anchored junction reads, copy-number evidence and overlapping reads. The plasmid indels have strong local haplotype support but were not independently tested with distant unique anchors. Mapping coverage and CheckM2 are not proof of absolute accuracy. Both plasmids were circular in the original Hybracter output.

## NCBI

An earlier potentially inaccessible submission was recalled in December 2026; existence and accession unconfirmed. Contact GenBank with the BioSample and BioProject before creating a new genome submission. Confirm organism/strain metadata, existing SeqIDs (if updating), and release settings with the submitter/NCBI. No upload or accession assignment is claimed. Use [NCBI genome update instructions](https://www.ncbi.nlm.nih.gov/genbank/wgs_update/).
