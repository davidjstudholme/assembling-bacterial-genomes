# Cleaning up Hybracter ALE alignment files

`cleanup_hybracter_ale_sams.py` is a conservative disk-space recovery utility for Hybracter v0.12.0 hybrid genome assembly runs. It removes redundant SAM alignment files from completed ALE assessment steps without changing the assembly or polishing methodology.

## Background

Hybracter uses BWA alignments and ALE (Assembly Likelihood Evaluation) to assess candidate assemblies. In the inspected v0.12.0 complete-genome rules, SAM files are generated and consumed within individual assessment rules. Subsequent assessments depend on the preceding numerical score, not its SAM file. Despite being declared temporary outputs in Snakemake, these large files were observed to persist on disk. The precise reason for their retention has not been established.

The utility targets only SAM files in `processing/ale_sams/` with corroborating score and ALE report files. It leaves final assemblies, intermediate assemblies, reads, scores, ALE reports and supplementary results untouched. It does not modify Hybracter or its configuration.

## Requirements

- Linux and Python 3.9 or later (standard library only).
- `pgrep` and `lsof` available on `PATH` for deletion mode.
- Read access to the output directory and write access for deletion and audit logging.
- Hybracter v0.12.0 complete-genome ALE directory layout. Other versions have not been validated.

Place the script in the repository's `scripts/` directory. No Python package installation is required.

## Usage

From the root of the `assembling-bacterial-genomes` repository, inspect a run:

```bash
python scripts/cleanup_hybracter_ale_sams.py xcc-slovenia/hybracter-hybrid
```

Alternatively, from the `xcc-slovenia` project directory:

```bash
python ../scripts/cleanup_hybracter_ale_sams.py hybracter-hybrid
```

The positional argument is the Hybracter **output directory**, not the project directory or the `processing` subdirectory. Use `--help` for command-line help.

### Dry-run (default)

The script lists eligible SAM files, their apparent sizes and the total potentially recoverable space. It does not delete files. This mode can be used during an active run, although the results are a snapshot and may change as jobs progress.

### Apply cleanup

**Only use `--apply` when Hybracter, Snakemake and all associated worker processes have stopped. Prevent any restart during cleanup.** For an interrupted run, use Ctrl+C in the workflow's terminal or screen session and allow it to shut down gracefully. Check for remaining processes:

```bash
pgrep -af 'hybracter|snakemake'
```

An empty result is not sufficient to rule out orphaned workers; verify those separately. Then, from the project directory:

```bash
python ../scripts/cleanup_hybracter_ale_sams.py hybracter-hybrid --apply
```

Review the candidates and type `DELETE` at the prompt to proceed. Any other response cancels deletion. Check actual disk usage afterwards:

```bash
df -h .
du -sh hybracter-hybrid/processing/ale_sams
```

Completed historical runs can be cleaned in the same way. The current process guard is deliberately global for the current Unix user: an unrelated Hybracter or Snakemake run may block deletion even if the target project is finished. Do not bypass the guard.

### Resume an interrupted run

Before restarting, perform a Snakemake dry-run using the original workflow, configuration and environment. For the Slovenian project, from its project directory:

```bash
conda activate hybracter_env
WF="$CONDA_PREFIX/lib/python3.11/site-packages/hybracter/workflow"
snakemake -s "$WF/hybrid.smk" \
    --configfile hybracter-hybrid/config.yaml \
    --cores 12 --use-conda --conda-prefix "$WF/conda" \
    --rerun-incomplete --dry-run
```

Adjust the workflow path and options to match the original installation and run. Inspect the planned jobs for unexpected reassessments or errors. If satisfactory, resume using the original command (example):

```bash
hybracter hybrid -i hybracter.csv -o hybracter-hybrid -t 12
```

Do not assume that all intermediate deletions are free of recomputation; checkpoint-dependent jobs may change the DAG after a dry-run.

## Eligibility and safeguards

For sample `10`, the supported filename mappings are:

| SAM filename | Score filename |
| --- | --- |
| `10_chrom_pre_polish_1.sam` | `chrom_pre_polish.score` |
| `10_medaka_rd_1.sam` | `medaka_rd_1.score` |
| `10_medaka_rd_2.sam` | `medaka_rd_2.score` |
| `10_polypolish.sam` | `polypolish.score` |
| `10_pypolca.sam` | `pypolca.score` |

Scores are expected in `processing/ale_scores_complete/10/` and corresponding `.ale` reports in `processing/ale_out_files/10/` (same stage basename as the score).

A candidate must have non-empty regular SAM, score and ALE report files within the processing directory; symlink files are rejected. The score must be finite, match the numerical `# ALE_score:` in the first 100 lines of the ALE report, and have a modification timestamp equal to or newer than the SAM. File fingerprints are checked for changes during validation and again before deletion. Equal timestamps are accepted because identical nanosecond-resolution timestamps were observed for outputs of the same rule.

Deletion mode additionally requires the process check to pass, explicit confirmation and an `lsof` check for each SAM. These checks reduce risk but cannot guarantee that no worker or other user can access the files, nor establish successful Snakemake job completion on their own. The operator must ensure the workflow is fully stopped. The utility is not intended for unattended live cleanup.

An audit file named `ale_cleanup_<UTC timestamp>.jsonl` is created in the Hybracter output directory. It records deletion intent and successful deletion events, with absolute paths, timestamps and byte counts. If interrupted, an intent without a corresponding deletion event requires manual verification. The log is not a backup and deleted files cannot be restored from it.

## Validation: Slovenian Xanthomonas assemblies

On 19 December 2026, a Hybracter v0.12.0 run on `bio-xanthomonas` was investigated after disk usage reached approximately 92%. Manual removal of 25 SAM files for five completed isolates recovered approximately 113 GiB of available filesystem space (70 to 183 GiB). A subsequent Snakemake dry-run did not schedule ALE reassessment for those isolates; four had only final aggregation jobs scheduled.

The utility was then tested against the remaining files:

```text
42 candidates; 200.20 GiB apparent size
No files deleted.
```

This agreed exactly with the preceding shell diagnostic. An attempted `--apply` during an active workflow correctly refused deletion and reported the running Hybracter and Snakemake processes.

As of this validation, actual deletion using the Python utility and subsequent workflow resumption have not yet been demonstrated. The earlier successful manual cleanup is separate evidence. Apparent file sizes are not a guarantee of actual filesystem space recovered.

## Find other runs worth inspecting

From the repository root:

```bash
find . -type d -name ale_sams -exec du -sh {} + | sort -hr
```

Inspect each output directory individually using the default dry-run mode.

## Limitations and future development

- Only the five inspected complete-genome ALE assessment stages are supported; incomplete-genome assessments are not supported.
- Sample identifiers containing underscores are not supported by the current filename parser.
- The process guard does not distinguish independent projects owned by the same Unix user.
- The utility does not clean `.ale` reports, BWA indices or other intermediate files.
- A future upstream improvement could remove SAMs immediately after successful ALE score extraction, with appropriate changes to the workflow's output declarations. Such a change should be tested separately rather than introduced mid-run.

