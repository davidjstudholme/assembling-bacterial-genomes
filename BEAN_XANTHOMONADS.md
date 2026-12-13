# Bean-associated Xanthomonas — Nyagatare and the lablab collection

Two papers by Aritua and colleagues in 2015 connect five isolates to the newer assemblies in [PRJNA1437458](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437458). They address different lineages and hosts. Nyagatare came from common bean in Rwanda. The other four isolates came from lablab in Sudan and Zimbabwe.

## Nyagatare (NCPPB 4594) — from an unnamed clade to a bean disease reported in Brazil

| Evidence | Interpretation |
|---|---|
| [Aritua et al. (2015), FEMS Microbiology Letters](https://doi.org/10.1093/femsle/fnu055) | The Rwandan draft represented the then unnamed species-level clade 1. At least 100 kb showed little or no similarity to the other xanthomonads available at the time. That estimate depends on the comparison set. |
| [Comparative genomics of a cannabis pathogen (2015)](https://doi.org/10.3389/fpls.2015.00431) | Nyagatare shared 96.3–96.4% average nucleotide identity with NCPPB 3753 and 2877 across 88.6–91.0% aligned sequence. This provides genome-wide evidence for placement with *X. cannabis*. |
| [Paiva et al. (2024), Tropical Plant Pathology](https://doi.org/10.1007/s40858-024-00655-3) | A survey in Goiás and the Federal District recovered 161 isolates. The authors placed 81 in the *X. cannabis* group and confirmed disease on common bean in a subset. Partial *gyrB* and *rpoD* sequences showed 98.3–100% identity to Nyagatare. |

The Brazilian results extend the evidence for disease on common bean beyond Rwanda. The two percentages in the table measure different things. The Brazilian marker data alone cannot establish a single bean-associated lineage, a shared outbreak or a route of introduction. NCPPB 3660, a Brazilian isolate from 1975 assigned to the Fuscans group in the lablab paper, should be kept separate from the later survey.

### Connecting the records

- The [historical project](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA262934) now uses *Xanthomonas cannabis* pv. *phaseoli*. Its draft is [GCA_000764855.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000764855.1/) ([JRQI00000000](https://www.ncbi.nlm.nih.gov/nuccore/JRQI00000000), [SAMN03092876](https://www.ncbi.nlm.nih.gov/biosample/SAMN03092876)).
- The [newer BioSample SAMN56511377](https://www.ncbi.nlm.nih.gov/biosample/SAMN56511377) explicitly links NCPPB 4594 and Nyagatare. The historical GCA identifies the draft only. The name used here follows the database record, without making a formal nomenclatural proposal.

### Direct comparison of the two local Nyagatare assemblies

| Hybracter output | Longest-contig coverage | Sequence length | Git blob |
|---|---:|---:|---|
| [Nyagatare](PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-Nyagatare/FINAL_OUTPUT/complete/) | 98× | 4,905,847 bp | `aa3a94ad4ce50ee45ff52d0cee8b6d8542906bbc` |
| [Shallow coverage](PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-shallow-coverage/FINAL_OUTPUT/complete/) | 9× | 4,905,848 bp | `218ddc52caeca434a83cf4e63de1e2f82cffe140` |

Both FASTAs contain one chromosome labelled circular. **A single one-base gap accounts for the entire sequence difference.** After removing the FASTA headers and whitespace, the matching prefix and suffix together cover the shorter sequence in the stored orientation. This comparison does not determine which version is correct or provide independent biological replication.

## The four lablab isolates

[Aritua, Harrison, Sapp, Buruchara, Smith & Studholme (2015), Table 1](https://doi.org/10.3389/fmicb.2015.01080) supplies the historical identifiers. The final columns summarise the higher-coverage entries in [assembly_runs.tsv](assembly_runs.tsv). The catalogue reconciles the suffix `_lablab` with the corresponding collection number.

| NCPPB | LMG | Source | Draft WGS | SRA experiment | Coverage | Total bp | Contigs | Circular plasmids reported |
|---|---|---|---|---|---:|---:|---:|---:|
| 556 | 829 | Shambat, Sudan, 1957 | JTJF00000000 | SRX1048889 | 92× | 5,373,122 | 3 | 2 |
| 557 | 830 | Wad-Medani, Sudan, 1957 | JWTE00000000 | SRX1048890 | 79× | 5,413,410 | 5 | 3 |
| 2064 | 8015 | Wad-Medani, Sudan, 1965 | JSEZ00000000 | SRX1048891 | 84× | 5,374,773 | 3 | 2 |
| 1713 | 8013 | Zimbabwe, 1962 | JWTD00000000 | SRX1048892 | 86× | 5,410,602 | 2 | 1 |

The [catalogue](GENOME_CATALOGUE.md) links 556 to [GCA_060952405.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_060952405.1/). The [release correspondence index](ncbi_release_2026-12-13.tsv) records 1713 as SAMN56511364 / JCHROK000000000. Neither link establishes an exact match to a local FASTA. For 557 the five contigs include three reported circular plasmids. The summary alone cannot classify every contig.

## Questions the newer assemblies can address

1. **How much of the original variation survives a matched comparison?** Figure 7B reported 472 variable gene clusters in the four lablab isolates. These same four are available here. Compare their draft and newer gene inventories under consistent annotation and clustering criteria. Separate differences at draft contig ends from differences retained in both versions. Keep the original four-strain denominator.
2. **Did similar assembly lengths conceal structural disagreements?** For 1713 the 8× and 86× runs differ by only 34 bp in total length but have three and two contigs respectively. Account for the extra contig before interpreting the approximately 50 kb contrast between Zimbabwe and Sudan in Figure 1. A single Zimbabwean isolate cannot establish a country effect.
3. **How much of Nyagatare’s apparent uniqueness reflects historical sampling?** Separate the effect of replacing the draft from the effect of adding later *X. cannabis* genomes. A useful summary would distinguish sequence newly resolved by assembly from sequence now represented in other strains. Comparable genome data from the Brazilian collection would be needed to test whether the bean isolates cluster together within the species.

### Supplementary evidence

The [Frontiers article](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2015.01080/full) identifies Table S1 as the historical QUAST summary, Figure S1 as an assembly quality comparison and Tables S2–S7 as comparisons among strain groups. Use Figure 7B for variation *within* the lablab panel. This guide follows the article’s descriptions. The individual supplementary files were not independently checked.
