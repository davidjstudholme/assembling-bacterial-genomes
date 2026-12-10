# Bacterial genome sequencing and assembly

A collection of computational workflows, assembly outputs and supporting records for bacterial genome sequencing projects, with a particular emphasis on plant-associated and plant-pathogenic bacteria, including strains from the National Collection of Plant Pathogenic Bacteria (NCPPB).

## About this repository

This repository documents the processing of bacterial sequencing datasets and the generation of genome assemblies for subsequent comparative genomic, phylogenomic and taxonomic analyses.

It is a working research archive spanning multiple sequencing projects, rather than a single software package or an automated pipeline. It preserves command lines, software environments, input manifests, assembly outputs and quality assessment records where available. Some isolates have been assembled more than once, using different data or methods.

The primary aims are to document assembly provenance, enable reproducibility, facilitate access to project-specific resources and connect genome assemblies with downstream research.

## BioProject index

The following directories are named after NCBI BioProject accessions. Links lead to the associated public database records and the computational files retained here.

The labels in the final column are directory-derived project identifiers, not necessarily current taxonomic assignments. The contents of a directory need not represent every isolate registered under its BioProject.

| NCBI BioProject | Repository directory | Project label |
| --- | --- | --- |
| [PRJNA1085284](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1085284) | [PRJNA1085284-xylophilus](PRJNA1085284-xylophilus/) | xylophilus |
| [PRJNA1129555](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1129555) | [PRJNA1129555-Xsp](PRJNA1129555-Xsp/) | Xsp |
| [PRJNA1129907](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1129907) | [PRJNA1129907-ricini](PRJNA1129907-ricini/) | ricini |
| [PRJNA1129911](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1129911) | [PRJNA1129911-cassiae](PRJNA1129911-cassiae/) | cassiae |
| [PRJNA1130007](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1130007) | [PRJNA1130007-ralstonia](PRJNA1130007-ralstonia/) | ralstonia |
| [PRJNA1130015](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1130015) | [PRJNA1130015-rhynchosiae](PRJNA1130015-rhynchosiae/) | rhynchosiae |
| [PRJNA1130018](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1130018) | [PRJNA1130018-cyamopsidis](PRJNA1130018-cyamopsidis/) | cyamopsidis |
| [PRJNA1131443](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1131443) | [PRJNA1131443-bauhiniae](PRJNA1131443-bauhiniae/) | bauhiniae |
| [PRJNA1131447](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1131447) | [PRJNA1131447-betlicola](PRJNA1131447-betlicola/) | betlicola |
| [PRJNA1131453](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1131453) | [PRJNA1131453-cajani](PRJNA1131453-cajani/) | cajani |
| [PRJNA1131458](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1131458) | [PRJNA1131458-khayae](PRJNA1131458-khayae/) | khayae |
| [PRJNA1131460](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1131460) | [PRJNA1131460-maculifoliigardeniae](PRJNA1131460-maculifoliigardeniae/) | maculifoliigardeniae |
| [PRJNA1280879](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1280879) | [PRJNA1280879-musacearum](PRJNA1280879-musacearum/) | musacearum |
| [PRJNA1423221](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1423221) | [PRJNA1423221-pectobacterium](PRJNA1423221-pectobacterium/) | pectobacterium |
| [PRJNA1437147](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437147) | [PRJNA1437147-agrobacterium](PRJNA1437147-agrobacterium/) | agrobacterium |
| [PRJNA1437286](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437286) | [PRJNA1437286-pseudomonas](PRJNA1437286-pseudomonas/) | pseudomonas |
| [PRJNA1437458](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437458) | [PRJNA1437458-xanthomonas](PRJNA1437458-xanthomonas/) | xanthomonas |
| [PRJNA485808](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA485808) | [PRJNA485808-ornamentals](PRJNA485808-ornamentals/) | ornamentals |
| [PRJNA485808](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA485808) | [PRJNA485808-ornamentals-april-2026](PRJNA485808-ornamentals-april-2026/) | ornamentals-april-2026 |
| [PRJNA742925](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA742925) | [PRJNA742925](PRJNA742925/) | See project records |
| [PRJNA988133](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA988133) | [PRJNA988133-Xcc](PRJNA988133-Xcc/) | Xcc |

## Other sequencing batches and working directories

| Directory | Contents |
| --- | --- |
| [Fera_sequencing_August_2024](Fera_sequencing_August_2024/) | Assembly records from the August 2024 Fera sequencing batch, including NCPPB and WHRI isolates. |
| [Fera_sequencing_July_2026](Fera_sequencing_July_2026/) | Files associated with the July 2026 Fera sequencing batch. |
| [Project_12297](Project_12297/) | Sequencing and assembly records, including current and historical Hybracter runs. |
| [X_fragariae_feb_2024](X_fragariae_feb_2024/) | Assembly records for the February 2024 *Xanthomonas fragariae* project, including SPAdes outputs. |
| [for-submission](for-submission/) | Selected assemblies, FASTA preparation records and ENA Webin-CLI submission preparation commands. |

Sequencing batches and BioProject directories may contain overlapping isolates or assembly versions. They should not be interpreted as independent sets of genomes without reconciliation.

## Assembly methodologies

