# Recovered NCBI submission assemblies

These nine FASTA files were recovered by David J. Studholme from the NCBI submission portal on 11 December 2026. They are preserved byte-for-byte from the supplied archive, with original filenames. macOS archive metadata is excluded.

These are submission-portal copies, not necessarily the final publicly released GenBank sequences. Submission identifiers and revision histories have not been independently established. Do not infer public release, accession correspondence, assembly quality or the cause of sequence differences from filenames alone.

The files are distinct from the historical preparation files in `../for-submission/`. They are supporting provenance records, not independent assembly runs, and do not change the preferred assembly catalogue.

## Manifest

`submission_manifest.tsv` records isolate identifiers inferred from filenames, original filenames, reported source, recovery date, sequence counts and total nucleotide lengths. `file_sha256` hashes the original file bytes. `sequence_content_sha256` hashes the newline-joined sorted list of SHA-256 digests of individual upper-case sequences, excluding headers and line wrapping, preserving sequence multiplicity, orientation and starting coordinates. This follows the convention used by the existing NCBI sequence verification catalogue.

The NCPPB 552 submission fingerprint matches the saved verification fingerprint for GCA_062052474.1. Other sequence relationships should be established by comparing these files with local assembly outputs and accessioned FASTAs.
