# ENA recovery attempts for missing NCBI assembly records

Date: 2026-12-11

Related registry: [`../ncbi_record_issues.tsv`](../ncbi_record_issues.tsv).
NCBI correspondence of 2026-11-18 (case GBC-866 1) reported suspected technical removal of assembly records while associated sequence records remained live.

## Observations

- ENA Browser XML API request for GCA_041519365.3 returned HTTP 500.
- ENA Portal API assembly search by BioSample SAMN42178452 returned unversioned GCA_041519365 with description NCPPB645v1_ONT assembly for Xanthomonas axonopodis pv. cassiae.
- Searches by unversioned accession root for all eleven affected versions returned header-only responses except the request labelled GCA_041519365.3, which returned the same unversioned accession and description. The request labelled GCA_041519365.2 used the identical root query but returned no row. Neither response identifies the missing version.
- The attempted URL https://ftp.ebi.ac.uk/pub/databases/ena/assembly/GCA_041/GCA_041519/GCA_041519365.3_sequence_report.txt returned HTTP 404. The archive path has not been independently verified.

## Conclusion

No missing version was recovered by these tests. Empty search results and HTTP errors do not prove absence from ENA or loss of underlying sequences. Restoration status remains unknown for all eleven versions. Defer further recovery attempts pending updated archive metadata or NCBI clarification; avoid duplicate submissions based solely on missing assembly records.
