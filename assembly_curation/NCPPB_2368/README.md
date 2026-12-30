# NCPPB 2368: manually curated submitted assembly

## Provenance

Documented on 11 December 2026 using the submitter's account and exact sequence comparison performed on bio-xanthomonas.

- Submission ID: SUB16686620 (processing in the observed submission portal snapshot).
- Recovered submission: `submitted-assemblies/NCPPB_2368_final.fasta`.
- Hybracter source: `PRJNA742925/hybracter-hybrid/FINAL_OUTPUT/incomplete/NCPPB_2368_final.fasta`.
- Unicycler source: `PRJNA742925/NCPPB_2368.unicycler/assembly.fasta`.

## Curation

| Operation | Source contig | Length (bp) | Reported depth | Reported circularity |
|---|---|---:|---|---|
| Remove | Hybracter contig00022 | 37992 | Not recorded | Not established |
| Add | Unicycler 18 | 38001 | 3.58x | true |
| Add | Unicycler 36 | 1147 | 24.23x | true |

The other 25 Hybracter contigs are unchanged. The original Hybracter assembly has 26 contigs and 5102197 bp; the curated assembly has 27 contigs and 5103353 bp.

## Reproduction

From the repository root, with SeqKit available:

```bash
H=PRJNA742925/hybracter-hybrid/FINAL_OUTPUT/incomplete/NCPPB_2368_final.fasta
U=PRJNA742925/NCPPB_2368.unicycler/assembly.fasta

{
    seqkit grep -v -p contig00022 "$H"
    seqkit grep -p 18 "$U"
    seqkit grep -p 36 "$U"
} > /tmp/NCPPB_2368_reconstructed.fasta

PYTHONPATH=scripts python3 - <<'PY'
from pathlib import Path
from verify_ncbi_sequences import read_fasta, classify, content_hash

a = read_fasta(Path("/tmp/NCPPB_2368_reconstructed.fasta"))
b = read_fasta(Path("submitted-assemblies/NCPPB_2368_final.fasta"))
print("Relationship:", classify(a, b))
print("Reconstructed:", content_hash(a))
print("Submitted:    ", content_hash(b))
PY
```

Observed output:

```text
Relationship: identical_sequence_multiset
Reconstructed: d999bd2c1a1acae28e654966e5b95f37b1b238f871e447f5ec0892e4bc72c4fe
Submitted:     d999bd2c1a1acae28e654966e5b95f37b1b238f871e447f5ec0892e4bc72c4fe
```

The fingerprint ignores FASTA headers, case, wrapping and sequence order, but preserves sequence multiplicity, orientation and start coordinates.

## Interpretation and limitations

The submitted FASTA is a reproducible curated combination of Hybracter and Unicycler outputs. It is a candidate preferred curated assembly, distinct from a preferred unmodified assembler output. Exact reconstruction verifies provenance, not biological accuracy. The 38 kb circular contig has relatively low reported Unicycler depth; equivalence to the removed Hybracter contig has not been established by alignment. Circularity and plasmid identity have not been independently validated. No assembly recommendation or public release status is changed by this note.

## NCBI status update (28 December 2026)

GenBank assigned a WGS accession to SUB16686620 (PRJNA742925; SAMN42280123), and PGAP output passed automated release validation. The PGAP notice specifies 2 January 2027 or earlier if accession/sequence becomes public; final manual review and release remain unverified. The newly assigned accession is withheld from public GitHub pending release verification. When released, compare the deposited sequences with the recovered submission using the fingerprint above; do not assume sequence identity or revise assembly preference solely because PGAP validation passed. See [NCBI checkpoint](../../docs/ncbi-submission-checkpoint-2026-12-30.md).
