# Prepare December 2026 Hybracter genomes for GenBank

See the [NCBI genome submission instructions](https://www.ncbi.nlm.nih.gov/genbank/genomesubmit/), checked 2026-12-23. This is a **local preparation and screening** workflow for unannotated FASTA batch submissions; it does not upload, annotate or submit anything. Run on bio-xanthomonas against the current repository checkout, after Hybracter finishes writing the relevant outputs.

## 1. Check first

From the repository root (Python 3.9+, standard library only):

```bash
python3 scripts/prepare_ncbi_hybracter.py \
    --check-only --out "$HOME/ncbi-dec26-check"
```

Read `assembly_audit.tsv` and `contig_audit.tsv`. The first lists each discovered or expected genome (including registered samples without final outputs); the second records original IDs, type and topology from Hybracter, lengths, terminal Ns removed, and sequence SHA256 checksums. An exit status of 1 means one or more samples are held; it does not mean the passing samples failed. Always use a **new** output directory outside the repository; the script refuses existing directories and directories inside this checkout.

The two registration tables dated 22 and 23 December 2026 supply the local sample to BioProject/BioSample/organism/source-name mapping (including the confirmed Murray spelling corrections). The local registration label `xcc-slovenia` refers to `si-dec-2026`. The tool reads any later registration TSVs with the same schema, rejecting conflicting mappings. Confirm the source name and whether the registered attribute is strain or isolate before submission: the default is strain, but `--qualifier isolate` is available for project-specific runs. Do not substitute an inferred taxonomic name without reconciling the BioSample.

## 2. Prepare submission files

```bash
python3 scripts/prepare_ncbi_hybracter.py \
    --out "$HOME/ncbi-dec26-prepared" \
    --si-release-date 2027-12-23
```

You can restrict either command with one or more `--project` flags; for example, `--project ncppb-dec-26`.

Each eligible assembly is read once from its `FINAL_OUTPUT/{complete,incomplete}/*_final.fasta` (not the chromosome/plasmid FASTAs in addition). All replicons go in one uniquely named .fsa file, with retained unique SeqIDs and source qualifiers. The script checks sequence lengths against the per-contig statistics and total size/count against the summary. It adds chromosome location and unique unnamed plasmid names for unambiguously typed, circular replicons in the complete set, e.g.:

```text
>chromosome00001 [organism=Example species] [strain=Example] [location=chromosome] [topology=circular] [completeness=complete]
>plasmid00001 [organism=Example species] [strain=Example] [plasmid-name=unnamed1] [topology=circular] [completeness=complete]
```

Incomplete assemblies use WGS, without invented replicon assignment or circularity. FASTA is written in uppercase, wrapped at 80 bases; terminal Ns are removed where appropriate and accounted for in the audit. No original sequence files are edited. Within an assembly, same-length records are checked for exact identity or reverse-complement identity; when both are circular, rotation is also considered. Exact duplicates are held, and equal-length but non-equivalent plasmid pairs are held for alignment review. Different hashes alone do not establish distinct circular replicons. Written sequences are reread and compared to the expected records. Any contig under 200 nt, internal Ns, non-ACGT ambiguity, invalid IDs, mismatches, or uncertain replicon assignment blocks the **whole genome**, rather than quietly discarding a contig or falsely asserting completeness.

The extra QC gates (3–9 Mb total assembly length, longest-contig coverage at least 20x, one chromosome assignment in the complete set) are conservative review triggers for these particular projects, not GenBank requirements. Existing submission records, exclusions matching the run, and unresolved submission deferrals are also held. A legitimately incomplete assembly may pass as WGS; a non-circular chromosome or apparently fragmented plasmid in the complete directory needs interpretation before assigning its status. Do not change its topology just to clear the gate. Add a documented, reviewed correction to the underlying assembly/metadata or revise the workflow for a verified special case.

### Initial review:

* Murray local 527 (registered S27 (2)) has two large circular chromosome calls with contrasting GC; investigate whether mixed culture.
* Murray HA14_1, HA14_2 and LPO1_4 have single-digit longest-contig coverage; the latter two also have notably small assemblies. Do not submit as-is.
* NCPPB 1106 is only ~158 kb, with 3x longest-contig coverage.
* NCPPB 2182 has a recorded historical contamination/identity-related deferral. The new assembly is much more plausible, but resolve the earlier concern explicitly before clearing it.
* NCPPB 2388 contains a 138 nt contig and many non-circular putative plasmids. NCPPB 631 and 2598 contain non-circular putative plasmids; NCPPB 2371 and 2436 have non-circular chromosome calls.
* Slovenian sample 4 (21-912-11, SAMN66383384) contains two 51,937 bp circular plasmid calls. Direct comparison of the tracked plasmid FASTA shows that plasmid00001 and plasmid00002 are reverse complements with a circular rotation; their sequence SHA256 hashes match the local audit. Treat as one distinct plasmid sequence, pending review of the duplication and a provenance-preserving correction to a submission copy. The original Hybracter files are retained. A curator-approved correction is now in `assembly_curation/replicon_curation.tsv`: retain plasmid00001 and omit plasmid00002 only from the NCBI submission copy. Expected raw size 5,194,173 bp; corrected size 5,142,236 bp (two sequences).
* Slovenian sample 20 is reported as non-circular. Some additional registered Slovenian samples were not yet in the tracked FINAL_OUTPUT at the time of checking; rerun once available.

These observations are from the tracked Hybracter summary/statistics, not independent biological QC. Perform contamination screening (e.g. NCBI FCS), taxonomy/identity and assembly quality checks and resolve possible prior deposits before upload. Passing local checks is not equivalent to NCBI validation.

### Documented replicon curation

The versioned [replicon curation table](../assembly_curation/replicon_curation.tsv) records approved exact circular plasmid omissions, including sample, BioSample, source path, retained and omitted SeqIDs, both input sequence SHA256 checksums, date and rationale. The raw assembly, statistics and original FASTA are not modified. Each decision is revalidated against the input sequence data and topology before a submission copy is generated; the retained and omitted records must be exactly equivalent after rotation and/or reverse complementation. If anything changes or is inconsistent, the assembly is held.

The assembly audit reports `curation_removed_bp` and `curation_actions`; the contig audit retains an entry (including input checksum and length) for each omitted replicon, with zero output bases and explicit retained SeqID/reason. A missing or unapproved duplicate remains a HOLD. Other checks are still enforced. This table is a source of curation decisions, not a replacement for the existing curated assembly catalogue; downstream users must explicitly use the curated submission copy or implement the same approved decision, rather than assume raw Hybracter files have been changed.

### Complete the Genome Info coverage fields

After FASTA preparation, use the exact post-processing input read statistics retained under Hybracter's `processing/qc/seqkit/` (not raw facility yields or longest-contig mapped depth):

```bash
python3 scripts/complete_ncbi_genome_info.py --prepared "$HOME/ncbi-dec26-prepared"
```

This creates a separate `genome-info-completed.tsv` beside each draft, and `genome-coverage-provenance.tsv` in the prepared directory. Coverage is the sum of filtered long read bases and trimmed R1 + R2 bases divided by actual prepared assembly bp (including plasmids and after approved curation), rounded to the nearest integer in x units. This is nominal processed-read depth, not mapping-derived coverage; excess contamination, uneven coverage or incomplete assembly may affect it. Inspect the separate ONT and Illumina estimates in the provenance file. The project 12388 facility records support Illumina NovaSeq X and Oxford Nanopore; the method/version is verified against the draft. The tool verifies batch names/BioSamples against PREPARED audit entries, checks FASTA SHA256, requires paired mate counts and exact sample-specific input filenames, refuses overwrites and fails on missing or inconsistent statistics. Archive contents are unchanged. Before upload, compare the completed header and fields with the current NCBI Genome Info template and finish biological QC.

## 3. Upload each batch separately

Prepared FASTAs are separated by project, BioProject, WGS/non-WGS status and release plan. This keeps the Slovenian embargo separate and also avoids mixing the NCPPB Xanthomonas and Pseudomonas BioProjects.

A `genome-info-draft.tsv` in each output folder contains the BioSample and FASTA filename plus the method/version (Hybracter 0.12.0) and sequencing platforms. **It is a draft, not an upload-ready Genome Info table.** Transfer to the current NCBI Genome Info template or enter in the portal and supply actual estimated genome coverage (the Hybracter longest-contig coverage in the audit is a diagnostic, not necessarily genome-wide coverage). Confirm method/version and platforms against the recorded environment and sequencing metadata.

Use the [Genome Submission Portal](https://submit.ncbi.nlm.nih.gov/) and choose Batch/multiple genomes. Reuse existing BioProject and BioSample accessions; select the corresponding assembly type and confirm gap information, authors, title and whether to request PGAP. Upload only the .fsa files of one batch, not the audit or draft TSV. Review the portal validation report and record the SUB identifier. Check the portal for existing submissions and updates before submitting.

Release plan: Murray and NCPPB are marked immediate as a proposed default (confirm before submitting). Slovenian PRJNA1582809 is assigned 2027-12-23 as a planned embargo end (one year from 2026-12-23; adjust to actual submission date if later); explicitly select that date in the portal, and ensure the BioProject, BioSample and SRA release settings are coordinated. NCBI can release earlier upon publication. The repository itself is public: an NCBI embargo does not undo publication of sequences on GitHub. Do not commit prepared files, reports or archives to GitHub; consider separately whether public repository access and history need to be restricted.

## Tests

```bash
python3 -m unittest discover -s scripts/tests -p 'test_prepare_ncbi_hybracter.py' -v
```
