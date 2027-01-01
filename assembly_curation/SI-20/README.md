# SI-20 (CZ-AB-23-16) approved reconstructed assembly

Approval: 1 January 2027. Submitter explicitly approved for preferred analysis and public GitHub FASTA archival. Exact server FASTA checksum verified; approved archive and analysis registry updated. Do not infer NCBI upload or release.

- 5,128,394 bp, one chromosome, 64.97% GC, dnaA oriented.
- SHA256 (exact local FASTA bytes): `f4b06b348c855ca95e3084aca3e9e95555fcd14c38600a3911915d9ae87f4e22`.
- CheckM2 1.1.0: 100% completeness, 0.31% contamination.
- Circularity strongly supported but inferred: no uniquely anchored full-array-spanning Nanopore read. Homopolymer 17 C is best-supported estimate; residual uncertainty. See [full evidence and illustration](../../short-read-first/chromosome-rescue/SI-20/README.md).

Existing WGS draft SUB16738035 (SAMN66383398, PRJNA1582809, original file `si-dec-2026_20_hybrid.fsa`). Ask GenBank how to replace the already assigned WGS draft with a chromosome-level/non-WGS record (do not create a duplicate). Preserve existing registered organism/strain and BioSample metadata. Scheduled 2028-01-01 or earlier if accession or sequence is public; submitter permits public FASTA availability; this may affect release timing. Do not disclose unreleased accession. Portal status and NCBI acceptance remain unverified.

## Replacement file preparation

Use [the checksum-verified preparation script](../../scripts/prepare_si20_ncbi_replacement.py) to generate `si-dec-2026_20_hybrid.fsa` locally from the approved FASTA. It checks the actual original submitted FASTA against the original local chromosome, preserves original sequence ID and source modifiers, and adds/replaces chromosome, circular and complete modifiers. It verifies all 5,128,394 nucleotide bases after writing and refuses to overwrite an existing file. This is a proposed replacement pending GenBank instructions on changing the assigned WGS draft; no upload is performed. On 1 January 2027 the submitter ran the script successfully; original sequence and metadata checks passed, and all 5,128,394 replacement bases were verified identical to the approved archive. Local replacement: `~/ncbi-si20-replacement-2027-01-01/si-dec-2026_20_hybrid.fsa`. Header: `>contig00001 [organism=Xanthomonas campestris pv. campestris] [strain=CZ-AB-23-16] [location=chromosome] [topology=circular] [completeness=complete]`. SHA256 `7a567bfe541717ff8255599aa6f5581adad22b84f8739bbb42ce399c02beb035`. Approved FASTA, registry and all six compressed source/trial FASTAs archived on main in the transaction ending at [9a58e66e](https://github.com/davidjstudholme/assembling-bacterial-genomes/commit/9a58e66e). Await GenBank instructions; no upload, accession change or release confirmed.
