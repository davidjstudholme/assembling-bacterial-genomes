# Prepare December 2026 Illumina-only rescue genomes

Run from the repository root after creating the local QC folder as in the Dec 23 rescue workflow. The input files are the original Unicycler `assembly.fasta` files; the QC folder must contain `input/<sample>.fna`, `checkm2/quality_report.tsv`, `gtdbtk-ani/gtdbtk.ani_closest.tsv`, and `input-read-stats.tsv` generated from the exact R1/R2 FASTQs in the assembly plan.

```bash
python3 -m unittest discover -s scripts/tests -p 'test_prepare_ncbi_shortread.py' -v
python3 scripts/prepare_ncbi_shortread.py \
  --qc "$HOME/ncbi-dec26-shortread-qc" \
  --out "$HOME/ncbi-dec26-shortread-prepared"
```

The script validates the exact QC input sequence files against the current assemblies, checks QC summaries and read pairs, retains only contigs longer than 200 nt (conservative reading of the [NCBI WGS guidance](https://www.ncbi.nlm.nih.gov/genbank/wgs/)), and rejects invalid or ambiguous bases and exact/reverse-complement duplicate retained sequences. It refuses to remove more than 1% of the assembly by length, preserves original sequences, records all original headers/checksums and omissions, verifies written FASTAs and archive content, and calculates nominal Illumina-only depth from actual input bases divided by the retained assembly length. Output must be a new directory outside the repo. No chromosomes, plasmids, topology or complete replicons are inferred from these fragmented assemblies.

These are preparation checks, not an independent contamination screen or proof of readiness. CheckM2 v1.1.0 reported 100% completeness and 0.03–0.56% contamination on 23 December; the environment warned that its scikit-learn version differed from the model serialization version. GTDB-Tk v2.8.0/r232 ANI rep matched the three Murray genomes to X. campestris. Confirm source qualifier, taxonomic identity, foreign/vector contamination screening, duplicate-submission status and release/PGAP options in the portal. The NCPPB 1106 archive is deliberately labelled identity-review: compare to the published equivalent strain ICMP 2844 (GCF_001401135.1) before proceeding. NCPPB 4353 is not included because the hybrid assembly was submitted separately.

Two archives and their matched Genome Info TSVs appear in `archives/`; the one for PRJNA1582795 contains three Murray samples. The PRJNA1437286 archive contains only NCPPB 1106, pending the above identity review. The proposed release for these projects is immediate after processing; confirm in the portal. Coverage is nominal input read depth, not mapping-derived depth. Record the final submission identifiers after upload. Do not commit the local QC inputs, FASTAs or packages to GitHub.
