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

## Direct strain-level connections

- PRJNA1129555: see the [33-isolate study manifest](https://github.com/davidjstudholme/ncppb-xanthomonas/blob/main/manifests/study_genomes.tsv) for versioned accessions, BioSamples, read runs and analysis inclusion flags. The companion analysis records a TYGS placement of NCPPB 2632 within Luteibacter; this is not a reviewed taxonomic reassignment in this catalogue.
- PRJNA1280879: NCPPB 2005, 2251, 4379, 4381 and 4395 occur in both repositories. Compare raw-read provenance and sequences before interpreting differences between Trycycler and Hybracter assemblies.
- NCPPB 4800 and 4801: see the species-description repository and [publication associations](isolate_publications.tsv).

## PHRR genome resource

See the [published accession list](https://github.com/davidjstudholme/phrr-bacterial-genome-sequencing/blob/main/02_genome_assemblies/assm_accs.txt) and [published genome reconciliation](PUBLISHED_GENOMES.md). Exact accession overlap with the local submission summary is absent in the current snapshot; alternate versions and strain aliases remain to be assessed.

Machine-readable index: [related_repositories.tsv](related_repositories.tsv).

## Companion landing pages and read evidence

All seven companion repositories now provide landing pages with reciprocal links. The [companion read-run table](companion_read_runs.tsv) records 33 NCPPB study-manifest associations (all assembly accessions and BioSamples agree with saved metadata) and five Trycycler workflow associations. The latter establish the runs used in the alternative workflow, not necessarily the inputs to the corresponding Hybracter run. See the [catalogue](GENOME_CATALOGUE.md) for per-isolate links.
