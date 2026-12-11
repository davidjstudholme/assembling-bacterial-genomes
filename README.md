# Assembling bacterial genomes

This repository brings together bacterial genome assemblies generated across multiple sequencing projects, primarily involving plant-pathogenic bacteria, with a particular emphasis on *Xanthomonas*.

It contains genome sequences, assembly outputs, software logs, provenance information and scripts for cataloguing assemblies, reconciling strain identifiers, comparing alternative assemblies and establishing relationships with publicly deposited genome sequences.

## Current status

Catalogue snapshot: 11 December 2026.

| Metric | Count |
|---|---:|
| Assembly records | 238 |
| Reconciled isolate groups | 177 |
| Isolate groups with a preferred assembly | 166 |
| Manually selected preferred assemblies | 8 |
| Provisional preferred assemblies | 158 |
| Isolate groups requiring further assembly review | 11 |
| Preferred assemblies with sequence-verified current NCBI deposits | 65 |
| NCBI assembly accessions examined | 596 |
| Isolate identifiers awaiting reconciliation review | 0 |

These statistics describe the current catalogue, rather than a formally validated collection of reference genomes.

## Finding a genome assembly

The recommended starting point is [assembly_recommendations.tsv](assembly_recommendations.tsv), which provides one record per reconciled isolate group.

For each isolate, the table records the preferred assembly, where one has been selected, together with the assembly method, available alternative assemblies, supporting evidence and relevant review flags.

Three recommendation statuses are used:

- **manual** — an assembly has been explicitly selected following review of available evidence.
- **provisional** — an assembly has been selected using automated rules, including assembly availability, assembly statistics and evidence from NCBI deposits.
- **review** — available evidence is insufficient to select a preferred assembly confidently.

A preferred assembly is not necessarily a complete or independently quality-validated genome. Users should assess assembly suitability for their intended analyses.

## Catalogue and supporting tables

| File | Description |
|---|---|
| [assembly_recommendations.tsv](assembly_recommendations.tsv) | Preferred assemblies and outstanding review cases |
| [assembly_runs.tsv](assembly_runs.tsv) | Comprehensive inventory of assembly runs and assembly statistics |
| [isolate_reconciliation.tsv](isolate_reconciliation.tsv) | Grouping of assembly records by reconciled isolate identifier |
| [strain_aliases.tsv](strain_aliases.tsv) | Reviewed strain identifiers and alias decisions |
| [assembly_preferences.tsv](assembly_preferences.tsv) | Explicit, manually curated assembly preferences |
| [assembly_exclusions.tsv](assembly_exclusions.tsv) | Invalidated assembly records and reasons for exclusion |
| [assembly_run_notes.tsv](assembly_run_notes.tsv) | Run-level provenance notes and known technical issues |
| [ncbi_assemblies.tsv](ncbi_assemblies.tsv) | Metadata for publicly deposited genome assemblies |
| [ncbi_assembly_matches.tsv](ncbi_assembly_matches.tsv) | Comparisons between local assemblies and NCBI assembly metadata |
| [ncbi_sequence_verification.tsv](ncbi_sequence_verification.tsv) | Sequence-level verification of candidate NCBI matches |
| [coverage_comparisons.tsv](coverage_comparisons.tsv) | Paired comparisons of assemblies generated at contrasting long-read coverages |

## Example: retrieving a preferred assembly

To identify the recommended assembly for NCPPB 4446:

```bash
awk -F '\t' '$1 == "NCPPB_4446" {
    print $7
}' assembly_recommendations.tsv
```

To generate a list of preferred FASTA paths for downstream analysis:

```bash
awk -F '\t' 'NR > 1 &&
    ($4 == "manual" || $4 == "provisional") &&
    $7 != "" {print $7}' assembly_recommendations.tsv
```

These paths are relative to the repository root. Review the associated recommendation evidence and flags before using assemblies in downstream analyses.

## Assembly methods

The repository contains assemblies generated using several approaches, including:

- Short-read assembly using Unicycler and SPAdes.
- Hybrid assembly using Unicycler.
- Long-read and hybrid assembly using Hybracter.

Alternative assemblies of the same isolate are retained where available, providing a record of assembly development and enabling comparisons between assembly strategies.

Software versions, assembly parameters and other workflow details are recorded in project-specific output files and logs where available.

## Relationship to NCBI deposits

Many of the genome sequences represented in this repository have been deposited in GenBank.

Public assembly metadata are retrieved from NCBI and compared with local assembly records using strain identifiers, assembly methods and assembly statistics. Where appropriate, candidate matches are further evaluated by comparing their nucleotide sequences.

An exact metadata match does not necessarily establish sequence identity. Sequence verification results are recorded separately.

NCBI metadata represent a saved snapshot and may not reflect subsequent submissions, accession updates or replacements. The repository does not constitute a comprehensive inventory of all publicly available genomes belonging to the represented species.

## Assembly provenance and known limitations

This repository retains historical assembly records, including some unsuccessful or superseded assembly attempts.

Known invalidated assemblies are explicitly documented in [assembly_exclusions.tsv](assembly_exclusions.tsv). These records must not be used in biological analyses.

Run-level technical issues are documented in [assembly_run_notes.tsv](assembly_run_notes.tsv). In particular, an erroneous expected genome size resulted in excessive long-read downsampling in one Hybracter run.

Comparisons between 16 paired assemblies generated using shallow and corrected long-read coverage are summarised in [coverage_comparisons.tsv](coverage_comparisons.tsv).

For one isolate, NCPPB 4446, additional read-based analysis strongly supports the presence of an approximately 18 kb chromosomal region missing from the shallow-coverage assembly. The supporting analysis is documented [here](coverage_comparisons/NCPPB_4446/README.md).

Assembly completeness, sequence accuracy, contamination, plasmid reconstruction and isolate provenance have not been comprehensively validated for all assemblies.

## Outstanding assembly review

Some isolates have alternative assemblies that differ substantially in sequence content, contiguity or reconstruction of putative plasmids.

Such cases are retained with a `review` recommendation status rather than assigning an unsupported preference.

To list these isolates:

```bash
awk -F '\t' 'NR > 1 && $4 == "review" {
    print $1
}' assembly_recommendations.tsv
```

## Repository organisation

- Project directories contain assembly sequences, logs and associated outputs.
- Root-level TSV files provide searchable, machine-readable catalogues.
- `scripts/` contains scripts for generating and maintaining the catalogues.
- `ncbi_metadata/` contains retrieved NCBI assembly metadata.
- `coverage_comparisons/` contains supporting assembly comparison results.
- `for-submission/` contains material associated with genome submissions.

## Maintaining the catalogue

Detailed instructions for adding assemblies, regenerating catalogues, reviewing strain identifiers, updating NCBI metadata, verifying sequence matches and recording assembly preferences are provided in [CONTRIBUTING.md](CONTRIBUTING.md).

The catalogue is designed to be updated as additional genome assemblies and supporting evidence become available.

## Maintainer

David J. Studholme  
University of Exeter, United Kingdom