Different projects use different combinations of sequencing technologies and assembly approaches. The commands and environment files within each project are the authoritative record of its workflow.

- **Short-read assembly:** paired-end reads are trimmed where specified (for example, using Trim Galore with a quality threshold of 30) and assembled using Unicycler or SPAdes.
- **Hybrid assembly:** where long and short reads are available, Hybracter is used for long-read-based assembly and polishing. Input CSV files specify sample identifiers, read filenames and expected genome sizes. Some projects also retain alternative short-read assemblies.
- **Quality assessment:** retained assembly summaries, per-contig statistics and QUAST results, where available, document characteristics of the resulting assemblies.
- **Submission preparation:** selected FASTA files and header-formatting commands are retained separately for preparation of sequence database submissions.

```mermaid
flowchart TD
    A["Short reads"] --> B["Short-read processing"]
    B --> C["Short-read assembly: Unicycler / SPAdes"]
    B --> E["Hybrid assembly: Hybracter"]
    D["Long reads"] --> E
    C --> F["Assembly outputs and quality assessment"]
    E --> F
    F --> G["Assembly selection and submission preparation"]
    G --> H["Public sequence databases"]
    H --> I["Comparative genomics and taxonomy"]
```

This is a conceptual overview of the alternative workflows represented in the repository, not a prescribed sequence of commands for all projects.

## Finding reproducibility records

File names and directory structures vary between projects, but common resources include:

| File or directory | Purpose |
| --- | --- |
| `commands.sh` | Recorded commands for read acquisition, assembly and related processing. |
| `hybracter.csv` or project-specific CSV | Hybracter input manifest, including sample identifiers and read filenames. |
| `*_env.yaml` | Exported Conda environment specification. |
| `*_env_packages.txt` | Recorded software package versions. |
| `config.yaml` | Hybracter run configuration. |
| `FINAL_OUTPUT/hybracter_summary.tsv` | Run-level assembly summary, including assembly length, contig count, coverage and circular plasmid counts. |
| `FINAL_OUTPUT/complete/` and `FINAL_OUTPUT/incomplete/` | Hybracter-classified assembly outputs and per-sample statistics. |
| `quast_results/` | QUAST assembly statistics, where retained. |
| `*.unicycler/` and SPAdes output directories | Assembly files, graphs and logs. |

For an example, see the [PRJNA1129555 assembly commands](PRJNA1129555-Xsp/commands.sh), [input manifest](PRJNA1129555-Xsp/PRJNA1129555.csv) and [Hybracter summary](PRJNA1129555-Xsp/hybracter-hybrid/FINAL_OUTPUT/hybracter_summary.tsv).

Hybracter's complete/incomplete classification is a pipeline output, not an independent assertion of finished genome status or an NCBI assembly level. Historical runs and alternative assemblies may coexist with preferred assemblies. A file labelled final is not necessarily the version deposited in a public database.

## Principal software

| Software | Application |
| --- | --- |
| [SRA Toolkit](https://github.com/ncbi/sra-tools) | Acquisition of publicly available sequencing reads |
| [Trim Galore](https://github.com/FelixKrueger/TrimGalore) | Short-read trimming |
| [Unicycler](https://github.com/rrwick/Unicycler) | Bacterial genome assembly |
| [SPAdes](https://github.com/ablab/spades) | Genome assembly |
| [Hybracter](https://github.com/gbouras13/hybracter) | Hybrid bacterial genome assembly and polishing |
| [QUAST](https://github.com/ablab/quast) | Assembly statistics |
| [Conda](https://docs.conda.io/) | Software environment management |
| [ENA Webin-CLI](https://github.com/enasequence/webin-cli) | Sequence database submission preparation |

Consult project-specific environment records for versions and dependencies.

## Data availability and reuse

Use the BioProject links above to locate public sequencing reads, BioSamples and deposited genome assemblies. Some input filenames refer to local sequencing facility files rather than public accession numbers. Raw reads and some large computational intermediates are not retained in this Git repository and may require separate acquisition.

The repository contains ongoing and historical work. Public database accessions, taxonomic assignments and preferred assembly versions should be checked before reuse. The repository does not yet provide a reconciled, isolate-level catalogue of all sequencing datasets and assembly versions.

Review shell commands before running them: they may assume local filesystem paths, installed software, symbolic links and specific input files, and may include cleanup operations. The repository is not intended to be executed as a single pipeline.

## Related research repositories

- [ncppb-xanthomonas](https://github.com/davidjstudholme/ncppb-xanthomonas) — downstream genome-based reassessment of NCPPB strains catalogued as *Xanthomonas* sp., associated with PRJNA1129555.
- [pectobacterium-from-pepper](https://github.com/davidjstudholme/pectobacterium-from-pepper) — comparative genomics of Serbian pepper isolates, associated with PRJNA1423221. The NCPPB isolates in the assembly directory are a separate set from the three pepper isolates described in that article.

Additional project-to-publication links and a reconciled genome catalogue will be incorporated as the documentation develops.

## Citation and contact

When using particular genome datasets, cite the corresponding sequence database records and associated publications, where available. For questions about the assembly workflows or repository contents, contact David J. Studholme or open an [issue](https://github.com/davidjstudholme/assembling-bacterial-genomes/issues).
