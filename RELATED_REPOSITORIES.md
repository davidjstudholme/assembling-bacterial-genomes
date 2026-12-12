# Related research repositories

This assembly repository is a catalogue of local assembly workflows and provenance. The following complementary repositories retain project-specific analyses, historical genome resources and alternative assembly workflows. A related project or shared strain identifier does not establish sequence equivalence. BioProject links below identify related local assembly cohorts, not necessarily the projects used in every cited publication.

| Repository | Topic | Related local BioProject | Publication / evidence | Relationship |
|---|---|---|---|---|
| [ncppb-xanthomonas](https://github.com/davidjstudholme/ncppb-xanthomonas) | Taxonomic reassessment of NCPPB Xanthomonas sp. isolates | [PRJNA1129555](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1129555) | [Source](https://github.com/davidjstudholme/ncppb-xanthomonas/blob/main/manifests/study_genomes.tsv) | 33-isolate study manifest; TYGS, ANI and GTDB-Tk analyses |
| [xanthomonas-euvesicatoria-serbia](https://github.com/davidjstudholme/xanthomonas-euvesicatoria-serbia) | Serbian pepper-associated Xanthomonas euvesicatoria | — | [DOI](https://doi.org/10.1099/acmi.0.001138.v1); [Source](https://github.com/davidjstudholme/xanthomonas-euvesicatoria-serbia/blob/main/README.md) | Illumina assembly and comparative genomics; Zenodo 10.5281/zenodo.18230246 |
| [phrr-bacterial-genome-sequencing](https://github.com/davidjstudholme/phrr-bacterial-genome-sequencing) | UK Plant Health Risk Register genome resource | — | [DOI](https://doi.org/10.1099/acmi.0.001085.v3); [Source](https://github.com/davidjstudholme/phrr-bacterial-genome-sequencing/blob/main/02_genome_assemblies/assm_accs.txt) | 17 published assembly accessions; QUAST and ANI |
| [agrobacterium-vacciniicorymbosi](https://github.com/davidjstudholme/agrobacterium-vacciniicorymbosi) | Agrobacterium vacciniicorymbosi species description | [PRJNA1437147](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437147) | [DOI](https://doi.org/10.1038/s41598-025-23123-7); [Source](https://github.com/davidjstudholme/agrobacterium-vacciniicorymbosi/blob/main/README.md) | Related isolate histories NCPPB 4800 and 4801; project accession refers to newer local assemblies |
| [xvm-genome-assembly](https://github.com/davidjstudholme/xvm-genome-assembly) | Alternative assembly workflows for Xanthomonas vasicola pv. musacearum | [PRJNA1280879](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1280879) | [Source](https://github.com/davidjstudholme/xvm-genome-assembly/blob/main/05_trycycler/commands.sh) | Five shared NCPPB identifiers; Trycycler and polishing; sequence equivalence not established |
| [xanthomonas-phaseoli-serbia](https://github.com/davidjstudholme/xanthomonas-phaseoli-serbia) | Serbian Xanthomonas phaseoli assembly workflow | — | [Source](https://github.com/davidjstudholme/xanthomonas-phaseoli-serbia/blob/main/01_unicycler_assemblies/commands.sh) | Unicycler commands; exact isolate overlap not established |
| [xanthomonas-arboricola-serbia](https://github.com/davidjstudholme/xanthomonas-arboricola-serbia) | Serbian Xanthomonas arboricola assembly workflow | — | [Source](https://github.com/davidjstudholme/xanthomonas-arboricola-serbia/blob/main/01_unicycler_assemblies/commands.sh) | Unicycler commands; exact isolate overlap not established |

## Plant-associated pseudomonads

The [NCPPB Pseudomonas census](https://github.com/davidjstudholme/pseudomonas-ncppb-sequencing#bioproject-prjna1437286) links to [NCPPB 3063 and 3693](PRJNA1437286-pseudomonas/) in [PRJNA1437286](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437286). The project notes explain the genus change for NCPPB 3063.

## Direct strain-level connections

- PRJNA1129555: see the [33-isolate study manifest](https://github.com/davidjstudholme/ncppb-xanthomonas/blob/main/manifests/study_genomes.tsv) for versioned accessions, BioSamples, read runs and analysis inclusion flags. The companion analysis records a TYGS placement of NCPPB 2632 within Luteibacter; this is not a reviewed taxonomic reassignment in this catalogue.
- PRJNA1280879: NCPPB 2005, 2251, 4379, 4381 and 4395 occur in both repositories. Compare raw-read provenance and sequences before interpreting differences between Trycycler and Hybracter assemblies.
- NCPPB 4800 and 4801: see the species-description repository and [publication associations](isolate_publications.tsv).

## PHRR genome resource

Use the [Table S2 strain index](https://github.com/davidjstudholme/phrr-bacterial-genome-sequencing/blob/main/02_genome_assemblies/published_records.tsv) for all 17 published strain, assembly, BioProject and BioSample mappings. The [central reconciliation](PUBLISHED_GENOMES.md#2025-plant-health-risk-register-resource) distinguishes publication records from local matches.

Machine-readable index: [related_repositories.tsv](related_repositories.tsv).
