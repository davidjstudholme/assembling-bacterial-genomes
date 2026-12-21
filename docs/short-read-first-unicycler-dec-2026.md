# Short-read-first Unicycler assemblies: NCPPB, Slovenian and Xcc-Murray (December 2026)

## Purpose and priorities

Prepare **Illumina-only** Unicycler assemblies using existing Illumina R1/R2 reads, independently of ONT assembly. The goals are (a) rescue a useful draft when ONT yield is insufficient, and (b) identify potential small plasmids overlooked by ONT-first assembly.

Confirmed from current `FINAL_OUTPUT/hybracter_summary.tsv`:

| Project | Complete Hybracter | Incomplete Hybracter | Priority |
|---|---:|---:|---|
| `ncppb-dec-26` | 23 | 2 | **NCPPB_1106, NCPPB_4353** |
| `si-dec-2026` | 23 | 0 | Short-read plasmid survey across the batch |
| `xcc-murray-dec-26` | 1 | 3 | **HA14_1, HA14_2, LPO1_4** |

**Flag for manual review:** Xcc-Murray `527` is labelled complete but its Hybracter summary reports 10,765,102 bp across two contigs with the longest contig 5,692,979 bp and longest-contig coverage 34. This is unusual for a single Xcc chromosome. Check contamination, mixed material, duplicated chromosome/strain, read support and assembly graph before interpreting it. Do not assume a particular explanation.

Unicycler short-read mode uses `-1` and `-2` without `-l`. Short-read assemblies should not be described as closed chromosomes or automatically assigned plasmid identities.

## Preparation on bio-xanthomonas

From the repository root:

```bash
git pull --ff-only
command -v unicycler
unicycler --version
df -h /data

python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 xcc-murray-dec-26 \
  --reads-root ../project-12388/P0272_261208_12388 \
  --plan short-read-first/assembly_plan.tsv
```

This **only writes a plan** and locates FASTQ files by exact basename. Check `r1_status` and `r2_status`: the script refuses missing or ambiguous matches. If reads live outside the supplied directory, give one or more additional paths to `--reads-root`. Review the plan before proceeding. The script derives priorities from the Hybracter **completion field**, not from explicit ONT coverage cutoffs; separately check original QC for borderline samples.

### Install if needed

Use a dedicated conda environment; avoid reinstalling packages in `hybracter_env`:

```bash
conda create -n unicycler-sr -c conda-forge -c bioconda unicycler python=3.11
conda activate unicycler-sr
unicycler --version
```

Version and actual environment packages should be recorded after installation. Confirm `spades.py`, `bowtie2`, and `samtools` dependencies as needed.

### Run rescue samples first

```bash
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 xcc-murray-dec-26 \
  --reads-root ../project-12388/P0272_261208_12388 \
  --threads 8 --run \
  --plan short-read-first/rescue_run.tsv
```

The tool runs sequentially (one sample at a time). A completed output is `<project>/unicycler-short-reads/<sample>/assembly.fasta`. It will not overwrite existing assemblies or enter a nonempty output directory. Disk space is checked before each sample (default: require 20 GB free). Inspect `unicycler.log` and output integrity. Failed jobs must be investigated individually; do not silently rerun over partial directories.

### Extend to the complete sets for small-plasmid discovery

After evaluating rescue cases, run each project with `--run --include-complete` (or use a fresh trial project). This assembles remaining complete or review-category samples, and skips already completed assemblies. In particular, the Slovenian series has 23 complete ONT/hybrid genomes but is still worth a short-read-first plasmid survey.

## Quality-control and plasmid validation

1. Summarise each Unicycler assembly using `seqkit stats -a` and inspect any short/circular contigs and `assembly.gfa`; compare genome size, fragmentation and contaminants with Hybracter.
2. Look for small potential plasmids in the short-read assembly graph and compare against `hybracter-hybrid/FINAL_OUTPUT/complete/<sample>_plasmid.fasta` or the relevant incomplete summary. A contig's small size or circularity alone does not prove plasmid origin.
3. Validate putative novel plasmid sequence by mapping Illumina pairs (coverage and proper-pair support), checking whether ONT reads support it, and evaluating repeats, chromosomal matches, barcode cross-talk and reference/database homology.
4. Record reproducible sample-level QC, novel plasmid candidates, assembly status and any failures. Maintain a separate short-read-only assembly record and do not substitute it for a complete hybrid assembly without review.
5. For very low ONT yield, evaluate whether a **hybrid** assembly is even appropriate; do not force insufficient long reads through Hybracter and declare completeness.

**Resources:** schedule sequentially with conservative threads until you verify disk pressure and server load. This repository previously approached high disk utilisation during Hybracter runs. Do not commit FASTQ, raw assemblies or full Unicycler intermediate directories by accident. A tracked manifest/summary table and environment metadata are sufficient.

## Next decision

First inspect the planned R1/R2 resolution, and run one NCPPB rescue isolate. Then extend to all five incomplete Hybracter samples and the full small-plasmid survey. Report the **actual** salvage rate and additional validated small plasmids as distinct benefits from Illumina polishing.
