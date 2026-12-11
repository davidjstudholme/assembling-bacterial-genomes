# ENA recovery attempts for missing NCBI assembly records

Date: 2026-12-11

Related registry: [`../ncbi_record_issues.tsv`](../ncbi_record_issues.tsv).
NCBI correspondence of 2026-11-18 (case GBC-866 1) reported suspected technical removal of assembly records while associated sequence records remained live.

## Observations

- ENA Browser XML API request for GCA_041519365.3 returned HTTP 500.
- ENA Portal API assembly search by BioSample SAMN42178452 returned unversioned GCA_041519365 with description NCPPB645v1_ONT assembly for Xanthomonas axonopodis pv. cassiae.
- Searches by unversioned accession root for all eleven affected versions returned header-only responses except the request labelled GCA_041519365.3, which returned the same unversioned accession and description. The request labelled GCA_041519365.2 used the identical root query but returned no row. Neither response identifies the missing version.
- The attempted URL https://ftp.ebi.ac.uk/pub/databases/ena/assembly/GCA_041/GCA_041519/GCA_041519365.3_sequence_report.txt returned HTTP 404. The archive path has not been independently verified.

## Successful FASTA recovery

Subsequent testing on 2026-12-11 established that the ENA Browser FASTA endpoint works even when the Portal search returns no matching metadata:

```bash
curl -fLsS "https://www.ebi.ac.uk/ena/browser/api/fasta/${acc}?download=true&gzip=true" -o "${acc}.fasta.gz"
```

Nine of eleven requested assembly versions were recovered as gzip-compressed FASTA and inspected using SeqKit and their sequence headers. The recovered strain identifiers, component nucleotide accessions, sequence counts and total lengths are recorded in the linked registry. The nine files contain 46,137,999 bases across 20 sequences, described in their headers as nine chromosomes and eleven plasmids. No corresponding isolate keys occur in the current assembly recommendations. These files are historical deposited sequences, not newly selected local assembler outputs.

The two requested later versions GCA_041519365.2 and GCA_041519365.3 (NCPPB 645) were not recovered. The earlier unversioned search result does not establish availability of either version.

## Interpretation and preservation

Assembly record restoration at NCBI, accessibility of individual NCBI nucleotide records, successful ENA FASTA retrieval, and sequence identity with local assembler outputs are distinct questions. NCBI reported the underlying sequence records remained live; the individual NCBI accessions have not been independently checked in this investigation. Restoration status remains unknown for all eleven versions. Recovery from ENA does not resolve the NCBI assembly record issue.

Preserve the raw search responses, genome statistics, recovered compressed FASTA files and sequence/file checksums. Do not resubmit solely because an assembly record is missing from NCBI Datasets. Keep recovered historical deposits separate from the current 177-isolate catalogue. No sequence comparisons against original local assemblies were made for these nine genomes.
