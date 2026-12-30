# NCBI submission checkpoint — 30 December 2026

Evidence: submitter-supplied NCBI GenBank correspondence dated 28–30 December 2026 (accession assignment, PGAP available, automated acknowledgments, chrinfo, CPUPD and submission-access inquiry/replies). This is a correspondence-based status snapshot, not an independent public database or portal check. Raw correspondence and account details are not reproduced.

## Assigned accessions / PGAP: PRJNA742925

| Strain (submitted label) | Submission | BioSample | Status |
| --- | --- | --- | --- |
| NCPPB 840 (*X. axonopodis* pv. *patelii*) | SUB16687091 | SAMN42280122 | WGS accession assigned; initial validation passed; PGAP output passed automated release validation |
| NCPPB 2368 (*X. axonopodis* pv. *pedalii*) | SUB16686620 | SAMN42280123 | WGS accession assigned; PGAP output passed automated release validation |

Both PGAP notifications specify 2 January 2027 or earlier if the accession/sequence becomes public. NCPPB 840's earlier accession letter says release following processing; use the later PGAP date for planning. Neither has confirmed public release or a new GCA accession in these messages. The assigned WGS master accessions are deliberately omitted from public GitHub until release is verified to avoid triggering early release. The correspondence contains the exact accessions. PGAP output is for review, not final: manual indexing may change it. Review the GB/SQN outputs in the portal if accessible; check public WGS and Assembly records after the release date, record exact versioned identifiers and compare the published sequences to the recovered submitted FASTAs. Preserve the older public assembly for 840; for 2368 see [curation provenance](../assembly_curation/NCPPB_2368/README.md).

## Open GenBank queries

| Priority | Strain(s) / submission / BioSample | Required next step | Status |
| --- | --- | --- | --- |
| Deadline 27 January 2027 | NCPPB 2228 (*biophyti*), SUB16687078, SAMN42280121 | Check chromosome ends and spanning-read/assembly evidence: are ends contiguous without gap or overlap? Reply using original subject. NCBI warns it will remove submission from queue if no reply by deadline. | Inquiry 28 December, no reply evidenced |
| High | NCPPB 481 (*biophyti*), SUB16687085, SAMN42278566 | Review chromosome00001 (4,941,137 bp) for complete circularity and absence of terminal gap/overlap. Review plasmid00002 (10,267 bp) and plasmid00003 (391 bp) for identity, defensible names, circularity and completeness; plasmid00001 (21,101 bp) alone is annotated named/circular/complete. Investigate tiny sequence before calling it a plasmid; do not delete or relabel without evidence. | Fix button requested 29 December; not confirmed opened |
| High | NCPPB 577 (*desmodiigangetici*), SUB16687087, SAMN42278567; NCPPB 885 (*desmodiirotundifolii*), SUB16687095, SAMN42278569 | NCBI identified the original chromosomes CP167232 and CP167236 but could not locate plasmids. Check the mapping of CP accessions to strains, prior deposits and original/new FASTAs; answer whether plasmids were previously submitted. Older GCA_041464215.1 and GCA_041464115.1 are each chromosome-only per catalogue snapshot. Do not infer plasmid novelty solely from missing records. | Joint inquiry 28 December; no reply evidenced |
| Cross-project blocker | NCPPB 557 (*X. citri*), SUB16088649, PRJNA1437458, SAMN56511389 | NCBI identified ownership/login mismatch. Submitter requested consolidation of accounts or instructions for recovery on 30 December. Await NCBI response and then correct existing submission or obtain an alternative correction mechanism; avoid a duplicate submission. | Access remains unresolved |

Use the original inquiry subjects when replying. Verify evidence before asserting topology or plasmid identity; retain original and corrected assemblies and document exact sequence changes. Do not change catalogue taxonomy based on submission labels.

[Submission tracker](../ncbi_submission_status.tsv) · [Assignment evidence](../ncbi_accession_assignments_2026-12-28.tsv) · [Assembly submission summary](../assembly_submission_summary.tsv) · [Roadmap](../ROADMAP.md) · [Handover](../HANDOVER.md).
