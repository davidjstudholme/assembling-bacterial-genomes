# NCPPB 481 reconstructed genome

Date: 1 January 2027

DnaA-oriented reconstructed assembly explicitly approved by the submitter on
1 January 2027 as the preferred analysis assembly. Correction of existing
GenBank submission SUB16687085 is pending.

- Chromosome: 4,951,664 bp
- Unchanged plasmid: 21,101 bp
- Total: 4,972,765 bp
- CheckM2 completeness: 100%
- CheckM2 contamination: 0.18%

The chromosome reconstruction is supported by the Illumina-only
Unicycler assembly, continuous read depth, and a single continuous
22,453 bp Nanopore reference-spanning alignment across the repaired
region. Additional independent copies of the fragments are not
excluded solely by these observations.

No further nucleotide polishing was performed. Three low-depth
variant calls elsewhere in the assembly were not accepted.

See the [full rescue documentation](../../short-read-first/chromosome-rescue/NCPPB_481/README.md)
and [archived assemblies](../../short-read-first/chromosome-rescue/NCPPB_481/archived_assemblies/manifest.tsv).

No NCBI replacement upload or accession assignment has been confirmed.

## NCBI replacement handover

- Existing submission: SUB16687085; BioProject PRJNA742925; BioSample SAMN42278566.
- Replacement filename: `NCPPB_481_final.fasta`; retain IDs `chromosome00001` and `plasmid00001`.
- Organism as in existing correspondence: *Xanthomonas axonopodis* pv. *biophyti*; strain NCPPB 481.
- Chromosome: circular, complete (read-supported inferred topology); retained plasmid: circular, complete as previously annotated. Remove separate entries for plasmid00002 and plasmid00003, whose sequence is incorporated into the chromosome.
- Approved archived assembly file SHA256: `4aa63370f820802df2c6c18a9c14d24b9d9035748314e9ade2d69966d3ac22f6`; registry sequence-content SHA256: `d0beccc05683296f4cdb8f0818167f616cff954fe6d1c70e94bda76916cbefd9`.

A replacement FASTA was prepared on 1 January 2027 with unchanged sequence bases and NCBI source/topology modifiers. The existing plasmid name was not available in the correspondence: the prepared file uses `unnamed` provisionally (replace with the existing portal name if different). The replacement file SHA256 with that placeholder is `4105b7528d71289ce0a37b2b340ae7a299135aa5babc5c66e2cc9ab711e4a366`.

To regenerate from the archived approved FASTA, preserving the existing plasmid name:

```bash
python3 assembly_curation/NCPPB_481/prepare_ncbi_replacement.py \
  --output /tmp/NCPPB_481_final.fasta \
  --plasmid-name 'EXISTING_PLASMID_NAME'
```

Use `unnamed` only if confirmed appropriate. The script verifies the source file checksum, replicon IDs and lengths, and exact sequence identity; it refuses to overwrite existing files. NCBI has been asked to reopen Fix submission. Replace the file in the existing submission once access is granted; do not create a duplicate. Verify both replicon annotations and review the validation result. No portal status, accession or release claim has been changed.
