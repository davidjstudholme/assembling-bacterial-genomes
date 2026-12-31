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

## 26 December 2026: prioritize a controlled small-plasmid discovery survey

**Current decision:** After quantifying net Medaka2→Pypolca differences across 46 completed hybrid genomes, the next useful complementary test is whether **independent Illumina-only Unicycler assembly** reveals small plasmids absent from the Hybracter output. This is a *separate endpoint* from polishing changes and from structural repair of long-read chromosomes.

**Why compare against Hybracter's Plassembler results?** Hybracter already incorporates Plassembler, which deliberately uses an efficient short-read-first Unicycler step on nonchromosomal reads. A naive additional Unicycler-only run therefore might find **nothing new**; that null result would be scientifically useful. To demonstrate incremental plasmid discovery, every candidate must be checked against the full Hybracter chromosome, plasmid FASTA **and Plassembler outputs**, not just Hybracter's chromosome.

**Phased survey**:
1. First inventory all **23 complete NCPPB** Hybracter plasmid FASTAs, per-contig stats and Plassembler output tables; identify known plasmid positives, zeros and ambiguous cases. NCPPB 2436 has a confirmed zero-byte original Hybracter plasmid FASTA (0 reported plasmids), but this is **not proof that plasmids are absent**.
2. Run the existing `scripts/short_read_first_unicycler.py` **in Illumina-only mode** on a **pilot of 4–6 complete isolates**, ideally a mix of Hybracter plasmid-positive and plasmid-negative assemblies and varied read quality. Preserve `assembly.fasta`, `assembly.gfa` and log, not just filtered contigs. Include at least one isolate with an existing known/plausible plasmid as a positive control.
3. Evaluate short circular graph components (initially <=20kb) plus ambiguous short components; do not assume a circular contig is a plasmid, and do not discard candidates merely because ONT coverage is low. Exclude reference chromosome fragments, repeat copies and sequencing contaminants (particularly phiX).
4. For each potential extra molecule, record: sample ID, Unicycler contig ID/length, graph circularity, raw Illumina depth and uniformity, ONT depth, sequence identity/containment versus *full* Hybracter output and Plassembler candidates, any PLSDB/MOB-suite matches, inferred copy number, and validation status (`candidate`, `supported`, `rejected`, `unresolved`).
5. After the pilot, run the **remaining NCPPB complete isolates**, then all **23 complete Slovenian** isolates using the same settings. Track discovery rate with denominator = all evaluable isolates, plus uncertainty / false positive rate. Existing 7 Slovenian rescue isolates and NCPPB_1106 provide short-read-assembly experience but are **not** within the 46 complete-hybrid primary comparison cohort.
6. Quantify **incremental recovery beyond Hybracter Plassembler**; no new plasmids is an informative finding and does not disprove a general plasmid-recovery advantage in other libraries or organisms.

**Resource safeguards:** Prior server has constrained 885GB disk and large Hybracter intermediate files; plan and run few samples at a time (e.g., 8 threads per sample) rather than 46 concurrently. Existing short-read-first planner refuses to overwrite successful assemblies. Keep reads and large assembly intermediates out of Git; commit only methods and compact sample/candidate TSVs.

**Preflight command** to inventory true Hybracter plasmid output without running an assembler:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
for PRJ in ncppb-dec-26 si-dec-2026; do
  D="$PRJ/hybracter-hybrid/FINAL_OUTPUT/complete"
  echo "=== $PRJ: Hybracter final plasmid FASTAs ==="
  find "$D" -maxdepth 1 -type f -name '*_plasmid.fasta' -print0 |
    while IFS= read -r -d '' F; do
      BP=$(awk '!/^>/ {n+=length($0)} END {print n+0}' "$F")
      N=$(grep -c '^>' "$F" || true)
      printf '%s\t%s\t%s\n' "$(basename "$F")" "$N" "$BP"
    done
done
```

**Scientific limitation:** Short-read circularity/coverage and plasmid database matches are evidence, not absolute proof; proper-pair mapping, ONT confirmation when possible and identification of alternative chromosomal homologues are needed before reporting true additional plasmids. For the facility's objective, separate *added plasmid content*, *added nucleotide accuracy* and *structural diagnosis* rather than combining them in one rate.

## 26 December 2026: baseline measured across the full 46-genome cohort

User executed a live, read-only inventory of
`<project>/hybracter-hybrid/FINAL_OUTPUT/complete/*_plasmid.fasta`
for 23 complete NCPPB and 23 complete Slovenian assemblies.
The individual values are now archived as the
[46-isolate Hybracter plasmid baseline](../polishing-analysis/hybracter_plasmid_inventory_46_genomes_2026-12-26.tsv).

| Baseline | NCPPB (n=23) | Slovenia (n=23) | All (n=46) |
|---|---:|---:|---:|
| Samples with nonempty plasmid FASTA | **10** | **4** | **14 (30.4%)** |
| Samples with zero-byte/empty plasmid FASTA | **13** | **19** | **32 (69.6%)** |
| FASTA contigs tagged as plasmid-associated | **38** | **8** | **46** |
| Plasmid-associated FASTA bp | **1,724,531** | **670,262** | **2,394,793** |

These are **Hybracter output counts**, not
independently validated plasmid molecules. E.g.
NCPPB 2388 output consists of **15 contigs
totalling 201,340 bp**; there may be fragmented
or chromosomally homologous material among them.
Do not equate 46 plasmid-associated contigs with
46 biologically distinct plasmids. Conversely,
no plasmid FASTA does not prove a strain lacks plasmids.

**Pilot design: 6 isolates, deliberately contrasting**
- NCPPB_1593: positive (1 contig, 53,982 bp),
  potential simpler positive control.
- NCPPB_631: positive (4 contigs, 55,458 bp),
  a fragmented/plasmid-rich comparator.
- NCPPB_2436: no output, especially well-characterized
  long-read/repeat case; use its **original Hybracter**
  output as the baseline, not the manually curated v2.
- NCPPB_994: no output, uncomplicated low-polishing-change
  comparator.
- Slovenian 18: positive (1 contig, 48,280 bp).
- Slovenian 23: no output, low polishing changes (zero).

**Operational safety:** The existing
`scripts/short_read_first_unicycler.py --run --include-complete`
runs **all eligible complete samples** in the selected
project, not a six-isolate pilot. **Do not use that
command for the pilot unless the script is enhanced
with a sample allowlist.** In the immediate next
step, first make a *read-only plan* and inspect
which samples have resolved read-pair paths
and existing outputs; running Unicycler can
follow individually after validating resources.

```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --reads-root ../project-12388/P0272_261208_12388 \
  --plan short-read-first/plasmid_survey_plan_2026-12-26.tsv
awk -F '\t' 'NR==1 || $2=="NCPPB_1593" || $2=="NCPPB_631" || $2=="NCPPB_2436" || $2=="NCPPB_994" || $2=="18" || $2=="23" {print}' \
  short-read-first/plasmid_survey_plan_2026-12-26.tsv
```

Before interpreting a "new plasmid", compare
the short-read contig against **both** Hybracter's
chromosome and plasmids **and** Plassembler
intermediate outputs. Validate read-pair
support, uniformity, circularity, likely
copy number and exclusion of repeated chromosome
sequences or contamination. A **null result**
is scientifically relevant because Plassembler
already uses Unicycler as part of Hybracter.

## Pilot planning: supplied reads root failed to match any manifest FASTQ filenames (26 Dec 2026)

The user ran the read-only short-read-first planner with:
`--projects ncppb-dec-26 si-dec-2026 --reads-root ../project-12388/P0272_261208_12388`.
It found **48** manifest isolates (25 NCPPB including two rescue; 23 Slovenia) but **0/48 Illumina R1/R2 pairs** with exact filename matches under that root. All six proposed pilot isolates were classified `missing/missing`. **No Unicycler assemblies were started**. This is a read-location/filename-resolution issue, not evidence that read datasets are missing. The planner matches the raw FASTQ names recorded in each project's `hybracter.csv`; Hybracter's `processing/qc/fastp` uses potentially different output basenames such as `NCPPB_2436_1.fastq.gz`.

**Important discrepancy in baseline metadata:** `NCPPB_631_plasmid.fasta` contains **4 sequence records, 55,458 bp**, but `hybracter_summary.tsv` in the pilot plan reports `hybracter_plasmids=0`. It could be counting **circular** plasmids only. Treat the actual nonempty FASTA as the output inventory and inspect the Plassembler/per-contig summaries before declaring these true plasmids. A similar mismatch could occur in other isolates.

Added `--samples` argument to
[`scripts/short_read_first_unicycler.py`](../scripts/short_read_first_unicycler.py)
which filters the plan and any `--run` execution to the **specified exact sample IDs**. This prevents accidentally launching all 46 complete isolates using `--include-complete` in the pilot. Selecting unknown sample IDs raises an error. **Do not run** until a safe read path is verified.

**Next diagnostic step:** locate the original manifest filenames and processed fastp pairs for just the six pilot isolates; use *read-only* shell commands:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
for d in \
  ../project-12388/P0272_261208_12388 \
  ncppb-dec-26/hybracter-hybrid/processing/qc/fastp \
  si-dec-2026/hybracter-hybrid/processing/qc/fastp; do
  echo "=== $d ==="
  if [ -d "$d" ]; then
    find "$d" -maxdepth 1 -type f \
      \( -iname '*1593*' -o -iname '*631*' \
         -o -iname '*2436*' -o -iname '*994*' \
         -o -iname '*Sl_18*' -o -iname '*Sl_23*' \
         -o -iname '18_*.fastq.gz' -o -iname '23_*.fastq.gz' \) \
      -printf '%f\t%s bytes\n' | sort
  else
    echo "NOT FOUND"
  fi
done
echo "=== Original manifest read filenames ==="
grep -E '(NCPPB_1593|NCPPB_631|NCPPB_2436|NCPPB_994)' ncppb-dec-26/hybracter.csv
grep -E '^(18|23),' si-dec-2026/hybracter.csv
```
The original raw files might instead be in a different Sequencing Facility archive (e.g. original `12388` source), and fastp files may already exist in the validated Hybracter run. Do not duplicate FASTQ files or symlink ambiguous sample names into shared directories just to satisfy the planner.

Once the correct read roots are established, plan **only six**:
```bash
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --samples NCPPB_1593 NCPPB_631 NCPPB_2436 NCPPB_994 18 23 \
  --reads-root <verified_read_directory_one> <verified_read_directory_two> \
  --plan short-read-first/plasmid_pilot6.tsv
```
Then verify all six R1/R2 statuses before any execution.

## Six-isolate pilot: existing fastp pairs verified, direct input support added (26 Dec 2026)

User inspected read locations and found all **six** proposed
pilot mates in Hybracter's existing quality-filtered
`processing/qc/fastp` directories:

| Project | Sample | R1 | R2 | Status |
|---|---|---|---|---|
| ncppb-dec-26 | NCPPB_1593 | `NCPPB_1593_1.fastq.gz` | `NCPPB_1593_2.fastq.gz` | both nonempty |
| ncppb-dec-26 | NCPPB_631 | `NCPPB_631_1.fastq.gz` | `NCPPB_631_2.fastq.gz` | both nonempty |
| ncppb-dec-26 | NCPPB_2436 | `NCPPB_2436_1.fastq.gz` | `NCPPB_2436_2.fastq.gz` | both nonempty |
| ncppb-dec-26 | NCPPB_994 | `NCPPB_994_1.fastq.gz` | `NCPPB_994_2.fastq.gz` | both nonempty |
| si-dec-2026 | 18 | `18_1.fastq.gz` | `18_2.fastq.gz` | both nonempty |
| si-dec-2026 | 23 | `23_1.fastq.gz` | `23_2.fastq.gz` | both nonempty |

The provided `../project-12388/P0272_261208_12388`
directory yielded no matching raw manifest FASTQ
basenames. Do **not** interpret original-file
lookup failure as absence of processed reads.

The read-only planning and execution script
[`scripts/short_read_first_unicycler.py`](../scripts/short_read_first_unicycler.py)
now supports an explicit
`--input-source hybracter-fastp`, which constructs
direct paths to the **processed Illumina fastp paired**
files for each project/sample, and records
`input_source` as a distinct plan column.
Default `--input-source original` retains
the original manifest-basename matching behaviour.
The previously added `--samples` filter
continues to restrict the exact six isolates
in both planning and `--run` modes.
No duplicate FASTQs or symlinks are needed.

**Recommended next step: plan only and check validity:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/short_read_first_unicycler.py
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --samples NCPPB_1593 NCPPB_631 NCPPB_2436 NCPPB_994 18 23 \
  --input-source hybracter-fastp \
  --plan short-read-first/plasmid_pilot6_fastp_plan.tsv
```
Then verify **six rows with found/found**
and no existing output conflicts, confirm
`unicycler --version`, `df -h /data`,
and validate input FASTQ gzip integrity
before running the pilot. With an appropriate
dedicated Unicycler environment and successful
preflight, use **the same `--samples` and
`--input-source` options with
`--run --include-complete --threads 8`**
to run *only* these six (sequentially).
Unicycler outputs are kept in new
`<project>/unicycler-short-reads/<sample>` folders.
Do not run all samples unintentionally and do
not mix fastp files with raw FASTQs silently.

**Interpretation caution:** This compares
**Illumina-only assembly of the *same already-
quality-filtered reads*** against the complete
Hybracter output, isolating pipeline/assembly
strategy as the main computational change.
Since Hybracter Plassembler can use short reads
already, true incremental small-plasmid
recovery must be validated against its original
chromosome, plasmid and intermediate results.
No new plasmids have yet been demonstrated.

## Pilot preflight successful: six reads found; Unicycler not on PATH (26 Dec 2026)

User ran the updated sample-filtered planner with
`--projects ncppb-dec-26 si-dec-2026 --samples NCPPB_1593 NCPPB_631 NCPPB_2436 NCPPB_994 18 23 --input-source hybracter-fastp`.
Actual plan:
`short-read-first/plasmid_pilot6_fastp_plan.tsv`.

**Results:** exactly **six planned samples**,
`r1_status=found` and `r2_status=found` for **all six**,
all reported `complete_hybracter`,
`priority=plasmid_survey` and `run_status=not_started`.
No assemblies have been launched.
The original NCPPB and Slovenian data are unchanged.

**Resource check:** `/data` is **885 GB total,
603 GB used, 238 GB available (72% used)**.
This is adequate for a conservative sequential
six-sample pilot, but output and free space should
be monitored; do not start a 46-sample batch.
`command -v unicycler` and
`unicycler --version` returned **nothing**
in `trycycler_env`, so Unicycler is **not on PATH** there.

**Next server step:** check whether a dedicated
Unicycler environment already exists, activate
if available, otherwise create it without
altering `trycycler_env`:
```bash
conda env list | grep -Ei 'unicycler|assembly' || true
# Only if no suitable installation already exists:
conda create -n unicycler-sr -c conda-forge -c bioconda python=3.11 unicycler
conda activate unicycler-sr
command -v unicycler
unicycler --version
```
Check `spades.py`, `bowtie2`, `samtools`,
`gzip -t` for representative reads,
and current `df -h /data`. Then execute:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate unicycler-sr
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --samples NCPPB_1593 NCPPB_631 NCPPB_2436 NCPPB_994 18 23 \
  --input-source hybracter-fastp \
  --plan short-read-first/plasmid_pilot6_fastp_run.tsv \
  --threads 8 --run --include-complete
```
The script executes these **six only**, sequentially,
checks free disk space, and refuses to overwrite
existing nonempty output folders. Each resulting
`<project>/unicycler-short-reads/<sample>`
must retain its `assembly.fasta`, `assembly.gfa`,
and `unicycler.log`.
Review the results before any larger cohort survey.

## 27 December 2026: six-isolate fastp/Unicycler pilot finished successfully

User executed
`scripts/short_read_first_unicycler.py --projects ncppb-dec-26 si-dec-2026 --samples NCPPB_1593 NCPPB_631 NCPPB_2436 NCPPB_994 18 23 --input-source hybracter-fastp --plan short-read-first/plasmid_pilot6_fastp_run.tsv --threads 8 --run --include-complete`
in the independent `unicycler-sr` Conda environment
(**Unicycler v0.5.1**; SPAdes available).
All six runs **completed successfully** in sequence, each with R1/R2 `found/found`, `run_status=assembled`. The plan was written at
`short-read-first/plasmid_pilot6_fastp_run.tsv`.
No failures reported.

| Project | Sample | Pilot result directory | Status |
|---|---|---|---|
| ncppb-dec-26 | NCPPB_1593 | `ncppb-dec-26/unicycler-short-reads/NCPPB_1593/` | assembled |
| ncppb-dec-26 | NCPPB_2436 | `ncppb-dec-26/unicycler-short-reads/NCPPB_2436/` | assembled |
| ncppb-dec-26 | NCPPB_631 | `ncppb-dec-26/unicycler-short-reads/NCPPB_631/` | assembled |
| ncppb-dec-26 | NCPPB_994 | `ncppb-dec-26/unicycler-short-reads/NCPPB_994/` | assembled |
| si-dec-2026 | 18 | `si-dec-2026/unicycler-short-reads/18/` | assembled |
| si-dec-2026 | 23 | `si-dec-2026/unicycler-short-reads/23/` | assembled |

The user supplied the tail of the final Unicycler
run for Slovenian sample 23:
`005_final_clean.gfa` had **one incomplete graph
component**, **228 segments**, **317 links**,
**5,059,756 bp graph length**, N50 **177,830bp**,
longest segment **422,877bp**. Do not confuse
these **graph segment statistics** with
FASTA contig counts/lengths until `seqkit` runs.
No plasmid identification or structural
comparison has yet been carried out.

**Next analysis is screening for independent
small replicons** (<20kb initially), especially
`circular=true` FASTA records or disconnected,
self-looping GFA graph components, followed by
comparison to the original Hybracter
chromosome, plasmid and Plassembler outputs.
Preserve `assembly.fasta`, `assembly.gfa`
and `unicycler.log` for every isolate.
Use read-only inventory first, with six sample
FASTA sequence statistics, FASTA headers,
GFA segment circular flags and a compact
candidate list. A short contig alone is
not proof of a plasmid.

## 27 December 2026: pilot FASTA screen blocked by unrelated Biopython/NumPy import

The user attempted an inline Python `Bio.SeqIO` six-sample
FASTA summary under `unicycler-sr` following successful assembly.
The import failed **before any FASTA processing**:

```
/data/djs217/.local/lib/python3.11/site-packages/Bio/SeqIO/__init__.py
Bio.MissingPythonDependencyError: Please install NumPy if you want to use Bio.Align.
```

This is an **environment dependency issue**:
user-site Biopython was picked up by Python,
but NumPy was unavailable in this environment.
No issue has been demonstrated with any
Unicycler assemblies or their graph/FASTA files;
all six prior runs finished with `run_status=assembled`.

The immediate workaround is a tiny **stdlib-only
FASTA header/length parser**, which avoids
Biopython/NumPy entirely, counts sequence records,
`circular=true` header flags, and 1–20kb
contigs, printing candidate identifiers. Avoid
modifying the known-good `unicycler-sr`
environment just to inspect FASTA metadata.
Record this failure mode so the next reusable
QC script uses standard Python (or `seqkit`)
where possible.

When interpreting candidate circular contigs,
verify they are independent from the entire
Hybracter assembly (chromosome plus Plassembler),
and check Illumina/ONT evidence. No candidates
have yet been characterized.

## 27 December 2026: first six-sample FASTA results — 15,957bp circular NCPPB 994 candidate

The user ran a **standard-library-only FASTA scan** across the
six completed Illumina-only Unicycler v0.5.1
assemblies. All six `assembly.fasta` files were
present. Results, as directly returned from server:

| Project | Sample | Assembly contigs | Assembly total bp | 1–20kb contigs | Circular contigs |
|---|---|---:|---:|---:|---:|
| ncppb-dec-26 | NCPPB_1593 | 45 | 5,023,491 | 9 | 0 |
| ncppb-dec-26 | NCPPB_631 | 139 | 5,058,531 | 39 | 0 |
| ncppb-dec-26 | NCPPB_2436 | 183 | 5,143,741 | 58 | 0 |
| ncppb-dec-26 | **NCPPB_994** | **100** | **5,061,473** | **14** | **1** |
| si-dec-2026 | 18 | 112 | 5,089,349 | 28 | 0 |
| si-dec-2026 | 23 | 124 | 5,055,400 | 30 | 0 |

**Priority plasmid candidate: NCPPB 994 Unicycler contig 39.**
FASTA header exactly:
`>39 length=15957 depth=3.94x circular=true`.
Size **15,957bp**, Unicycler graph-relative
depth **3.94x**, circular path reported.
The original Hybracter plasmid FASTA for
NCPPB 994 contains **zero contigs**, and
Hybracter's original final FASTA has one
chromosome. **This is an interesting candidate
additional plasmid**, NOT YET a verified plasmid.
Note `depth=3.94x` is a *relative Unicycler
assembly graph depth*, not measured absolute
Illumina coverage, and apparent circularity
does not eliminate chromosome repeats or
assembly artefacts.

The 5 other isolates showed no Unicycler
FASTA records labelled `circular=true`.
This does not disprove plasmids in those
strains, including existing Hybracter-positive
controls; plasmids may be unresolved or
embedded in graph paths.

**Next decisive first test for NCPPB 994:**
1. Extract exactly contig 39 from
   `ncppb-dec-26/unicycler-short-reads/NCPPB_994/assembly.fasta`
   as a **separate** immutable candidate FASTA,
   preserving name/description and its SHA256.
2. Align this candidate against **the full original
   Hybracter v1 FASTA**
   `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_994_final.fasta`
   using minimap2 `-x asm5 -c -N 20`; report
   candidate covered fraction and similarity.
   Also inspect any Hybracter Plassembler
   supplementary outputs.
3. Validate circular junction using read
   pairs spanning contig boundary or assembly
   graph edge; map fastp Illumina reads
   to a reference including the chromosomal
   assembly and candidate plasmid jointly
   to assess *unique* depth, evenness and
   copy number; check available ONT read
   mapping, contamination and homologs.
4. If no meaningful chromosome alignment
   and read/junction support is strong, treat
   as **plasmid candidate supported**, then
   confirm identity by plasmid databases/gene
   annotations; do **not** submit as a plasmid
   from a FASTA header alone.

The clear next priority is **candidate validation
rather than adding more short-read-only
assemblies or editing deposited genomes**.
The six pilot outputs and original FASTQs
remain local; only text QC/notes are tracked.

## 27 December 2026: NCPPB 994 circular contig has NO detectable alignment to original Hybracter chromosome

User extracted **Unicycler Illumina-only contig 39** as
`short-read-first/plasmid-candidates/NCPPB_994/unicycler_contig_39_15957bp.fasta`.
FASTA header:
`>39 length=15957 depth=3.94x circular=true`.
Candidate length **15,957 bp**; sequence-only SHA256
**`d6ee7e70e400f7f2b8a16de3ebe9dfe75e4a85a4e36a9e9902996ac3c3901095`**.

User ran minimap2 v2.24-r1122:
```bash
minimap2 -x asm5 -c -N 20 \
  ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_994_final.fasta \
  short-read-first/plasmid-candidates/NCPPB_994/unicycler_contig_39_15957bp.fasta \
  > short-read-first/plasmid-candidates/NCPPB_994/contig39_vs_hybracter.paf
```
**Zero PAF alignments returned.** The target index
comprised **one 5,092,155bp Hybracter chromosome**;
candidate is not detectably present in that
assembly under `asm5` settings. Hybracter's
`NCPPB_994_plasmid.fasta` was already confirmed
empty. This is stronger evidence for a
**previously unassembled 15.96kb circular element**,
but is **not yet enough to call it a plasmid**.
A distant/short homolog below minimap2
sensitivity could exist.

**Immediate validation work, not yet performed:**
1. Inspect Plassembler's own NCPPB_994
   intermediate report/FASTA and the Unicycler
   GFA circular path, to establish whether
   the candidate is *also* absent from any
   upstream Plassembler plasmid candidates.
2. Map NCPPB 994 existing processed Illumina
   mates to a **combined reference**
   (original Hybracter chromosome PLUS
   candidate plasmid contig). Use paired
   BWA-MEM, sorted BAM, per-replicon mapped
   depth and coverage (preferably MAPQ>=20)
   and depth uniformity; confirm no alternative
   chromosomal placement.
3. Independently check circular junction:
   align reads against a **two-copy tandem
   candidate reference**, or a reference
   reoriented away from the Unicycler breakpoint,
   and count paired/split reads spanning the
   original end/start junction. Circularity
   inferred by Unicycler needs corroboration.
4. Check filtered ONT dataset support: reads
   mapping to the 15.96kb candidate, long-read
   spans/circular junction if available; lack
   of ONT support may reflect library size
   biases and should not alone reject a strong
   short-read-supported plasmid.
5. Investigate plasmid-replication/mobility
   markers, related sequences/PLSDB and
   negative controls/barcode contamination.
   Use `candidate`, `supported`,
   `validated`, `rejected`, `unresolved`
   states rather than assuming all circular
   contigs are plasmids.

**Immediate read-only reconnaissance command:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
echo "=== Plassembler NCPPB994 paths ==="
find ncppb-dec-26/hybracter-hybrid -maxdepth 6 \
  -ipath '*plassembler*' -iname '*994*' -print | head -60
echo "=== Unicycler circular path details ==="
grep -nE '(^|[[:space:]])39([[:space:]]|$)|circular' \
  ncppb-dec-26/unicycler-short-reads/NCPPB_994/unicycler.log | tail -30
echo "=== Available aligners and FASTQ inputs ==="
command -v bwa; command -v samtools
ls -lh ncppb-dec-26/hybracter-hybrid/processing/qc/fastp/NCPPB_994_{1,2}.fastq.gz
```
Do not edit an already submitted NCBI assembly
based on the candidate until independent
validation and the original submitter's chosen
release policy are addressed.

## 27 Dec 2026: NCPPB 994 mapping prerequisites and Plassembler directory confirmed

The user inspected the exact NCPPB 994 project and found:
- `ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_994`
- `ncppb-dec-26/hybracter-hybrid/stderr/plassembler_hybrid/NCPPB_994.log`
- `ncppb-dec-26/hybracter-hybrid/supplementary_results/plassembler_individual_summaries/NCPPB_994_plassembler_summary.tsv`
- BWA: `/data/djs217/miniconda3/envs/trycycler_env/bin/bwa`
- Samtools: `/data/djs217/miniconda3/envs/trycycler_env/bin/samtools`
- Filtered Illumina reads present:
  `ncppb-dec-26/hybracter-hybrid/processing/qc/fastp/NCPPB_994_1.fastq.gz` (~386MiB),
  `NCPPB_994_2.fastq.gz` (~402MiB).
- `unicycler.log` contains a generic explanation that completed circular contigs may be reoriented; the excerpt does **not** independently demonstrate the circular junction for the specific 15,957bp contig. `assembly.fasta` header **does** explicitly say `circular=true`.

Next **read-only inspection** (separately from expensive mapping):
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
PL=ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_994
echo '=== Plassembler output inventory ==='
find "$PL" -maxdepth 3 -type f -printf '%P\t%s bytes\n' | sort | head -90
echo '=== Plassembler summary ==='
cat ncppb-dec-26/hybracter-hybrid/supplementary_results/plassembler_individual_summaries/NCPPB_994_plassembler_summary.tsv
echo '=== Plassembler log end ==='
tail -70 ncppb-dec-26/hybracter-hybrid/stderr/plassembler_hybrid/NCPPB_994.log
```

Next independent **Illumina competitive mapping**:
- Create a separate new FASTA with the *original* Hybracter NCPPB994 chromosome and the contig 39 sequence, renamed `NCPPB994_plasmid_candidate_39`. Original sequences must not be modified; validate length/hash.
- Run `bwa index`, `bwa mem -t 8 -M` for paired fastp reads, sorted/indexed BAM in `short-read-first/plasmid-candidates/NCPPB_994/validation/` and save `samtools flagstat`, `samtools coverage` and `samtools depth` for both replicons. Use MAPQ>=20 for a separate unique-read view, noting repeat cross-mapping. Check per-base depth uniformity and structural split alignments.
- Validate original circular breakpoint independently with read pairs or alignments spanning the junction of a two-copy tandem reference or a reoriented candidate; mere BWA mapping of individual Illumina pairs to linear FASTA does not by itself verify circularity.
- Inspect ONT support and possible contamination; absence of an ONT match alone is not disproof in size-biased libraries.

Do **not** call NCPPB994 a verified plasmid or change its NCBI genome submission based on the initial circular flag and absence of alignment alone.

## 27 December 2026: Plassembler internal Unicycler **failed** for NCPPB 994 (not a confirmed negative assay)

The user's Plassembler directory inspection revealed a crucial
reason to avoid treating the Hybracter "no plasmids"
result as a reliable absence test:

`ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_994`
contains:
- `plassembler_plasmids.fasta` **0 bytes**
- `plassembler_plasmids.gfa` **0 bytes**
- `plassembler_summary.tsv` **0 bytes**
- `unicycler_output/001_spades_graph_k027.gfa` through
  `001_spades_graph_k127.gfa`, plus
  `002_depth_filter.gfa`, `003_overlaps_removed.gfa`,
  and `unicycler_output/unicycler.log` (**7,058 bytes**).
- Internal Unicycler stdout/stderr:
  `logs/unicycler_042b1a5c25019791c6c9792fb45a6434bd3462cebe0f1eb0084a87d778860d68.out`
  and `.err`.

Plassembler's run log (19 December 2026):
- Identified a single Flye chromosome, mapped ONT and
  paired Illumina reads and extracted reads not assigned
  to the chromosome.
- Launched
  `unicycler -1 .../short_read_concat_R1.fastq -2 .../short_read_concat_R2.fastq -l .../plasmid_long.fastq -t 12 -o .../unicycler_output`.
- At 12:37:26 reported **"Unicycler has failed. This usually means that you have no plasmids. Checking."**.
- Subsequently **"No plasmids found"** and
  **"Your sample probably has no plasmids"**, but these
  are the pipeline's inference **after a failed internal
  assembler**, not affirmative biological evidence that
  the isolate lacks plasmids.

The independent Illumina-only Unicycler v0.5.1
successfully assembled a **15,957bp circular sequence**
(contig 39; SHA256
`d6ee7e70e400f7f2b8a16de3ebe9dfe75e4a85a4e36a9e9902996ac3c3901095`).
It had **no detectable minimap2 asm5 alignment**
to Hybracter's 5,092,155-bp final chromosome.
This is a strong rationale for deeper validation,
but **not yet a confirmed missed plasmid** or proof
that inadequate ONT reads caused Plassembler failure.

**Highest-priority next action: capture the real
Unicycler failure reason and selected read supply**,
using **read-only** commands:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
PL=ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_994
echo '=== Internal Unicycler stderr ==='
cat "$PL"/logs/unicycler_*.err
echo '=== Internal Unicycler stdout tail ==='
tail -65 "$PL"/logs/unicycler_*.out
echo '=== Internal Unicycler log tail ==='
tail -65 "$PL"/unicycler_output/unicycler.log
echo '=== Selected input FASTQ sizes ==='
for f in "$PL"/short_read_concat_R{1,2}.fastq "$PL"/plasmid_long.fastq; do
  if [ -e "$f" ]; then ls -lh "$f"; else echo "Missing: $f"; fi
done
```

Only once failure mechanics are understood,
move to combined-chromosome/candidate competitive
Illumina mapping (with explicit MAPQ filtering)
and independent circular-junction validation.
Keep the original Hybracter and Plassembler
output unchanged.

## 27 December 2026: Root cause isolated — Plassembler assembled a 15,957-bp short-read segment but failed on its long-read input

User inspected preserved NCPPB 994 Plassembler internal Unicycler stdout/stderr/log.

**Actual final error:**
```
Error: .../processing/plassembler/NCPPB_994/plasmid_long.fastq is not in either FASTA or FASTQ format
```

**Preceding internal Unicycler stage:**
- SPAdes assembly ran through k=127.
- At each selected higher k (53–127), one contig with zero dead ends remained.
- Depth filtering removed **193 contigs / 45,796bp**, leaving a simple graph.
- Unicycler reported **`1 anchor segments (15,957 bp) out of 1 total segments (15,957 bp)`**.
- Only then did the hybrid run fail when attempting to use `plasmid_long.fastq`.
- Plassembler treated the failed Unicycler step as a negative result, printed `No plasmids found`, and wrote empty `plassembler_plasmids.fasta`, `.gfa` and summary files.
- The original input `short_read_concat_R1.fastq`, `short_read_concat_R2.fastq` and `plasmid_long.fastq` are now **missing from the original processing directory** (likely removed as intermediate files; actual reason not yet verified). Do not assert that `plasmid_long.fastq` was definitely empty as opposed to malformed/unavailable at original run time.

**Crucial distinction from previous interpretations:** Plassembler's *short-read* pipeline appears to have reconstructed an **exactly 15,957-bp** sequence, matching the independently recovered circular NCPPB 994 candidate's **length**. We have **not yet established sequence identity**, just matching length. Thus this case may demonstrate an **internal hybrid finishing/input handling failure**, not a complete failure to detect the plasmid sequence using Illumina. Do not claim that independent Unicycler found sequence never assembled internally.

**Immediate decisive check:** extract the surviving 15,957-bp segment sequence from `.../unicycler_output/003_overlaps_removed.gfa` (or `002_depth_filter.gfa`) and compare exact sequence and reverse-complement/circular rotation against candidate
`short-read-first/plasmid-candidates/NCPPB_994/unicycler_contig_39_15957bp.fasta`,
sequence-only SHA256
`d6ee7e70e400f7f2b8a16de3ebe9dfe75e4a85a4e36a9e9902996ac3c3901095`.
For a one-segment GFA `S` line this is straightforward with a standard-library script; verify segment size and whether the GFA sequence uses `*` or actual nucleotides.
If sequences differ, align them with minimap2 and record relationship.
Also check whether the retained GFA has an explicit self-link (`L` record), which would strengthen the circularity interpretation.

**Independent validation remains essential:** map Illumina reads competitively to chromosome + candidate, test uniform coverage and circular junction and assess ONT support and contamination. A pipeline failure, matching short-read segment length and independent Unicycler `circular=true` together make a strong candidate, but do not prove biological plasmid identity.

## 27 December 2026: EXACT sequence identity established between Plassembler GFA and independent NCPPB 994 circular candidate

The user performed a standard-library read-only GFA/FASTA audit comparing:
- `ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_994/unicycler_output/003_overlaps_removed.gfa`;
- `short-read-first/plasmid-candidates/NCPPB_994/unicycler_contig_39_15957bp.fasta` (sequence SHA256 `d6ee7e70e400f7f2b8a16de3ebe9dfe75e4a85a4e36a9e9902996ac3c3901095`).

**Observed results:**
```
Candidate length: 15957
GFA segments: 1
GFA links: 1
Segment: 1
Length: 15957
Exact match: False
Reverse-complement match: False
Circular rotation match: False
Reverse-complement rotation match: True
GFA links:
1    +    1    +    0M
```

Thus the **full 15,957bp sequences are identical under reverse complementation and circular permutation**. This is not merely a length match, approximate alignment, or shared repeat: the complete nucleotide sequence of Plassembler's internal surviving segment matches the independently generated Unicycler circular contig when correctly oriented/re-rotated.

The **GFA self-link** (`L 1 + 1 + 0M`) independently shows a circular graph path in the pre-finishing internal Plassembler Unicycler graph. It does not independently validate the plasmid's physical circular junction via raw read pairs, though this is strong assembly evidence.

Combined with the prior error
`plasmid_long.fastq is not in either FASTA or FASTQ format`,
this means **Hybracter/Plassembler recovered the candidate molecule's sequence during the short-read assembly phase but failed to include it in the final plasmid FASTA because the subsequent hybrid Unicycler step failed**. Do not describe this as a completely undetected sequence in Plassembler or as evidence Illumina-only assembly is intrinsically more accurate than hybrid assembly. It is an example of a **plasmid-reporting / pipeline robustness failure when the ONT plasmid input is absent or malformed**; the cause of the invalid file has not been conclusively determined, because the original intermediate FASTQ is missing.

**Best next step:** Validate NCPPB 994 candidate by competitive Illumina mapping to original Hybracter chromosome **plus** candidate, quantifying its nonzero, uniform, unique coverage and paired-end support of the circular junction; independently inspect ONT read support and possible cross-sample contamination. If these checks support it, annotate plasmid-replication/maintenance features or compare with plasmid sequence databases. Mark `candidate, circular assembly supported, sequence recovered internally by Plassembler, read validation pending`, *not* yet confirmed plasmid. Preserve both original and candidate sequences unchanged.

**Publication/analysis framing:** This case illustrates how an Illumina-only complementary workflow can rescue a putative small plasmid that was *already assembled internally* using Illumina reads but was *not emitted in Hybracter's final output* because the hybrid finishing path rejected the selected ONT FASTQ. Quantify similar failures in the other isolates before generalizing.

## 27 December 2026: NCPPB 994 competitive Illumina mapping strongly supports independent circular element

The user independently mapped NCPPB 994 paired
fastp Illumina reads to a combined FASTA of
the original Hybracter 5,092,155bp chromosome
and Unicycler circular contig 39 (15,957bp),
then ran `samtools quickcheck`, `samtools index`,
and `samtools coverage` both with all reads
and `-q 20` (minimum MAPQ 20).

**Actual measured output:**

| Competitive Illumina coverage | Hybracter chromosome | Circular candidate 39 |
|---|---:|---:|
| Reference length | 5,092,155 bp | **15,957 bp** |
| Numreads (all alignments) | 13,292,209 | **167,063** |
| Covered bases (all reads) | 5,092,155 | **15,957** |
| Reference coverage (all reads) | 100% | **100%** |
| Mean depth (all reads) | 351.158x | **1,402.35x** |
| Mean MAPQ (all reads) | 59.4 | **60.0** |
| Number of MAPQ>=20 mapped reads | 13,161,235 | **167,060** |
| Reference coverage MAPQ>=20 | 99.6816% | **100%** |
| Mean depth MAPQ>=20 | 347.794x | **1,402.34x** |

Candidate-to-chromosome mean-depth ratio
**1402.35/351.158 = approximately 3.994x**.
The candidate's depth persists essentially
unchanged under stringent MAPQ filtering,
making cross-mapping to the chromosome
unlikely to explain the high Illumina coverage.
It is consistent with a small multicopy
circular replicon, but **depth ratio is not
a quantitative estimate of cellular copy
number** without addressing sequencing biases,
and cannot distinguish a genuine isolate
plasmid from sufficiently abundant
contaminating circular DNA.

**Evidence already established:**
- Independent Unicycler assembly:
  `circular=true` 15,957bp sequence.
- Original Hybracter internal Plassembler
  short-read GFA: one 15,957bp segment,
  self-link `1 + -> 1 +` and *exact same
  full sequence after reverse-complement and
  circular permutation*.
- Plassembler's hybrid Unicycler job then
  failed because `plasmid_long.fastq` was
  not valid FASTA/FASTQ, and it emitted
  empty plasmid FASTA.
- No `minimap2 -x asm5` alignment of
  candidate to the original Hybracter chromosome.
- Combined-reference Illumina mapping:
  100% breadth at ~1,402x uniquely mapped depth,
  about 4x chromosomal depth.

**Next:** Independently validate circular
end/start junction with Illumina reads.
One rigorous method is to rotate the circular
candidate by roughly half its length, build
a new combined chromosome+rotated-candidate
reference and remap FASTQ pairs; the original
contig's former end/start junction then lies
in the *interior* of the rotated molecule and
can be crossed by ordinary, correctly oriented
read pairs. Quantify uniquely mapped primary
reads with alignment CIGAR covering the
repositioned junction, proper-pair coverage
and base-quality checks. Confirm sequence
identity of the rotated reference by exact
cyclic permutation; do not modify the original
candidate/Hybracter files.

Thereafter investigate candidate sequence
annotation for recognizable plasmid replication
or maintenance genes, compare to known plasmid
databases, inspect original ONT reads and
cross-isolate contamination. **Still a strongly
supported candidate, not yet fully biologically
validated as an isolate-derived plasmid.**

## 27 December 2026: NCPPB 994 rotated-reference competitive Illumina mapping completed

The user successfully prepared the rotated chromosome+candidate
reference and ran `bwa mem` + `samtools sort`,
index, and `samtools coverage -q 20`
on the full NCPPB 994 processed Illumina pair.

**Rotated reference mapped coverage:**
- Original 5,092,155bp Hybracter chromosome:
  `numreads=13161234`, `covbases=5075943`,
  `coverage=99.6816%`,
  `meandepth=347.794x`, `meanmapq=60`.
- 15,957bp circular candidate, rotated:
  `numreads=166991`, `covbases=15957`,
  `coverage=100%`,
  `meandepth=1402.29x`, `meanmapq=60`.
- Candidate/chromosome high-MAPQ depth ratio
  **~4.03**; coverage remains almost identical
  to original-reference competitive mapping
  (candidate 1402.34x, 100%, MAPQ60).
- The BWA command completed normally, sorted BAM
  and coverage produced. The user has not yet
  supplied a read-by-read junction-spanning
  audit. Rotating alone is **not** proof of
  circular junction support.
- For a 15,957bp candidate with rotation offset
  `15957//2 = 7978` (zero-based),
  the original FASTA end/start junction occurs
  between **rotated 1-based positions
  7,979 and 7,980**.
- Next independent evidence: verify entire rotated
  candidate equals source circular permutation;
  inspect uniquely mapped proper-pair primary
  Illumina reads with alignment CIGAR covering
  **both** positions 7979 and 7980, require
  actual matched bases (`M`/`=`/`X` rather
  than deletion/skip) and ideally base quality
  >=20 at both; report independent template
  names, both strands, and reads 1/2.
  The ~4x depth suggests substantial breakpoint
  support is likely but this must be measured.

No NCBI genome version or plasmid submission
has been modified. Candidate is strongly supported
by whole-sequence assembly concordance,
circular graph topology and high-coverage
Illumina reads; final biological validation and
contamination/plasmid-marker assessment remain.

## 27 December 2026: independently verified NCPPB 994 circular junction from 911 Illumina templates

The user completed the direct junction-spanning
read audit on the **rotated** combined-reference
competitive Illumina BAM:
`short-read-first/plasmid-candidates/NCPPB_994/validation/illumina_rotated.sorted.bam`.

The original 15,957-bp Unicycler contig 39
end-to-start junction was relocated to between
**1-based positions 7,979 and 7,980** of
`NCPPB994_candidate39_rotated`.
The audit required:
- `samtools view -f 2 -F 0x904 -q 20`
  (properly paired, non-unmapped primary alignments,
  MAPQ ≥20);
- actual aligned bases across both adjacent
  reference positions as resolved by CIGAR
  `M/=/X`, not gaps/deletions;
- base qualities **≥20** at both bases.

**Observed output:**
```
Original junction: 7979 / 7980
High-quality junction-spanning reads: 1333
Distinct read-pair templates: 911
Strands: {'forward': 671, 'reverse': 662}
Mates: {'read2': 682, 'read1': 651}
Minimum junction base quality: 24
```

This is **very strong independent paired-end
Illumina evidence for adjacency across the
original circular assembly break**, supported
by 911 read-pair templates, balanced strands
and read mates. Distinct template IDs
are not necessarily independent original DNA
molecules if PCR duplicates are present; the
audit did not explicitly deduplicate reads
or test base-identity against the reference,
so call it high-quality *junction-spanning*
rather than proof of zero mismatches.

The cumulative candidate evidence now includes:
- 15,957bp independent Unicycler
  `circular=true` contig, SHA256
  `d6ee7e70e400f7f2b8a16de3ebe9dfe75e4a85a4e36a9e9902996ac3c3901095`;
- complete 15,957bp reverse-complement
  circular-rotation identity to the surviving
  internal Plassembler short-read GFA, which
  has a circular self-link;
- Plassembler's failed hybrid finish on
  invalid/non-FASTA-FASTQ `plasmid_long.fastq`,
  leaving empty final Hybracter plasmid FASTA;
- no detectable minimap2 `-x asm5`
  alignment to original Hybracter chromosome;
- competitive Illumina mapping:
  100% candidate covered, mean depth ~1,402x,
  MAPQ ~60, approximately 4x chromosomal depth;
- **1,333 unique-placement, high-base-quality
  junction-spanning read alignments across 911
  read-pair templates**, with balanced
  strand/read-mate orientation.

**Current status: strongly supported circular DNA
molecule; compelling *putative plasmid*, but
biological identity/isolate provenance still
to establish.** In particular, possible
contaminating high-copy circular DNA or
cross-sample contamination has not yet been
excluded. The fourfold sequencing depth is
not a direct count of plasmids per bacterial
cell.

**Next priority**: inspect filtered/other
ONT read availability for NCPPB 994,
then map all available ONT reads (if sufficient)
against the chromosome and candidate; look for
candidate-spanning and circular-junction reads,
noting library size selection can bias against
small plasmids. In parallel, annotate candidate
replication, mobilization and maintenance genes,
search for plasmid homologues/contamination,
and survey whether the identical sequence is
present in other isolates in this batch.
Do not edit submitted NCBI assemblies or
claim confirmed plasmid identity without these
provenance checks.

## 27 December 2026: NCPPB 994 filtered ONT read length strongly suggests small-plasmid size-selection bias

User inspected
`ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_994_filt_trim.fastq.gz`:

```
reads: 12,537
bases: 479,982,206
minimum read length: 24,405 bp
average length: 38,285.3 bp
median length: 35,811 bp
maximum read length: 106,706 bp
read N50: 38,074 bp
GC: 64.79%
```

The independent, strongly read-supported circular
candidate is **15,957 bp**. **Every ONT read
retained at this Hybracter stage is longer than
the complete circular candidate**, making
removal of ordinary full-length plasmid-derived
molecules a plausible explanation for an
invalid/empty selected `plasmid_long.fastq`
and loss of candidate from final Plassembler
output. However, length statistics alone do
**not** prove the molecule was present among
original ONT reads and eliminated by filtering;
longer ONT concatemeric/chimeric reads may
also contain plasmid sequence.

The user's search found
`../project-12388/P0272_261208_12388/12_filtlong/12388_NCPPB_994_PBM97466_pass_dtrim_filtlong.fastq.gz`
as another ONT-derived file, but it is
**already Filtlong-processed**. Files
`../project-12388/X0146/01_reads/12388_NCPPB_994_S583_R1_001.fastq.gz`
and `..._R2_001.fastq.gz` are **Illumina
paired-end reads, not original ONT files**.
Do not label either the Filtlong-processed file
or paired-end files as pre-filter ONT data.

**Next priority: find and measure an actual
pre-Filtlong/pre-length-selection ONT FASTQ**,
and (as an independent, more efficient test)
map the existing *filtered* ONT reads to a
combined reference to see whether any
plasmid-derived long/chimeric reads survive.
Start with a read-only inventory:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
find ../project-12388/P0272_261208_12388 \
  -type f \( -iname '*NCPPB_994*.fastq*' -o -iname '*994*fastq*' \) \
  -printf '%p\t%s bytes\n' | sort
seqkit stats -a \
  ../project-12388/P0272_261208_12388/12_filtlong/12388_NCPPB_994_PBM97466_pass_dtrim_filtlong.fastq.gz \
  ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_994_filt_trim.fastq.gz
```
If no true pre-filter read file exists in
the project folder, inspect sequencing
facility's higher-level `pass` and
basecalling directories, but avoid a huge
unbounded recursive crawl across all data
without need. Compare sequences or map
reads, and document length-filter thresholds
in Hybracter/Filtlong logs.

**Scientific provisional conclusion:** the
case demonstrates a potentially consequential
bias of **long-read input preprocessing/
plasmid finishing**, rather than showing
that ONT sequencing intrinsically cannot
sequence this molecule. Both original
Plassembler and independent Unicycler used
Illumina evidence to reconstruct an identical
15,957-bp circular sequence; Plassembler's
hybrid step subsequently failed on unusable
long-read input. Do not conflate this with
nucleotide-polishing benefit.

## 27 December 2026: Crucial ONT upstream read reservoir located for NCPPB 994

The user found an ONT FASTQ from the Sequencing Facility pipeline which is
*already Filtlong-processed* but **upstream of Hybracter's selection**:

`../project-12388/P0272_261208_12388/12_filtlong/12388_NCPPB_994_PBM97466_pass_dtrim_filtlong.fastq.gz`

`seqkit stats -a`:
- **716,744 reads**, **5,883,797,662 bp**, min **500 bp**, median **5,450 bp**,
  mean **8,209.1 bp**, N50 **13,867 bp**, max 162,574 bp, GC 64.71%.
- File on disk ~**4,521,119,175 bytes**.

Contrast the Hybracter input downstream of read selection,
`ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_994_filt_trim.fastq.gz`:
- **12,537 reads**, **479,982,206 bp**, min **24,405 bp**,
  median **35,811 bp**, mean **38,285 bp**, N50 **38,074 bp**,
  max 106,706 bp, GC 64.79%.
- This is **1.75% of upstream read records** and
  **8.16% of upstream bases**.

**Interpretation:** The Hybracter long-read input is strongly biased toward
longer molecules; it is likely a deliberate selected ~90x chromosome
read subset, not necessarily a problematic filter or sequence loss by accident.
The candidate 15,957-bp circular DNA is shorter than **every retained
Hybracter ONT read**, but the earlier Facility Filtlong output contains many
reads within the relevant size range. **Do not claim yet that those shorter
reads originate from the plasmid.**

**Most decisive next test:** align each of these **two** ONT read files
*competitively* with minimap2 map-ont against the existing
`short-read-first/plasmid-candidates/NCPPB_994/validation/combined_reference.fasta`
(original 5,092,155-bp Hybracter chromosome plus the exact 15,957-bp
candidate). Preserve PAF rows **only for candidate mappings**,
count uniquely mapped read IDs, their query lengths and approximate aligned
fractions, using MAPQ>=20 as a more conservative subset.
Retain full context that no significant candidate alignment in the selected
subset versus candidate alignments upstream would support
*read selection as the mechanism* of losing plasmid evidence.
Conversely, if neither ONT set has convincing plasmid matches,
Illumina-only support remains strong but ONT evidence is lacking,
without proving plasmid DNA was never present in the ONT library.

For validation, candidate mappings spanning almost the entire circle can
originate from linearised fragments of plasmid molecules, with an implicit
breakpoint. A plasmid-origin ONT read mapping to just part of the reference
is not by itself a validated molecule; check alignment extent, read
identity, strand, near-circular junction evidence, spurious/chimeric
mappings, ONT read barcode assignment and possible batch contamination.

Use `set -o pipefail`, avoid launching 46-sample analyses,
and preserve the original candidate and all original FASTQ files.

## 27 December 2026: decisive comparison — abundant plasmid-mapping ONT reads upstream, zero after Hybracter read selection

The user mapped two NCPPB 994 ONT FASTQ datasets
with `minimap2 -x map-ont --secondary=no -t 8`
against the **same** chromosome + candidate reference
(`short-read-first/plasmid-candidates/NCPPB_994/validation/combined_reference.fasta`)
and retained only PAF alignments whose target was
`NCPPB994_circular_candidate39`.

| Source ONT file | Input reads | Candidate PAF records | Candidate PAF records MAPQ≥20 |
|---|---:|---:|---:|
| Upstream Facility Filtlong `../project-12388/P0272_261208_12388/12_filtlong/12388_NCPPB_994_PBM97466_pass_dtrim_filtlong.fastq.gz` | **716,744** | **24,556** | **24,524** |
| Downstream selected Hybracter `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_994_filt_trim.fastq.gz` | **12,537** | **0** | **0** |

Plasmid-candidate-only PAF files:
- `short-read-first/plasmid-candidates/NCPPB_994/validation/ont_upstream_filtlong_candidate39.paf`
- `short-read-first/plasmid-candidates/NCPPB_994/validation/ont_hybracter_selected_candidate39.paf`

**Interpretation:** This is **direct empirical evidence** that the upstream ONT dataset contains plentiful reads aligning to the **15,957bp circular NCPPB 994 candidate**, while the later Hybracter-selected ONT read subset contains no detectable candidate alignments under the same minimap2 criteria. Therefore a major part of the ONT plasmid information was lost at (or between) these read preprocessing/selection stages. Combined with the previously established original Plassembler short-read circle and its failed hybrid Unicycler due to invalid `plasmid_long.fastq`, there are two related bottlenecks: selected long reads no longer show plasmid sequence, and hybrid Plassembler failed to emit a circular candidate it had reconstructed from Illumina short reads.

**Nuances:** The upstream file was *already processed by Facility Filtlong*; it is **not raw pre-filter ONT**. We have not yet compared original unfiltered ONT reads, and have not proved that length selection *alone* caused the absence. The upstream and downstream datasets differ in both read size and depth; the selected set was dramatically subsampled. PAF records are **alignments, not necessarily independent molecules or uniquely named reads**; `--secondary=no` still permits supplementary/split mappings. The high-MAPQ count is strong evidence of target specificity but not itself a proof of biological plasmid identity. Distinguish **PCR duplicates**, retained ONT barcodes, and library contamination when needed.

**Next audit:** Use a small standard-library PAF summary of upstream candidate mapping, counting **unique read names**, primary/supplementary tag `tp:A:P/S` if present, query-read length and aligned fraction (`(qe-qs)/qlen`), target-span width, match proportion (`nmatch/alnlen`) and distribution of read lengths (particularly <15,957, 15,957–24,404, ≥24,405bp). The crucial test is whether most candidate-aligning reads are shorter than 24,405bp, the minimum Hybracter-selected ONT read length. Note that length alone cannot fully explain a mixed subsampling strategy.

**Scientific significance:** This is an unusually well-documented example of the **incremental value of Illumina data**: a circular element strongly supported by short reads was present in upstream ONT reads but was lost from downstream long-read selection, while Plassembler failed to report the short-read-derived sequence. The central result concerns assembly workflow and read-selection strategy, **not an intrinsic inability of ONT to sequence small plasmids**. Still confirm plasmid gene markers and isolate provenance before calling it a validated native plasmid.

## 27 December 2026: upstream ONT plasmid matches overwhelmingly shorter than Hybracter selected reads

The user independently summarized the already generated
`ont_upstream_filtlong_candidate39.paf` (MAPQ ≥20),
retaining the strongest PAF alignment by matching bases
for each distinct ONT read name. The resulting counts:

| Measurement | Observed |
|---|---:|
| Distinct high-MAPQ upstream ONT read names with candidate alignment | **16,057** |
| Minimum / median / maximum matching read length | **500 / 7,437 / 27,338 bp** |
| Matching reads shorter than the 15,957bp candidate | **15,773 (98.23%)** |
| Matching reads 15,957–24,404bp long | **282 (1.76%)** |
| Matching reads ≥24,405bp long | **2 (0.01%)** |
| Candidate-matching reads with ≥1kb aligned query | **14,846** |
| With ≥5kb aligned query | **9,307** |
| With ≥10kb aligned query | **4,113** |

These values are **distinct read names**, not the earlier
24,524 high-MAPQ PAF *alignments*. The reported aligned
query span is derived from the best candidate alignment
per read, not the aggregate across split alignments.

**Key numerical inference:** **16,055 / 16,057 = 99.9875%**
of upstream candidate-aligning ONT read names are below
the observed minimum length (**24,405bp**) in
Hybracter's selected `NCPPB_994_filt_trim.fastq.gz`.
The upstream median is **7,437bp** versus the selected
dataset median **35,811bp**. The upstream data clearly
show ONT **did sequence** this candidate extensively;
its loss from the selected long-read input is thus
chiefly a *preprocessing/subsampling* phenomenon, **not
an intrinsic failure of ONT sequencing to capture
small circular DNA**. Exactly two upstream candidate-
matching reads are long enough to meet the observed
selected minimum, and neither was detected in the
downstream mapping. Upstream minimum vs downstream
minimum alone **does not prove** that Hybracter used
an explicit hard 24,405bp length cutoff: the selected
subset is a deliberately depth-limited, high-length
subset and other quality/selection rules may apply.
The two files could also represent slightly different
processing of reads; inspect retained read IDs/selection
logs to confirm direct membership before claiming exact
removed-read counts.

**Combined causal chain:**
1. Short-read Unicycler recovered a 15,957bp candidate
   (`circular=true`); original Plassembler internal GFA
   reconstructs the **exact same circular nucleotide
   sequence** after reverse-complement circular rotation.
2. Candidate is absent from original Hybracter chromosome;
   competitive Illumina reads cover 100% of candidate
   at ~1,402x, and **1,333 Q20+ junction-spanning read
   alignments from 911 templates** independently support
   the circular join.
3. Upstream Filtlong ONT data have **16,057** MAPQ20+
   candidate-matching reads, but Hybracter-selected
   long reads have **zero**. **99.99%** of upstream
   candidate-matching reads fall below the downstream
   observed minimum read length.
4. Plassembler's internally selected `plasmid_long.fastq`
   was invalid/not FASTA/FASTQ; this caused hybrid
   Unicycler to fail after assembling the candidate's
   one-segment circular graph. Plassembler output
   was empty despite a successful short-read
   reconstruction stage.

**Implication for the overarching Illumina study:**
Illumina adds value as a *safety net for plasmid
retention and reporting*, and an independent
Illumina-only assembly can rescue circular elements
lost in a long-read-selected hybrid workflow.
This is a pipeline/selection failure mode, not
proof that Illumina is biologically better at
sequencing such elements. More cases must be tested
before estimating frequency.

**Outstanding verification:** inspect the ONT
selection parameters in Hybracter/Filtlong logs;
quantify selected versus upstream read-ID overlap
and exact length-selection characteristics;
check candidate sequence annotation/replication
genes and homology, potential contaminants, and
possibly cross-isolate Illumina carryover.
Candidate should remain described as **strongly
supported circular DNA / putative plasmid**, not
a definitively native plasmid until provenance
checks are complete.

No NCBI record should be updated based on this
audit alone.

## 27 December 2026: stderr logs empty; Hybracter 4.8Mb manifest provides 100x-depth selection clue

User inspected:
`ncppb-dec-26/hybracter-hybrid/stderr/filtlong/NCPPB_994.log`
and
`.../stderr/porechop/NCPPB_994.log`
and an `rg` of `stderr` and `logs` for
`min_length|min_len|keep_percent|target_bases|genome_size|length_weight|filtlong`,
filtered for `994`. **No matching log text was shown.**
Empty stderr/log matching is inconclusive; the
pipeline might not log its complete command line
in these locations.

The actual NCPPB994 manifest `ncppb-dec-26/hybracter.csv`
uses **genome_size=4,800,000bp**.
Hybracter's selected ONT input totals
**479,982,206bp**, which is almost exactly
**100 × 4,800,000 = 480,000,000bp** (difference
17,794bp, ~0.004%). This is **compelling
numerical evidence for a deliberate target of
approximately 100x nominal ONT depth**, with a
preference for retaining longer/high-quality
reads. It does not by itself identify the
exact command, version/defaults, filtering
order or intentional plasmid-read handling.

**Next check local installed workflow rules**
instead of empty stderr. Read-only command:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate hybracter_env
ROOT=$(python3 -c 'import hybracter, pathlib; print(pathlib.Path(hybracter.__file__).parent)')
echo "Hybracter source: $ROOT"
rg -n -i --glob '*.smk' --glob '*.snakefile' --glob '*.py' \
  'filtlong|target.bases|keep.percent|length.weight|length_weight|100\*|100 \*|coverage|genome_size' \
  "$ROOT/workflow" | head -110
```

**Alternative if workflow rules are unavailable:** Inspect
`ncppb-dec-26/hybracter-hybrid/` run metadata/config/logs
and compare high-MAPQ read-name overlap between
the upstream and selected FASTQs by streaming
only the 12,537 selected read IDs then one
upstream pass; avoid reading all FASTQs into memory.
Potential existence of a fixed 100x limit should
be described as an inference until the workflow
rule is verified.

**Strong user-specific caution:** Do not
advise changing the long-read selection globally
or re-running all 46 samples based on this
single case; first test how to keep a second,
independent short-read plasmid rescue path and
whether any direct ONT evidence is saved under
a broader read-selection policy.

## 27 December 2026: narrow Hybracter source inspection after recursive grep matched embedded Conda files

The user's `grep -RniE` search under the installed
`hybracter/workflow` was dominated by unrelated
`workflow/conda/<hash>/lib/python3.13/...` files
because the search used generic `coverage` and
descended into the tool's embedded environments.
The **useful** matched line was
`hybracter/workflow/hybrid.smk:171`:
```
include: os.path.join("rules", "processing", "coverage.smk")
```

This provides a direct place to inspect workflow
rules without installing ripgrep:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate hybracter_env
ROOT=$(python3 -c 'import hybracter,pathlib; print(pathlib.Path(hybracter.__file__).parent)')
echo "=== Coverage selection rule ==="
sed -n '1,240p' "$ROOT/workflow/rules/processing/coverage.smk"
echo "=== Other processing rules ==="
find "$ROOT/workflow/rules/processing" -maxdepth 1 -type f -print
echo "=== Narrow workflow search (exclude embedded Conda) ==="
grep -RniE --exclude-dir=conda \
  --include='*.smk' --include='*.py' --include='Snakefile' \
  'target.bases|target_bases|filtlong|seqkit|coverage|length.weight|length_weight|genome_size' \
  "$ROOT/workflow/rules" "$ROOT/workflow/hybrid.smk" | head -90
```

No source-code selection rule has yet been verified.
The arithmetic (479,982,206bp selected against
4,800,000bp estimated genome) remains a compelling
~100x target hypothesis, not proof of a particular
implementation. Avoid changing project FASTQs,
installations or pipeline state during this inspection.

## 27 December 2026: user approved expansion to all complete-hybrid genomes during break

The user's explicit intention is to run the **entire remaining Illumina-only Unicycler cohort** inside a detached `screen` session while away. Six independent pilot assemblies are already complete (NCPPB 1593, 631, 2436, 994; Slovenian 18 and 23); two separate NCPPB rescue assemblies (1106 and 4353) were already finished. On the 48-manifest project collection, this implies **40 outstanding complete-genome assemblies**, provided those read pairs are present.

I checked the installed repository script
`scripts/short_read_first_unicycler.py`:
- `--input-source hybracter-fastp` resolves per-sample reads from
  `<project>/hybracter-hybrid/processing/qc/fastp/<sample>_{1,2}.fastq.gz`.
- `--run --include-complete` executes all `plasmid_survey` rows, *sequentially*; defaults to no `--samples` restriction.
- Existing `assembly.fasta` outputs are skipped and nonempty incomplete output directories are not overwritten.
- Disk free space is checked before each sample; choose `--min-free-gb 50` instead of the default 20GB given previous total /data 885GB, available 238GB.
- **Caution:** exceptions from individual Unicycler commands are reported as `run_status=failed_exit_...` and processing continues; the *driver* can nevertheless exit zero. Always inspect per-sample `run_status` in final TSV rather than interpreting `tee` exit status as proof all succeeded.
- `--threads 8` and single-sample processing are suited to ~62GB RAM; don't add concurrent runs.
- Keep processed read-only FASTQs, Hybracter references and original genomes untouched.

**Preflight (no assembly execution):**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate unicycler-sr
mkdir -p short-read-first/logs
python3 scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --input-source hybracter-fastp \
  --plan short-read-first/plasmid_survey_all46_preflight.tsv
```

**Launch in `screen -S unicycler-all`, if available pairs are satisfactory:**
```bash
set -o pipefail
python3 -u scripts/short_read_first_unicycler.py \
  --projects ncppb-dec-26 si-dec-2026 \
  --input-source hybracter-fastp \
  --plan short-read-first/plasmid_survey_all46_results.tsv \
  --threads 8 --min-free-gb 50 --run --include-complete \
  2>&1 | tee short-read-first/logs/plasmid_survey_all46.log
```
Detach with Ctrl-A, D. Monitor elsewhere using
`tail -f short-read-first/logs/plasmid_survey_all46.log`,
`df -h /data`, and `screen -ls`. At completion
inspect TSV for any `failed_exit_*`,
`missing_or_ambiguous_reads`,
`nonempty_output_check_manually`,
`disk_space_below_threshold`,
or `finished_missing_assembly`. The actual
comparison and candidate validation are a
**separate step** after these assemblies finish;
do not automatically upload sequence records
or assign plasmid identity.

**Important new Hybracter workflow finding from user's source grep:** The installed
`workflow/rules/processing/qc.smk` line 41 explicitly runs
`filtlong --target_bases {params.target_bases} --min_mean_q {params.qual} --min_length {params.length} {input.fastq} | pigz ...`.
`workflow/rules/preflight/functions.smk` contains
`getMinBases` and target-depth logic. The nearly
exact 480Mb selected from 4.8Mb expected NCPPB994
genome is therefore directly consistent with a
**hard `--target_bases` selection to ~100x
genome coverage**, together with filtering on
mean Q and a minimum length. The precise
`params.length` and whether this was a distinct
24,405bp cutoff must still be checked: 24,405bp
is the observed minimum retained read length,
not automatically the configured minimum.
No changes to Hybracter workflow are currently
recommended during this survey.

## 27 December 2026: full survey running; NCPPB 4353 circular candidate noticed

The user has launched the **full-cohort Illumina-only Unicycler survey in screen**. While it was running, a manual `grep circul */assembly.fasta` in `ncppb-dec-26/unicycler-short-reads` returned:

```
NCPPB_4353/assembly.fasta:>24 length=40955 depth=1.95x circular=true
NCPPB_994/assembly.fasta:>39 length=15957 depth=3.94x circular=true
```

**Important denominator/provenance distinction:** `NCPPB_4353` was already an **incomplete Hybracter rescue** assembled previously (one of two NCPPB rescue cases), **not one of the 46 complete-hybrid primary cohort assemblies** and not necessarily newly assembled during this screen run. It should be tracked as a secondary discovery / rescue analysis, not included in the **46-genome** discovery fraction. `NCPPB_994` remains the well-supported 15,957bp circular candidate in the primary cohort.

**New candidate:** NCPPB 4353 Unicycler sequence `24`, **40,955bp**, graph-relative depth **1.95x**, header `circular=true`. This is an *assembly-defined circular candidate only*. Whether it is plasmid or chromosome-derived, whether Hybracter/Plassembler contained the sequence, its read coverage, circular junction support and annotation have **not** yet been checked. Do **not** claim a second newly confirmed missed plasmid.

The user's `grep` covered only the NCPPB short-read directory and only samples with `assembly.fasta` currently present; it did not survey Slovenian outputs or incomplete ongoing jobs. **Do not conclude that these are the only two circular elements in all 46** while the full run is ongoing.

**Next read-only action** while the survey runs: examine Hybracter's NCPPB_4353 outputs and compare candidate against its entire final assembly, then extract and validate it. Keep the current full-cohort Unicycler process untouched, do not run a second resource-heavy assembly in parallel. Wait until the cohort run finishes before calculating discovery fractions and doing systematic cross-isolate screening.

## 27 December 2026: interim whole-project circular-contig grep while full survey runs

User executed a read-only `grep -H 'circular=true'` over
`ncppb-dec-26/unicycler-short-reads/*/assembly.fasta` and
`si-dec-2026/unicycler-short-reads/*/assembly.fasta` while
the **46-genome Unicycler batch was still executing**.

Results available at that moment:
- NCPPB_4353 contig `24`, 40,955bp, Unicycler relative depth 1.95x, `circular=true`; *previous short-read rescue*, outside 46-complete-hybrid cohort; not yet independently validated.
- NCPPB_994 contig `39`, 15,957bp, relative depth 3.94x, `circular=true`; **primary cohort**; substantial separate Illumina/ONT mapping and circular-junction support already recorded; plasmid identity/isolate provenance still to be checked.
- Slovenian project: **none found among the assembly FASTAs existing at the time of grep**; this is an *interim* result, not a completed-cohort absence claim.

User expects fewer missed small plasmids among Slovenian
`X. campestris` isolates than in diverse NCPPB
`Xanthomonas` strains. Treat this as a **prior
hypothesis**, not an established result. The
cohort difference in taxonomic diversity may be
relevant but cannot alone establish a difference
in plasmid recovery.

**After completion**, examine *all* assembly
FASTAs/GFAs, not only `circular=true`:
noncircular small contigs, graph components,
candidate-to-chromosome alignments, Hybracter
Plassembler internal outputs, high-MAPQ short-read
coverage, ONT read-selection effects and
plasmid-associated genes. Distinguish
(a) pre-existing Hybracter plasmids,
(b) new candidates absent from final output,
(c) internally assembled but not reported
candidates, (d) unresolved/rejected loci.
Denominators must exclude incomplete rescue
samples NCPPB_1106 and NCPPB_4353 from the
46 complete-hybrid main cohort.

## Longer-term roadmap: retrospective plasmid-recovery audit across historical sequencing projects (27 December 2026)

The user proposes a broader systematic scan for plasmids missed in **historical bacterial genome sequencing projects**, motivated by the NCPPB 994 result. This is a **future programme**, not permission to rerun all projects now. Keep current 46-complete-hybrid cohort and 2 rescue strains as the **first methodological pilot**, with sample- and pipeline-specific failure diagnosis.

**Prioritization and study design:**
1. Construct a **cross-project inventory** of isolate/strain identifiers, project/repository, taxonomic assignment, ONT/Illumina data availability and read preprocessing paths, sequencing platform/library protocol, assembly version/deposition, plasmid FASTA/GFA, circularity and any known Plassembler failure codes. Avoid duplicating analyses where existing short-read assemblies or plasmid screens already exist.
2. Prioritize isolates with **paired Illumina reads and ONT long-read-first/hybrid assembly**, particularly **Hybracter plasmid-negative outputs**, failures of internal Plassembler or comparable plasmid assemblers, and high-coverage long-read selections likely to underrepresent small circular molecules. Include **plasmid-positive controls** and diverse projects to reduce ascertainment bias.
3. Perform resource-managed **Illumina-only Unicycler** or reuse existing short-read-first assemblies. Keep candidate details (size, copy-number proxy, coverage, graph topology), cross-match each against the **full** original assembly and plasmid assembler intermediates. Validate with competitive read mapping, read-pair support for circular junction, upstream vs selected ONT evidence, plasmid-associated marker genes, and searches for identical sequence across samples (contamination control).
4. Maintain a **candidate registry** with statuses `not_screened / candidate / junction_supported / plasmid_supported / rejected / unresolved`; an isolate with no candidate or no usable data must not be counted as a verified plasmid-negative sample.
5. Report recovery by **pipeline generation, library-preparation type and taxonomic group**, with confidence intervals when sufficient data; keep independent biological replicates and submitter metadata. Distinguish new sequences never assembled from **internally reconstructed but unreported** plasmids, as for NCPPB 994.
6. Preserve historical accession provenance and submitter decisions; **do not replace released NCBI assemblies automatically**. Review candidate and timing of versioned updates on a strain-by-strain basis.

**When to start:** First finish and validate the December 2026 46-genome plasmid survey, develop robust batch candidate-screening and status TSV scripts, then establish the cross-project inventory. A retrospective project scan will be especially valuable for comparing ONT-only/ONT-first hybrid and Illumina-first assembly styles. Avoid broad reassembly until the pilot reveals false-positive and resource cost rates.

**Persistent handover for the future historical audit:** [Retrospective plasmid-recovery audit — roadmap and handover](../polishing-analysis/RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md). This records the NCPPB 994 case, the 46-genome denominator, validation criteria and next steps once the current run finishes.


## Historical Unicycler circular-contig reconnaissance (27 December 2026)

A preliminary scan of historical `*unicycler*/assembly.fasta` files found **43 circular-labelled FASTA records across 16 isolates and eight project directories**. The records include both filtered and unfiltered assembly outputs, so this is not a count of unique replicons or plasmids. A 5.17-Mb circular-labelled NCPPB_2063 sequence is chromosome-scale; small high-depth records in NCPPB_2997/2998 and multiple candidate replicons in NCPPB_3204, NCPPB_536 and NCPPB_646 deserve sequence-level review. See the [dated inventory and priorities](../polishing-analysis/HISTORICAL_CIRCULAR_CONTIG_SCREEN_2026-12-27.md) and [retrospective audit handover](../polishing-analysis/RETROSPECTIVE_PLASMID_AUDIT_HANDOVER.md).

## 30 December 2026: full Illumina-only Unicycler 48-sample batch has apparently finished

User shared the end of the full-batch
`scripts/short_read_first_unicycler.py` output,
ending in:

```
Counts: 48 total, 2 rescue candidates, 48 matched read pairs.
Input source: hybracter-fastp (hybracter-fastp inputs are cleaned Illumina reads)
```

The shown rows include completed `assembled` and
previously completed `already_assembled`
samples in both `ncppb-dec-26` and
`si-dec-2026`. **Before asserting all 48
successful**, audit the entire generated TSV:
`short-read-first/plasmid_survey_all46_results.tsv`.
The command-line driver can continue after a
per-isolate Unicycler failure, and a zero exit
status is not equivalent to all-success.

The **primary population** consists of
**46 complete-hybrid genomes (23 NCPPB,
23 Slovenian)**. The additional **two NCPPB
rescue isolates (NCPPB_1106, NCPPB_4353)**
are a *separate stratum*.

A reusable read-only standard-library script has
been committed:
`scripts/inventory_unicycler_plasmid_candidates.py`.
It reads the final full-batch plan, checks
every `assembly.fasta`, and writes:
- per-sample TSV: assembly count/bp, count of
  circular and small contigs, main-vs-rescue
  cohort, run status and missing-file errors;
- per-candidate TSV: original contig header,
  sequence length, circular label,
  relative Unicycler graph depth, uppercase
  sequence SHA256, original path and category.

Use it with:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate unicycler-sr
python3 -m py_compile scripts/inventory_unicycler_plasmid_candidates.py
python3 scripts/inventory_unicycler_plasmid_candidates.py \
  --plan short-read-first/plasmid_survey_all46_results.tsv \
  --output-prefix short-read-first/plasmid_survey_all46_inventory \
  --small-max 200000
```

**Interpretation safeguards:** circularity is
an Unicycler FASTA-header annotation, not proof
of extrachromosomal identity. The 200kb
screening threshold is inclusive and is a
candidate-recall choice, not a strict plasmid
size criterion. The completed pilot's
NCPPB_994 (15,957bp) and rescue NCPPB_4353
(40,955bp) should appear. Scan smaller
noncircular contigs and GFA components
subsequently. Compare sequences to *all*
Hybracter replicons and original Plassembler
intermediates before claiming novel missed
plasmids; case-by-case validate read depth,
circular junctions and biological provenance.

Do not change the existing submitted
NCBI assembly versions automatically.

## 30 December 2026: COMPLETE 48/48 Unicycler inventory results

User successfully ran `scripts/inventory_unicycler_plasmid_candidates.py` on the full-batch manifest `short-read-first/plasmid_survey_all46_results.tsv`. **All 48 FASTAs exist and passed parser checks**. Reported run statuses: **40 `assembled`, 8 `already_assembled`, zero missing or invalid FASTAs**. The 48 comprise **46 primary complete-Hybracter genomes** plus the **2 NCPPB short-read rescue isolates 1106 and 4353**. All 48 had matched pairs of cleaned Illumina reads.

**Circular-labelled Unicycler contigs:** primary cohort **2/46 genomes, 2 contigs**, specifically **NCPPB_4273** and **NCPPB_994**, both in the NCPPB project. Rescue stratum **1/2 genomes, 1 contig**, specifically **NCPPB_4353**. No circular-labelled Unicycler contigs were reported for the **23 Slovenian primary-cohort genomes**. This is a *screen result*, not proof that the other isolates lack plasmids. Circularity under Unicycler is not a plasmid annotation.

The script enumerated **8,247** contigs meeting *either* `circular=true` *or* size **≤200 kb**. Most are ordinary short-read chromosome fragments and must be **triaged** by assembly differences/graph topology/read evidence, not sent through expensive per-contig validation.

**Important known baseline:** earlier Hybracter plasmid inventory shows `NCPPB_4273_plasmid.fasta` contains **one 52,771-bp contig**. Determine whether the newly identified NCPPB_4273 circular Unicycler contig matches that already-reported replicon, rather than assuming it is a newly missed plasmid. NCPPB_994 remains the primary confirmed *assembly-output omission* with strong but not yet complete biological identification. NCPPB_4353, a 40,955-bp circular-labelled rescue contig, must **not** inflate the primary 46-genome candidate frequency.

**Next actions:** (1) inspect exact NCPPB_4273 and NCPPB_994 contig lengths/depth/hashes from `short-read-first/plasmid_survey_all46_inventory_candidates.tsv`; (2) align each to *full* Hybracter output, not chromosome alone, with `minimap2 -x asm5`; (3) establish evidence levels: already reported, internally reconstructed but not emitted, new unresolved; (4) prioritize noncircular contigs by unique sequence absent from final Hybracter assembly, anomalous depth, graph independence and plasmid genes. Preserve NCBI submission originals unchanged.

**Output paths:**
- `short-read-first/plasmid_survey_all46_inventory_samples.tsv`
- `short-read-first/plasmid_survey_all46_inventory_candidates.tsv`
Both files were created locally on the server, not automatically committed to GitHub.

## 30 December 2026: NCPPB 4273 comparison narrowed to exact plasmid-size match

The user checked the full-cohort candidate inventory: **NCPPB_4273 Unicycler contig 21**, `length=52771`, `depth=1.26x`, `circular=true`, uppercase-sequence SHA256 `2ec6101c0392885959555ca2fc5c223440c13994f143104f5d030cea3ad7e3ab`. The Hybracter final plasmid FASTA `ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_4273_plasmid.fasta` contains **one 52,771-bp sequence**, GC ~54.3%. Exact length agreement strongly suggests an already-reported plasmid; *sequence identity has not yet been tested*. The next check is full-length circular-rotation and reverse-complement identity; if neither is exact, align sequences and quantify differences before concluding. The primary-cohort fraction of *missed* circular elements is **not** 2/46 without this comparison; NCPPB_994 remains the independently established output omission.

## 30 December 2026: NCPPB 4273 circular plasmid — exact nucleotide identity verified

The user performed a direct standard-library FASTA comparison of **Unicycler contig 21** and the **Hybracter-reported plasmid00001** for NCPPB 4273.

```
Unicycler: 21 length=52771 depth=1.26x circular=true
Hybracter: plasmid00001 length=52771 plasmid_copy_number_short=1.27x plasmid_copy_number_long=5.32x circular=true
Both lengths: 52771 52771
Exact match: True
Forward circular rotation: True
Reverse-complement circular rotation: False
Unicycler SHA256: 2ec6101c0392885959555ca2fc5c223440c13994f143104f5d030cea3ad7e3ab
Hybracter SHA256: 2ec6101c0392885959555ca2fc5c223440c13994f143104f5d030cea3ad7e3ab
```

**Final classification for NCPPB 4273: plasmid recovered by both workflows, exactly identical as written (no rotation or reverse complementation required)**. It is **NOT** a missed-plasmid case. Its relative Unicycler graph depth (1.26x) agrees very closely with Hybracter's reported *short-read* copy-number estimate (1.27x); the separate *long-read* estimate is 5.32x and should not be overinterpreted without examining mapping/selection bias.

**Revised 46-primary-genome circular screen:** exactly two isolates have `circular=true` Unicycler contigs: NCPPB 4273 (known plasmid, exact match) and NCPPB 994 (a strongly read-supported **output omission**, still a putative plasmid pending identity/provenance). Rescue NCPPB 4353 (40,955bp) is separate from the denominator. No Slovenian primary isolate produced a circular-labelled Unicycler contig. **Do not report 1/46 as the total missed-plasmid frequency** until small **noncircular** contigs and graph components have been screened.

**Next priority:** systematically triage the 8,247 contigs smaller than 200kb or circular, first by sequence overlap with all Hybracter assembled replicons, structural/copy-number evidence, and gene content. Avoid 8,247 individual manual validations.

## 30 December 2026: systematic noncircular plasmid-candidate triage — alignment first, interpretation later

After verifying **NCPPB 4273's 52,771-bp circular contig is an exact nucleotide match to Hybracter's reported plasmid**, the next step is to reduce the **8,247 circular-or-≤200kb Unicycler records** to sequences with substantial lack of representation in the full Hybracter final genome.

Committed `scripts/compare_unicycler_vs_hybracter_candidates.py`, a reusable **read-only assembly-comparison script** (Python stdlib + minimap2) which:
- Reads the finished run plan and candidate inventory created earlier.
- Includes the **46 primary complete-Hybracter** samples by default, keeping rescue cases separate unless explicitly requested.
- For each isolate, uses `minimap2 -x asm5 --secondary=no` against the **full original Hybracter final assembly**, including known plasmids, with **all Unicycler contigs** as query to assess their alignment coverage.
- Writes per-sample PAF files in `short-read-first/plasmid_survey_hybracter_paf/` using atomic temporary files. Existing PAFs are reused and original genome assemblies/FASTQs remain unchanged.
- Calculates **union of aligned query-coordinate spans**, rather than naive sum of potentially overlapping PAF alignments.
- Produces one TSV of per-candidate covered/uncovered base counts, coverage fraction, graph-relative depth, circularity, SHA256 and a *screen* flag. The initial screen selects **contigs ≥1kb with ≥500bp unaligned and ≤90% aligned query span**, ranking circular cases first. These are deliberately broad *triage thresholds*, not evidence of a biological replicon.
- Refuses to produce a misleadingly complete cohort TSV if any sample fails; preserves completed PAFs for safe retry.

**Recommended preflight and full run:**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 -m py_compile scripts/compare_unicycler_vs_hybracter_candidates.py
python3 scripts/compare_unicycler_vs_hybracter_candidates.py --preview-only
python3 scripts/compare_unicycler_vs_hybracter_candidates.py --threads 8
```

**Key safeguards:** PAF missing/unaligned sequence may reflect short query fragments, reference divergence, mapping thresholds or repeat copies, and does **not** prove a plasmid or a real novel locus. A circular candidate absent from the final reference still requires read-level and provenance validation. NCPPB994 is the positive omitted-output case; NCPPB4273 is the positive *already present* comparison control. For later analysis of the NCPPB4353 rescue, use `--include-rescues` with a new output file/path and account for incomplete Hybracter targets, rather than misclassifying a rescue as a complete-Hybracter genome. Do not replace NCBI genomes.

## 30 December 2026: 46-genome Unicycler-vs-Hybracter assembly alignment completed

User ran `scripts/compare_unicycler_vs_hybracter_candidates.py --preview-only` (46/46 input files available), then `--threads 8`. All **46 primary complete-Hybracter genomes** were compared; **7,364** Unicycler circular-or-≤200kb contigs evaluated. Flag counts: **7,357** not shortlisted, **1** circular with Hybracter match (NCPPB 4273, independently established exact nucleotide identity), **1** absent circular (NCPPB 994), **5** potentially unrepresented noncircular contigs. **Six** candidate contigs in **four** isolates met the broad screen thresholds.

| Isolate | Unicycler contig | bp | Unaligned query bp | Aligned fraction | Relative graph depth | Circular |
|---|---:|---:|---:|---:|---:|---|
| NCPPB 994 | 39 | 15,957 | 15,957 | 0 | 3.94x | yes |
| **NCPPB 2371** | **22** | **93,964** | **93,964** | **0** | **0.93x** | no |
| **NCPPB 2371** | **28** | **37,474** | **37,474** | **0** | **0.93x** | no |
| **NCPPB 2371** | **53** | **4,747** | **4,747** | **0** | **0.98x** | no |
| NCPPB 3374 | 41 | 5,401 | 679 | 0.874283 | 0.32x | no |
| NCPPB 631 | 57 | 2,507 | 644 | 0.743119 | 2.40x | no |

The three NCPPB 2371 contigs together total **136,185bp**, have normal (~0.93–0.98x) relative short-read depth, and have **no minimap2 `asm5` alignments**, but this is a *screen*, not evidence of three missing plasmids. Its existing Hybracter final assembly contains multiple replicons (two plasmid FASTA records, total ~337,690bp); full assembly was already used as reference by the script. Important alternatives: isolate mix-up, contamination, plasmid divergence, graph/assembly artefact or substantive missing bacterial sequence. Investigate the exact Unicycler contig headers, graph neighborhoods, base composition, paired-read evidence, and potentially broader `asm10` or `map-ont` sensitivity before assigning a plasmid label.

The NCPPB 3374 and 631 differences are small *partial query-span gaps* and may reflect alignment edges or divergence; lower priority until NCPPB 2371 is understood. The script's output `short-read-first/plasmid_survey_all46_hybracter_comparison.tsv` and 46 PAFs remain **on the user's server** and are not automatically tracked in GitHub. There are **no flagged Slovenian** primary-cohort contigs under this threshold, but that is not proof all Slovenian plasmid sequences are represented.

**Immediate next step:** run a read-only targeted summary of NCPPB 2371's three contigs (header, GC%, sequence hashes), Hybracter final replicons (length, GC) and coverage information, followed by targeted reference and raw-read checks. Preserve original assemblies and avoid updates to NCBI until validated.

## 30 December 2026: NCPPB 2371 three unmatched Unicycler contigs resemble resident Xanthomonas sequence in GC/depth

User inspected `ncppb-dec-26/unicycler-short-reads/NCPPB_2371/assembly.fasta` and the complete hybrid `NCPPB_2371_final.fasta`, finding:

| Sequence | Length bp | GC% | Relative Unicycler short-read depth / Hybracter copy |
|---|---:|---:|---|
| Unicycler 22 | 93,964 | **64.46** | 0.93x |
| Unicycler 28 | 37,474 | **65.36** | 0.93x |
| Unicycler 53 | 4,747 | **64.46** | 0.98x |
| Hybracter chromosome00001 | 4,828,826 | **64.93** | — |
| Hybracter plasmid00001 | 285,923 | **64.32** | short-read copy=0.9x, long-read copy=0.89x |
| Hybracter plasmid00002 | 51,767 | **61.21** | short-read copy=1.27x, long-read copy=8.07x, circular |

The three unaligned short-read contigs have bacterial-like 64–65% GC and approximately unit relative depth, **similar to chromosome and existing large plasmid00001**, though GC/depth alone are non-diagnostic. Their approximately equal depth suggests possible common single-copy component; not proven, and they lack `circular=true`.

**Next step:** more sensitive alignment (e.g. `minimap2 -x asm20`, then if needed `blastn` if installed) against the *full* Hybracter assembly. Inspect any mapping in detail. If still no homology, competitively map raw/fastp Illumina reads to Hybracter full assembly plus the three queries and quantify uniform coverage and MAPQ; inspect GFA connectivity and compare to close references. Existing Hybracter plasmid00001 is 285,923bp with similar GC/copy estimate, so test whether the three contigs relate to plasmid structural alternatives or paralogues; avoid prematurely declaring three new plasmids.

Safety: no original submitted assembly replacement. Keep new comparison files distinct and versioned.

## 30 December 2026: NCPPB 2371 candidate contigs have NO minimap2 asm20 match

User successfully extracted exact-length Unicycler contigs **22 (93,964bp), 28 (37,474bp), 53 (4,747bp)** into
`short-read-first/plasmid-candidates/NCPPB_2371/unicycler_contigs_22_28_53.fasta` (136,185bp total). Running
```
minimap2 -x asm20 -c --secondary=no -t 4 \
 ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2371_final.fasta \
 short-read-first/plasmid-candidates/NCPPB_2371/unicycler_contigs_22_28_53.fasta \
 > short-read-first/plasmid-candidates/NCPPB_2371/three_contigs_vs_hybracter_asm20.paf
```
mapped three query sequences but produced **0 PAF alignments**; this reproduces the earlier negative `asm5` comparison with a more permissive preset. The reference includes all three final Hybracter replicons (chromosome 4,828,826bp; plasmid00001 285,923bp; plasmid00002 51,767bp). Thus the three sequences have **no detected asm20-level homology to the full published-candidate assembly**. Do not conclude absolute novelty or plasmid status from aligner absence alone.

**Immediate next action:** Build a new combined reference by appending the three candidate contigs under unique names to the complete Hybracter final FASTA and map the **same NCPPB 2371 fastp Illumina reads** competitively with BWA-MEM (paired reads). Report coverage/breadth at MAPQ≥20 for each candidate versus the chromosome and both known plasmids. For each candidate examine uniformity of per-base depth, uniquely placed reads, strand/mate balance, and coverage relative to the host chromosome. Also inspect ONT upstream/selected evidence and possible sample contamination if high-depth evidence persists. Do not modify the originals or submit to NCBI prematurely.

## 30 December 2026: NCPPB 2371 competitively mapped Illumina reads decisively support three unmatched contigs

User successfully constructed a six-sequence reference in
`short-read-first/plasmid-candidates/NCPPB_2371/validation/combined_reference.fasta`:
the three original Hybracter final sequences plus Unicycler contigs renamed `candidate_22`, `candidate_28`, `candidate_53`. BWA-MEM mapped the *same* filtered NCPPB 2371 paired Illumina dataset from Hybracter's fastp output, then samtools sorted and indexed
`short-read-first/plasmid-candidates/NCPPB_2371/validation/illumina_competitive.sorted.bam`.
The run completed successfully.

**samtools coverage -q 20 results:**

| reference | bp | covered at MAPQ≥20 | breadth % | mean depth × | mean MAPQ |
|---|---:|---:|---:|---:|---:|
| chromosome00001 | 4,828,826 | 4,797,913 | 99.3598 | 313.88 | 60 |
| plasmid00001 | 285,923 | 285,585 | 99.8818 | 283.792 | 59.9 |
| plasmid00002 | 51,767 | 50,364 | 97.2898 | 367.772 | 59.7 |
| **candidate_22** | **93,964** | **93,964** | **100.0** | **285.392** | **60** |
| **candidate_28** | **37,474** | **37,474** | **100.0** | **285.743** | **60** |
| **candidate_53** | **4,747** | **4,747** | **100.0** | **300.388** | **60** |

Earlier `minimap2 -x asm5` and `-x asm20 -c` yielded no alignment of any of these three sequences to any of the Hybracter final chromosome/plasmid sequences. Thus the 136,185bp of **noncircular** Unicycler sequence is completely covered by competitively, uniquely placed high-MAPQ Illumina data at near-one-copy chromosomal depth, **strong evidence of genuine sequence represented in the input Illumina dataset but omitted from the final Hybracter assembly**. Depth of contigs 22/28 (~285x) is nearly identical to Hybracter's plasmid00001 (~284x), possibly implying membership in the same replicon or copy-number class, but not establishing plasmid linkage. Contig53 (~300x) is also close.

**Interpretation precautions:** high MAPQ and 100% breadth do not independently prove even per-base depth, strand balance, full unambiguously correct assembly or biological provenance. This is an **omitted DNA sequence** finding, not proof of one/three missing plasmids. The unaligned segments may be assembled in distinct graph components and could be contamination or unusual plasmid/chromosomal structures. Do not alter submitted assemblies.

**Next high-value check:** map available upstream (Facility Filtlong) **and selected Hybracter** ONT read files *competitively* to the same six-sequence reference with `minimap2 -x map-ont --secondary=no` and inspect candidate-only PAFs. Because the three candidates are much larger than NCPPB994's 15.9kb plasmid, long ONT reads could directly validate chromosomal/plasmid junctions, contig adjacency or absence in selected long reads. Check query lengths, aligned lengths, MAPQ and candidate-spanning read identities; later examine Unicycler assembly.gfa connectivity and bacterial/plasmid marker annotation. The fact that `candidate_22`/28 have ~285x high-MAPQ short-read depth equivalent to plasmid00001 suggests prioritizing possible linkage to that **285,923-bp known replicon**, without assuming linkage.

## 30 December 2026: long-read mapping reveals candidate 22 -> 28 -> 53 linkage in NCPPB 2371

The user mapped **Hybracter's selected ONT input** `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2371_filt_trim.fastq.gz` against a **six-sequence competitive reference** (3 original Hybracter replicons + Unicycler candidate_22, candidate_28, candidate_53) using `minimap2 -x map-ont --secondary=no -t 8`, writing `short-read-first/plasmid-candidates/NCPPB_2371/validation/ont_selected_candidates.paf`.

**All candidate alignments were MAPQ >=20:**
- candidate_22 (93,964bp): **285 PAF records**, **264** aligned query stretches >=5kb.
- candidate_28 (37,474bp): **148 PAF records**, **133** >=5kb.
- candidate_53 (4,747bp): **78 PAF records**. Its 0 alignments >=5kb is expected because the contig itself is <5kb.

**Crucial observation:** Multiple **individual ONT reads have split/supplementary alignments mapping near different candidate contig ends**, suggesting long-range adjacency. Concrete examples from the supplied 12-column PAF lines:

- ONT read `41c9c510-4f6d-4bbc-92c6-978eca2b7fec`, read length 47,011bp, all MAPQ60, **forward strand**:
  - candidate_22: query 8–2400, target **91,560–93,958** (near contig22's 93,964bp end)
  - candidate_28: query 3643–41100, target **3–37,474** (nearly full-length contig28)
  - candidate_53: query 41160–45891, target **3–4,740** (almost full contig53).
  This read supports **22-end → 28-start → 28-end → 53-start** ordering, albeit the ~**1,243bp query gap** between contig22 and contig28 and ~**60bp** query gap between 28 and 53 mean the joins are not yet sequence-resolved or exactly established.

- `98c2fb7e-20f7-4f8a-b1c2-145d8af1e607`, 42,063bp, **reverse strand**:
  - candidate_53 q27,147–31,873 → target 3–4,733
  - candidate_28 q31,933–42,055 → target 27,350–37,474
  Supports reverse-complement orientation consistent with contig28-end adjacent to contig53-start.
- `21207e3e-14cb-4319-b32c-a839f5455b68`, 27,760bp, **reverse**:
  - candidate_28 q12,133–27,759 → target 21,851–37,474
  - candidate_53 q7,336–12,073 → target 3–4,740.
  Also supports 28-end–53-start linkage.
- `f6930881-3ddc-4018-b803-f2e85186aac0`, 36,707bp, **reverse**:
  - candidate_28 q9–26,806 → target 24–26,820
  - candidate_22 q28,070–36,698 → target 85,332–93,958.
  Supports contig22-end–28-start ordering.

**Revised causal interpretation:** In sharp contrast to NCPPB994, NCPPB2371's additional DNA is strongly supported by **both Illumina (~285–300×, 100% MAPQ20 breadth)** and Hybracter-selected ONT. Therefore its omission from the final hybrid assembly **cannot be explained by ONT read-selection removal**. This may be an assembler/graph/replicon handling failure rather than three independent plasmid omissions. The long-read evidence suggests **one larger linked locus**, but topology, genome origin and exact intervening sequence remain unresolved.

**Critical next step:** quantify **distinct high-MAPQ ONT read names** supporting the 22-end/28-start, 28-end/53-start, and any 53-end/22-start or candidate-to-known-replicon bridges, with **aligned target-end proximity**, consistent orientation and allowable query gaps; inspect `assembly.gfa` connectivity and surviving Flye/Plassembler intermediate graphs. PAF alone cannot establish a complete circular replicon, because split alignments may reflect repeats/chimeras; require multiple independent spanning reads, alignment consistency, and alternate assembly support. Avoid treating all 511 PAF records as independent reads.

Original submitted/Hybracter FASTAs are unchanged. Do not report an additional plasmid or replace public NCBI records pending structural resolution.

## 30 December 2026: NCPPB 2371 supported ONT links — 65 reads 22→28, 73 reads 28→53

User independently ran a first-pass bridge counter on
`short-read-first/plasmid-candidates/NCPPB_2371/validation/ont_selected_candidates.paf`, filtering MAPQ ≥20 and at least 1,000bp aligned query per record, then requiring query/order and near-contig-terminal placement (≤500bp from inferred ends, allowed query gap -100 to 2,500bp).

**Results:**
```
Distinct reads with all three contig names: 7
candidate_22 -> candidate_28: Independent read names 65
  Example f6930881-3ddc-4018-b803-f2e85186aac0; inferred read gap 1264bp
candidate_28 -> candidate_53: Independent read names 73
  Example 98c2fb7e-20f7-4f8a-b1c2-145d8af1e607; inferred read gap 60bp
```

This supplies **strong long-read adjacency evidence** for **contig22-end → contig28-start → contig28-end → contig53-start**, consistent with the earlier MAPQ60 example reads and competitive Illumina coverage. The three contigs total 136,185bp of uniquely mapped, high-depth Illumina sequence that is absent from all final Hybracter replicons at asm5/asm20 sensitivity.

**Important counting caveats:** numbers are **distinct ONT read identifiers per join**, not verified independent DNA molecules; 65 and 73 cannot be added to estimate unique bridging molecules because some reads support both. Seven reads have PAF hits to all three contigs, but meeting this condition alone does not confirm two valid end-to-end joins. The PAF was **filtered to candidate targets**, so no candidate-to-Hybracter chromosome/plasmid links can be detected from that file. The script's join heuristic does not by itself resolve 1.264kb between 22/28 or 60bp between 28/53, nor exclude mapped repeats/chimeras. The 136kb is the *sum* of assembled segments, not a finished replicon length; avoid labelling a complete plasmid/chromosome insertion.

**Next priority**: reconstruct end-to-end link topology including **both unconnected outer ends** (contig22 start and contig53 end), and any links to existing chromosome/plasmid. Map the **same selected ONT reads against the existing six-sequence combined reference without candidate-only PAF filtering**, retain primary and supplementary split alignments, and tabulate candidate-to-known-replicon and outer-end↔outer-end support. Look at the original Unicycler `assembly.gfa` and Flye/Plassembler intermediate graphs. Only pursue graph-guided reconstruction if multiple unambiguous spanning reads and orientation support are present; preserve original deposited assembly unchanged.

## 30 December 2026: 129 selected ONT read names align both missing candidates and known replicons

The user reran minimap2 against the same six-sequence competitive reference but **kept all mappings** (not just candidates):
`short-read-first/plasmid-candidates/NCPPB_2371/validation/ont_selected_all_replicons.paf`.
Command: `minimap2 -x map-ont --secondary=no -t 8 combined_reference.fasta NCPPB_2371_filt_trim.fastq.gz`.

**High MAPQ (≥20):**
| target | alignments | distinct read names |
|---|---:|---:|
| candidate_22 | 285 | 284 |
| candidate_28 | 148 | 148 |
| candidate_53 | 78 | 78 |
| chromosome00001 | 11,380 | 11,370 |
| plasmid00001 | 673 | 672 |
| plasmid00002 | 1,495 | 810 |

At least 1kb of aligned query and MAPQ ≥20 per hit yielded **129 distinct read names** matching both ≥1 candidate and ≥1 original Hybracter replicon. Observed examples prominently include `candidate_22 + plasmid00001` and `candidate_28 + candidate_53 + chromosome00001` combinations; **these are dual-target read associations, NOT automatically genuine end-to-end structural bridges**. Split alignments can reflect shared repeats, duplicated loci and chimeric ONT reads.

**Interpretation:** The earlier view that the three candidates might be a fully separate plasmid is now especially speculative. Physical linkage to existing replicons is plausible. A contig22/plasmid00001 link and a contig53/chromosome link, if both independently validated, may imply structural differences among chromosomes/plasmids or a more complicated join, not a straightforward single circular missing plasmid. The `plasmid00002` target also has numerous split mappings and deserves caution about repeats.

**Highest-value next experiment:** A *read-only* per-read PAF topology audit for candidate-to-known-replicon alignments, requiring close approach to a candidate outer end (candidate_22 left end or candidate_53 right end, as well as other candidate ends as controls), consistent query ordering, MAPQ≥20, aligned query≥1kb, and bounded query separation/overlap. Report distinct read names and median read gaps for `candidate_22 ↔ plasmid00001`, `candidate_53 ↔ chromosome00001`, and all other candidate/known pairs. Inspect whether the **known-replicon** alignment lies near a terminus or internal coordinate, and whether the same partner coordinates recur on independent molecules. Do NOT infer topology from target-name co-occurrence alone. Consider alternate haplotypes, plasmid integration, strain heterogeneity and contamination before deciding a finished genome replacement. Original submitted sequences must remain intact.

## 30 December 2026: NCPPB 2371 candidate-to-known-replicon end association counts

User ran initial per-read PAF candidate-end association audit
on `short-read-first/plasmid-candidates/NCPPB_2371/validation/ont_selected_all_replicons.paf` (MAPQ≥20; aligned query span≥1kb; candidate target endpoint within 500bp; query alignment gap/overlap -200 to 2000bp):

```
candidate_22 start plasmid00001 reads=72
    example f3e23620-966d-48d0-b703-8cd7ab88d4ac gap=1203
    plasmid alignment target 6–14144
candidate_53 end chromosome00001 reads=57
    example 98c2fb7e-20f7-4f8a-b1c2-145d8af1e607 gap=26
    chromosome alignment target 4801691–4828824
candidate_53 start chromosome00001 reads=54
    same example and chromosome coordinates
```

**Key caution:** The earlier code tested whether a candidate alignment *reached either reference end*, but did not verify which candidate end was actually **adjacent to the known-replicon alignment on the read**. This double-counts contig53 start and end for long alignments traversing almost the entire 4,747bp contig. The 57 and 54 counts **must NOT be interpreted as independent opposite-end joins**. Mixed target co-occurrence is not yet a validated structural join, and a chromosome–plasmid connection warrants especially cautious structural interpretation.

The examples show an intriguing possibility of **candidate22 start near plasmid00001 start** and **candidate53 end near chromosome00001 end**. Next audit must require (a) alignment adjacency on the read with a nonambiguous side, (b) matching candidate contig end, (c) consistent reference strand/orientation, (d) partner alignment coordinate clustering near the same **reference end or breakpoint**, and (e) multiple independent read IDs with median and range of query gaps. Chromosome end positions are dependent on assembly rotation; do not infer biological structure merely because a reference alignment lies near its sequence end.

The provisional arrangement is `plasmid00001 — candidate22 — candidate28 — candidate53 — chromosome00001`, but it is **a hypothesis only**. Alternative explanations: chimeric reads, repeats, heterogeneous molecules, collapsed/incorrect assembly graph or biological integration/rearrangement. No FASTA joining or NCBI replacement until validated.

## 30 December 2026: strand-aware NCPPB2371 end-to-replicon ONT bridges identify fixed reference boundaries

The user ran a stricter **strand-aware read adjacency** audit on `short-read-first/plasmid-candidates/NCPPB_2371/validation/ont_selected_all_replicons.paf`. Filters: MAPQ>=20, >=1kb aligned query, candidate end within 500bp, side of ONT read correctly selected using strand, and gap/overlap -200 to 2000bp.

**Results:**
```
candidate_22 start -> plasmid00001: 72 distinct ONT read names
  median query gap: 1211bp
  plasmid00001 target alignment start range: 6–17
  plasmid00001 target alignment end range: 1,313–56,070
  example f3e23620-966d-48d0-b703-8cd7ab88d4ac
    gap 1203bp, plasmid00001 target 6–14,144 of 285,923bp,
    candidate strand +, plasmid strand -

candidate_53 end -> chromosome00001: 57 distinct ONT read names
  median query gap: 20bp
  chromosome target alignment start range: 2–4,821,849
  chromosome target alignment end range: 10,445–4,828,824
  example 98c2fb7e-20f7-4f8a-b1c2-145d8af1e607
    gap 26bp, chromosome target 4,801,691–4,828,824 of 4,828,826bp,
    candidate strand -, chromosome strand +
```

**Interpretation:** The 72 plasmid-side alignments consistently start within ~17bp of the **beginning of plasmid00001**, strongly suggesting a reproducible *reference breakpoint*. The 57 chromosome-side alignments involve reference sequence near its start and/or end, potentially consistent with chromosome-origin circular rotation (or different mapping placements); split by *partner strand and which terminal coordinate* before concluding they all hit the same physical junction. The earlier candidate_53 start/chromosome count was an **end double count** and is *not* present in strand-aware results.

The chain hypothesis is
`plasmid00001(start) -- [~1.2kb unresolved] -- candidate22(start) -- candidate28 -- candidate53(end) -- chromosome00001(circular boundary)`.
Contig22, 28, 53 total 136,185bp and have high-MAPQ coverage from **both** platforms. **Important tentative structural hypothesis:** Hybracter `plasmid00001` is **285,923bp and not marked circular** in its FASTA header; it may instead represent a **misassigned chromosomal segment or complex chromosomal accessory region**, not an independent plasmid. This must *not* be asserted as fact until read breakpoint orientation, both ends of plasmid00001, graph adjacency and chromosome topology are thoroughly audited.

**Immediate next checks:**
1. Summarize end-specific partner alignments with partner strand, target-end distance, query gap distribution and consistency per read. In particular split chromosome-reference-start and chromosome-reference-end alignments.
2. Review original Flye and Plassembler `assembly_info.txt`, `assembly_graph.gfa`, contig path, and NCPPB2371 hybrid final FASTA status; try to locate a separate connection for *plasmid00001's other end*, which is needed for any full structural model.
3. Audit independent ONT/Illumina support of every proposed junction, candidate GFA topology, and possible alternate haplotypes or contaminants. Preserve all submitted sequence files; no NCBI version update from the current preliminary connectivity alone.

## 30 December 2026: Flye 424,575-bp linear contig points to potential post-Flye loss of NCPPB 2371 sequence

The user inspected the original Hybracter Flye summary
`ncppb-dec-26/hybracter-hybrid/supplementary_results/flye_individual_summaries/NCPPB_2371_assembly_info.txt`, the final sample summary and Plassembler summary.

**Flye:**
```
contig_2   4,828,826bp  cov85  circ=N  repeat=N  multiplicity=1  graph_path=-1,2,1
contig_3     424,575bp  cov76  circ=N  repeat=N  multiplicity=1  graph_path=3
contig_4     101,833bp  cov325 circ=Y  repeat=Y  multiplicity=3  graph_path=4
```
**Final Hybracter:**
- chromosome00001 **4,828,826bp**, chromosome listed circular in Plassembler summary; Flye original `contig_2` had circ=N. Beware inconsistent stage-specific circularity claims.
- plasmid00001 **285,923bp**, `not_circular`, long-read mean depth **76.09x**, short-read mean depth **287.04x**, 0.89–0.90x relative copy.
- plasmid00002 **51,767bp**, `circular`, long-read mean depth **688.64x**, short-read mean depth **405.6x**, with database hit to X. campestris plasmid sequence.

**New numerical clue:** Flye linear contig_3 **424,575bp** minus final plasmid00001 **285,923bp** = **138,652bp**. Three Illumina-only Unicycler **noncircular** contigs 22/28/53 sum to **136,185bp**; difference **2,467bp**. The lengths are highly suggestive of the three missing sequences being part of the *same original* Flye linear contig, or another change to that contig during post-Flye processing. Likewise Flye contig_3 cover ~76x is near plasmid00001 long-read cover ~76x. **However, numerical length matching is NOT sequence evidence**: need nucleotide alignment before stating those contigs were present in Flye and then omitted.

Potentially crucial distinction: the assembly graph `ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly_graph.gfa` and `assembly_info.txt` are available. Plassembler has its own `processing/plassembler/NCPPB_2371/flye_output/assembly_info.txt`, which must **not** be conflated with the main Flye assembly.

**Immediate decisive alignment:** determine the original main Flye `assembly.fasta` path; align final Hybracter plasmid00001 and Unicycler contigs 22/28/53 as *queries* onto original Flye `contig_3` using `minimap2 -x asm20 -c`, report mapped coordinates and alignment breadth. If all segments align to `contig_3` in the suggested order, pinpoint at which downstream stage 138kb was lost; if they do not, investigate different assembly paths. Do not assert chromosome/plasmid integration based solely on mixed ONT read matches.

**Next command (read-only):**
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
D=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371
ls -lh "$D"/assembly.fasta "$D"/assembly_info.txt "$D"/assembly_graph.gfa
head -15 "$D/assembly_info.txt"
grep '^>' "$D/assembly.fasta"
```

## 30 December 2026: DECISIVE NCPPB2371 finding — all three missing contigs already present perfectly in original Flye contig_3

User aligned the exact extracted three Illumina-only Unicycler candidate sequences to the **original primary Flye assembly** `ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly.fasta` using `minimap2 -x asm20 -c --secondary=no`. There are **three full-length, 100%-identity, MAPQ60 reverse-strand PAF alignments**, *all* on Flye's original linear `contig_3` (424,575bp):

```
query contig53:  4,747bp  q0..4747   strand -  Flye contig_3 t1..4748       nmatch/alnlen 4747/4747  MAPQ60
query contig28: 37,474bp  q0..37474  strand -  Flye contig_3 t4805..42279   nmatch/alnlen 37474/37474 MAPQ60
query contig22: 93,964bp  q0..93964  strand -  Flye contig_3 t43513..137477 nmatch/alnlen 93964/93964 MAPQ60
```

Target intervals are **0-based half-open**, as required by PAF. Their genomic order along contig_3 is **53 → 28 → 22**, reverse orientation (so biological read path across the candidates is compatible with previous contig22 → 28 → 53 alignments). Between t4748 and t4805 is a **57-bp** gap; between t42279 and t43513 is a **1,234-bp** gap, closely agreeing with observed 60bp and ~1,211–1,264bp ONT read alignment gaps.

The candidate contigs cover **136,185bp** of the first **137,477bp** of Flye contig_3, which was entirely lost from the three replicons of final Hybracter output at asm5/asm20. Flye contig_3 remaining segment t137477..424575 is **287,098bp** versus final Hybracter noncircular plasmid00001 **285,923bp**, a difference of **1,175bp**. This is an *exceptionally compelling numerical/sequence explanation*: **the main long-read assembly contained all 136kb of 'missing' sequence; its absence from final Hybracter is due to subsequent processing, trimming, or retaining only part of Flye's linear contig_3**. Do not yet assert the exact stage or final-plasmid interval until direct reference-alignment confirms its coordinates.

**Major revision to earlier interpretation:** Mixed PAF reads associating the candidates with plasmid00001 and chromosome may arise from the same original Flye linear contig endpoints/rotation and plasmid reassignment, not necessarily a new chromosome–plasmid integration event. The output sequence loss is a **post-Flye pipeline processing/curation problem**, distinct from NCPPB994 (Plassembler internal circular reconstruction not reported and long-read subset lacking candidate reads). This is directly relevant to the overarching Illumina augmentation study: independent Illumina-only assembly exposed **a substantial loss despite the sequence being assembled correctly by ONT originally**.

**Next decisive test:** align final Hybracter plasmid00001 vs the original Flye `contig_3` using `minimap2 -x asm20 -c` (and consider `asm5` for higher stringency); report target coordinates, aligned fraction, exact matching, gaps and orientation. Then identify **precisely which intermediate Hybracter processing stage** changed or trimmed the original 424,575bp contig. Inspect Plassembler input chromosome and plasmid sequence pre-/post-processing, not only final outputs. Do not change existing public submissions or claim newly discovered plasmids.

## 30 December 2026: NCPPB2371 exact Flye-truncation breakpoint found — 138,677 bp absent after Flye

The user aligned both final Hybracter plasmid sequences to the **original primary Flye assembly** with
`minimap2 -x asm20 -c --secondary=no`:

```
plasmid00001  285923  0 285898  +  contig_3  424575  138677 424575  285897 285898  60
plasmid00002   51767  0  51767  -  contig_4  101833    4340  56107   51767  51767  60
```

These are **PAF zero-based half-open coordinates**. The key result is that the 285,923bp final `plasmid00001` is almost exactly the **terminal 285,898bp of Flye's original noncircular `contig_3`**, spanning `contig_3[138677:424575]` with **285,897/285,898 matching bases**, MAPQ60. Final plasmid00001 has an extra ~25bp not in this main PAF alignment (terminal difference or other processing, not yet resolved).

All three missing Illumina-only Unicycler contigs had previously mapped **100% identical** to upstream `contig_3`:
- contig53 (4,747bp) t1..4748
- contig28 (37,474bp) t4805..42279
- contig22 (93,964bp) t43513..137477
The omitted Flye prefix is **138,677bp**, versus **136,185bp** of independent Unicycler contig sequence. Difference **2,492bp** comprises t0..1 (1bp), internal t4748..4805 (**57bp**), t42279..43513 (**1,234bp**), and t137477..138677 (**1,200bp**). These lengths sum to 2,492bp.

**This establishes at nucleotide resolution** that the 136kb of Illumina-supported sequence **was originally assembled correctly by the primary ONT Flye assembler but was omitted later from Hybracter's final released-candidate assembly**. The final noncircular 285.9kb plasmid is a near-exact downstream suffix of the original 424.6kb linear Flye contig. This is a **post-Flye processing/truncation issue**, not missing ONT input. It is not evidence for three separate novel plasmids.

Also `plasmid00002` (51,767bp) maps exactly on the reverse strand to part of circular, repetitive Flye `contig_4` (101,833bp), t4340..56107. Distinguish this normal plasmid reconstruction from the linear `contig_3` truncation.

**Next action:** identify precisely which Hybracter stage removed original contig_3 prefix 138,677bp by comparing stage-wise source FASTAs and their Flye-contig_3 alignments. Start by inspecting the primary `processing/assemblies/NCPPB_2371/` and `processing/plassembler/NCPPB_2371/` directories, `processing/plassembler/` FASTA files and sample-specific logs/flags/assembly summaries. In particular, determine if Plassembler's chromosome/plasmid extraction or LRGE-style trimming/reorientation pruned the prefix; do not assign blame before inspecting files. Any revised assembly requires independent structure/topology and sequence validation; preserve original deposited assembly versions.

## 30 December 2026, 17:16 UTC: NCPPB2371 intermediate-file and Plassembler-log audit narrows loss stage

User inspected the complete on-server workflow file inventory and logs. The main Flye assembler produced all three contigs at 09:59:28 on 20 December 2026, final main Flye assembly:
`ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly.fasta` (**5,355,234bp across 3 sequences**, including `contig_3` at 424,575bp).

Key **on-disk stage files**:
- `processing/plassembler/NCPPB_2371/flye_output/assembly.fasta` (copy of original main Flye, file size 5,444,520 bytes) and matching `assembly_info.txt`.
- `processing/plassembler/NCPPB_2371/unicycler_output/assembly.fasta` (342,586 bytes).
- `processing/plassembler/NCPPB_2371/plassembler_plasmids.fasta` (343,491 bytes) and `plassembler_plasmids.gfa`.
- `processing/pre_polish/NCPPB_2371_chromosome_plus_plasmids.fasta` (5,252,808 bytes).
- `processing/complete/medaka_rd_1`, `medaka_rd_2`, `polypolish`, `pypolca`: subsequent full-genome outputs around 5.17Mbp, after the sequence reduction.
- Original Flye subdirectories and original `assembly_graph.gfa` still available.

**Plassembler log (20 December 2026)**:
- Short reads partitioned by `non_chromosome.bed` and `chromosome.bed`; inspect these BEDs carefully.
- Plassembler called internal hybrid Unicycler with `short_read_concat_R1.fastq`, `short_read_concat_R2.fastq`, `plasmid_long.fastq`; start 10:10:51, **successfully finished 10:23:06**.
- `Unicycler identified plasmids. Calculating Plasmid Copy Numbers.`
- `Filtering contigs below depth filter: 0.25` followed explicitly by **`No plasmids were filtered due to low depth.`**
- Plassembler successfully finished at 10:25:06. No sign of failure or low-depth rejection from these logs.
- Dnaapler ran later (14:35) on one chromosome assembly; cannot explain the **pre-polish** plasmid candidate already shortened.

**Updated, better-scoped conclusion:** the 138,677bp beginning of original Flye `contig_3`, perfectly supported by three Illumina-only Unicycler contigs and ONT, was absent **by the Plassembler final-output/pre-polishing stage**. It is plausible that partitioning/selection before or inside Plassembler internal hybrid Unicycler contributed, but its exact mechanism is **not established**. Specifically, we have NOT yet compared Plassembler's internal `unicycler_output/assembly.fasta` with the full Flye reference, and we have NOT examined `non_chromosome.bed` or `chromosome.bed`. Do not assert the entire issue is a Plassembler bug until those controls are checked. This is a different failure mode from NCPPB994's internal circular candidate being reconstructed but unreported.

**Next targeted read-only check**:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
conda activate trycycler_env
D=ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371
FLYE=ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly.fasta
echo "=== Read partition BEDs ==="
for f in "$D"/non_chromosome.bed "$D"/chromosome.bed; do
 if [ -f "$f" ]; then echo "$f"; head -30 "$f"; fi
done
echo "=== Internal and output FASTA contigs ==="
for f in "$D"/unicycler_output/assembly.fasta "$D"/plassembler_plasmids.fasta; do
 if [ -s "$f" ]; then echo "$f"; seqkit stats -a "$f"; grep '^>' "$f"; fi
done
echo "=== Plassembler internal Unicycler vs main Flye ==="
minimap2 -x asm20 -c --secondary=no -t 4 "$FLYE" "$D/unicycler_output/assembly.fasta" \
  | awk -F '\t' 'BEGIN{OFS="\t"} {print $1,$2,$5,$6,$8,$9,$10,$11,$12}' | head -50
```
Check whether internal Unicycler captures the original t0..138677 region; if not, work backward from the read partition, `plasmid_long.fastq` and Unicycler input FASTQs. Do not mutate original assembly files or NCBI records.

## 30 December 2026: pinpointed NCPPB2371 loss to Plassembler internal hybrid Unicycler or its upstream read selection

User inspected `ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/unicycler_output/assembly.fasta` and `plassembler_plasmids.fasta`. They are **both 2 sequences totaling 337,690bp**:
- internal contig `1 length=285923 depth=1.00x`; final plasmid copy-number-short 0.9x, long 0.89x, noncircular.
- internal contig `2 length=51767 depth=1.44x circular=true`; final plasmid copy-number-short 1.27x, long 8.07x, circular.

Direct `minimap2 -x asm20 -c --secondary=no` of the internal Unicycler FASTA against original main Flye assembly gave:
```
1  285923  + contig_3  138677 424575  285897 285898 60
2   51767  - contig_4    4340  56107   51767  51767 60
```
The **internal Unicycler contig 1 already corresponds only to the terminal 285,898bp of the original 424,575bp Flye contig_3**. The missing Flye prefix `contig_3[0:138677]` was absent before Plassembler's final reporting. Thus **Plassembler's final export/copy-number/depth filter and subsequent Hybracter polishing did NOT cause this loss**. The causal stage is **either upstream Plassembler read extraction/selection or Plassembler's internal hybrid Unicycler assembly**. Do not assert a particular software bug or filtered read mechanism yet.

`non_chromosome.bed` and `chromosome.bed` files were not present at the checked paths (their loop printed no content), possibly due to intermediate cleanup. Avoid treating this as evidence extraction was not performed; contemporaneous Plassembler log records their use.

**Most important next experiment:** quantify whether reads supplied to Plassembler's internal Unicycler support *each portion* of the original Flye contig_3 (0..138677 versus 138677..424575). Inventory the available `plasmid_long.fastq`, `short_read_concat_R1.fastq`/`R2.fastq`, plus `non_chromosome.bed` if preserved elsewhere. These may be large; use fast file existence/size check before remapping. Plassembler command executed 20 Dec 10:10–10:23 and completed successfully; no plasmids removed by low-depth filter. A strong distinction between coverage of the 138kb prefix and remaining suffix in the *Plassembler-selected* reads would implicate selection, whereas uniformly good coverage of both would implicate internal assembly behavior.

**Do not use this finding to identify the 138kb as a new autonomous plasmid**: long reads physically connect the prefix to the suffix of the same original Flye linear contig. Structural relationship to the chromosome remains provisional; no NCBI edits or sequence replacement until carefully reviewed.

## 30 December 2026, 18:31 UTC: Plassembler per-run Unicycler inputs no longer on disk

User checked the following files under
`ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/`:
`plasmid_long.fastq`,
`short_read_concat_R1.fastq`,
`short_read_concat_R2.fastq`, and
`chopper_long_reads.fastq.gz`.
**All four are missing or zero-sized** as checked with `[ -s ]` and the log indicates they were used during a successful Plassembler run on 20 Dec 2026. Likely pipeline intermediate cleanup; not proof of an absent input at execution time.

Original Flye `contig_3` remains intact, length **424,575bp**, **64.43% GC**. Its first **138,677bp** were omitted by Plassembler internal Unicycler reconstruction but 136,185bp match independent Illumina Unicycler contigs exactly. The selected Hybracter ONT reads also contain many high-MAPQ hits and bridging reads to this omitted region. Hence absence from **Plassembler's later output** is strongly supported; **whether reads entering Plassembler were deficient or the internal assembly algorithm discarded sequence cannot be proven from the now-absent input FASTQs**.

Recommended non-destructive next investigation: inspect Plassembler's actual read-partitioning source and saved `unicycler_output` graph (particularly early `001_spades_graph_k*.gfa` and final `assembly.gfa`) for sequence from original Flye `contig_3[0:138677]`. If the early graph contains the region but the final graph does not, infer removal during graph simplification/reassembly. Otherwise check Plassembler's extraction logic and, if necessary, carry out a *small controlled reproduction in a separate directory* using preserved upstream reads, explicit provenance and resource safeguards; do not blindly rerun main Hybracter or alter submitted FASTAs. The original linear Flye contig has GC resembling resident chromosome/plasmid, so **classification as a true plasmid remains unresolved**.

## 30 December 2026: internal Plassembler Unicycler graph stage counts; focus on final cleanup

User independently counted `S` segments and total segment sequence lengths in retained graphs of
`ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/unicycler_output/`:

| stage | segments | summed segment bp | longest segment bp |
|---|---:|---:|---:|
| 001_spades_graph_k127.gfa | 30 | 474,643 | 261,416 |
| 002_depth_filter.gfa | 28 | 474,236 | 261,416 |
| 003_overlaps_removed.gfa | 19 | 469,660 | 261,170 |
| 004_long_read_assembly.gfa | 2 | 411,828 | 345,747 |
| 005_bridges_applied.gfa | 27 | 478,014 | 261,170 |
| 006_final_clean.gfa | 2 | 337,690 | 285,923 |

**Significant clue:** summed graph segment sequence decreases **140,324bp** from stage 005 to final stage 006, close to the **138,677bp** beginning of original Flye `contig_3` that is absent from final Hybracter. **This is NOT proof of the loss occurring exactly in stage 006**, as GFA stage graphs contain overlapping, redundant/reconstructed segments and contig structures. Similarly stage 004 graph has a different representation; raw bp totals cannot be compared as unique genome content.

**Next decisive test:** inspect *sequence-level presence* of original missing contig_3 prefix / Unicycler short-read contigs 53 (4,747bp), 28 (37,474bp) and 22 (93,964bp) within the surviving `S` segment strings of the 001, 002, 003, 004, 005 and 006 graphs. Use exact unique k-mer presence in both orientations as a fast, robust first-pass, followed by graph segment alignments and Unicycler logs if the sequence disappears between two specific stages. Include the *entire original Flye suffix* as a positive control for graph reconstruction. Do not treat per-segment k-mer presence as proof a complete locus path or circular replicon exists. Do not rerun or overwrite source assemblies.

If stage 005 has almost all candidate-specific kmers and stage 006 has none, the likely cause is Unicycler's graph cleanup/removal; if already absent in 001, focus Plassembler input extraction/read selection; if partly lost earlier, investigate the transition. Inspect Unicycler log around `Finalising assembly`, `Removing` and component filtering before attributing cause.

## 30 December 2026: decisive graph-marker audit places NCPPB2371 sequence exclusion at 005→006

User ran exact forward/reverse-complement **101bp markers sampled every 250bp** from independently assembled Unicycler contigs 22 (376 markers), 28 (150 markers), 53 (19 markers), plus final retained Hybracter plasmid00001 (1,144 markers), searching the `S` segment strings of Plassembler's internal Unicycler GFAs.

| internal graph stage | contig22 | contig28 | contig53 | retained plasmid00001 |
|---|---:|---:|---:|---:|
| 001_spades_graph_k127 | **376/376 (100%)** | **150/150 (100%)** | **19/19 (100%)** | **1144/1144 (100%)** |
| 002_depth_filter | 376/376 (100%) | 150/150 (100%) | 19/19 (100%) | 1144/1144 (100%) |
| 003_overlaps_removed | 375/376 (99.7%) | 150/150 (100%) | 19/19 (100%) | 1142/1144 (99.8%) |
| 004_long_read_assembly | **156/376 (41.5%)** | **0/150 (0%)** | **0/19 (0%)** | **1105/1144 (96.6%)** |
| **005_bridges_applied** | **375/376 (99.7%)** | **150/150 (100%)** | **19/19 (100%)** | **1142/1144 (99.8%)** |
| **006_final_clean** | **0/376 (0%)** | **0/150 (0%)** | **0/19 (0%)** | **1144/1144 (100%)** |

**Major finding:** essentially all unique candidate DNA remains in the assembly's **bridged graph (005)** yet **none** of the sampled candidate markers is present within the **final cleaned graph (006)**, whereas retained plasmid00001 recovers to 100% marker presence. Thus **the exclusion is specifically associated with the internal Unicycler 005→006 final cleaning/contig selection transition**, not early SPAdes reconstruction, depth filtering, or lack of available Illumina sequence. The lower marker retention in stage 004 is *not* proof of irreversible loss, because stage 005 contains nearly everything again (different graph representations).

This is a **sampled exact-sequence kmer audit** rather than a nucleotide-by-nucleotide proof of absence; however, 545/545 candidate markers disappear together at 006, strongly localising the problem.

**Distinguish from NCPPB994:** in 994 Plassembler reconstructed a small 15,957bp circular element internally but did not report it; selection of very long ONT reads also removed candidate-specific evidence. In 2371, both platforms provide high-confidence evidence for an original 424,575bp Flye linear contig, with 138,677bp prefix missing from final 285,923bp noncircular plasmid; Plassembler's internal Unicycler apparently excluded its prefix during final graph cleanup despite nearly complete representation at 005.

**Next decisive audit:** inspect `ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/unicycler_output/unicycler.log` around **Bridged assembly graph**, **Final graph**, **Removing**, **Components**, **Dead ends**, **Contig cleanup**; inspect 005/006 GFA `S` segments, `L` links, and `P` paths to determine whether candidates were in the same component as retained plasmid or removed as dead-end tips/false branches. Compare overlap in candidate markers and read/graph support before making claims about exact cleaning algorithm or bug. Preserve deposited/authoritative FASTAs and avoid automatic assembly replacement.

Suggested read-only command:
```bash
D=ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/unicycler_output
grep -nEi 'bridg|final|clean|remov|component|tip|dead.end|contig|graph' "$D/unicycler.log" | tail -110
for f in "$D/005_bridges_applied.gfa" "$D/006_final_clean.gfa"; do
 echo "=== $f: record counts ==="
 awk -F '\t' '{counts[$1]++} END {for (x in counts) print x,counts[x]}' "$f" | sort
done
```

## 30 December 2026: Unicycler stage 005 graph has 27 S and 28 L; final stage 006 has 2 S and 1 L

User inspected `ncppb-dec-26/hybracter-hybrid/processing/plassembler/NCPPB_2371/unicycler_output/unicycler.log` and the GFA record counts. Relevant trace:
- "Applying bridges" ~10:22:44, then `005_bridges_applied.gfa`.
- "Bridged assembly graph": "The assembly is now mostly finished and no more structural changes will be made. Ideally the assembly graph should now have one contig per replicon and no erroneous contigs ... If there are more contigs, then the assembly is not complete."
- Immediately saves `006_final_clean.gfa` and prints a "Component Segments Links Length N50 Longest segment Status" table.
- In GFA: **005 = 27 segments, 28 links**; **006 = 2 segments, 1 link**.
- Previous exact 101-bp marker audit: essentially *all* missing 136,185bp candidate sequence present at 005 but **0/545 sampled candidate markers** at 006. Retained final plasmid candidate markers present at both.
- No obvious explicit removal message in user's grep output explaining why the sequence was excluded.

**Crucial next distinction:** determine if missing segment markers reside in **a separate disconnected component** at 005 or are in **the same component as the retained plasmid00001**. Count connected components on `S` and `L` records of `005_bridges_applied.gfa`, sum unique segment lengths per component, classify which components contain candidate-marker matches and retained-plasmid marker matches; inspect original log lines 305–335 for the table and bridge decisions. If a disconnected component containing ~136kb is omitted from the final clean graph, investigate final-component filtering rules; if part of the same component as plasmid, investigate branch-pruning/path selection and possible read-supported alternative topology. Unicycler hybrid finish did not necessarily report failure, but false deletion of read-supported DNA warrants broader QC.

**Caveat:** The reduction from 27/28 to 2/1 in GFA does **not** alone quantify the 138kb excluded since segment merging/overlaps and branch pruning can change graph counts and total segment bp.

## 30 December 2026: component-level audit shows missing NCPPB2371 DNA is in SAME 005 graph component as retained plasmid

User inspected `005_bridges_applied.gfa` by unioning undirected graph `L` edges and asking which components contain 101bp markers from Unicycler contigs 22,28,53. Also read `unicycler.log` lines 305–345.

**Bridged-graph components:**
```
component 1: 12 segments, 12 links, sum(segment lengths)=425,669bp
   segment IDs: 1,2,5,6,8,11,12,13,18,20,21,24
   contig22 markers 375/376, contig28 markers 150/150, contig53 markers 19/19
component 2: 10 segments, 10 links, sum length=51,767bp
   IDs: 3,4,7,9,10,22,23,25,26,27
   candidate marker counts 0
component 3: 4 segments, 6 links, sum length 408bp; no candidate markers
component 4: 1 segment, 0 links, length 170bp; no candidate markers
```

Final `006_final_clean.gfa` Unicycler summary:
```
total 2 segments, 1 link, total length 337,690bp
component 1: 1 segment, 0 links, 285,923bp, incomplete
component 2: 1 segment, 1 link, 51,767bp, complete
```
**IMPORTANT:** The ~136kb omitted prefix and ~285kb retained plasmid sequence were very likely in the **same large connected graph component before final cleaning**, rather than being discarded because they were a separate disconnected component. The component's total 425,669bp is close to original Flye linear contig_3 424,575bp, but *summed GFA segment lengths are not a reconstructed path length* (overlaps, repeated branches, etc.). Confirm retained plasmid1 markers also fall inside component 1 rather than relying only on length.

**Narrowed hypothesis:** the internal Unicycler `005→006` transition **selected/pruned one path or branch within the large component**, omitting the authentic 138,677bp prefix. The exact final-cleaning routine, path topology, and whether a graph tip/alternative path was excluded are **not proven**. Do not call this a distinct missing plasmid or assert circularity of component 1. No NCBI replacement.

**Next high-value check:** per-segment marker presence for retained plasmid1 and each of the three candidates on 005 graph, and an oriented adjacency list with each segment's length/depth and endpoint degrees. Determine if the excluded sequence is a linear tip attached to the retained 285kb path or an alternative bubble; then inspect Unicycler source final clean implementation, logs around stage 005→006 and intermediate graph paths. The user's directed/undirected interpretation should remain explicit.

## 30 December 2026: per-segment markers place missing NCPPB2371 sequence directly on oriented graph path into retained plasmid

User analyzed individual `S` segments and `L` links in Plassembler internal Unicycler `005_bridges_applied.gfa` using sampled exact 101-mer markers (step=250 bp), plus a retained-plasmid control.

**Sequence localization:**
- **Segment 2**: 132,671bp; contains **375/376 markers from Unicycler contig22** and **150/150 from contig28**, but no contig53 or retained plasmid1 markers.
- **Segment 8**: 4,773bp; contains **19/19 markers from contig53**, no retained plasmid markers.
- **Segment 1**: 261,170bp; contains **1,045 sampled markers of retained 285,923bp plasmid1** and no omitted candidate markers.
- Segments 5 (13,976bp), 6 (6,818bp), 11 (2,418bp), 12 (1,201bp) and several tiny segments contain additional retained-plasmid1 marker matches.

Relevant oriented links within the 425,669bp main graph component:
```
8+ -> 2-
12- -> 2+   (reverse-complement traversal gives 2- -> 12+)
12+ -> 1+
8+ -> 18+
18+ -> 2-
13+ -> 12-
...
```
Therefore **an orientation-consistent path exists `8+ -> 2- -> 12+ -> 1+`**, traversing the segment containing contig53, then the segment containing contigs28/22, then into the segment containing the final retained plasmid. An alternative small path `8+ -> 18+ -> 2-` includes a **57bp** segment18, strikingly close to the **57bp gap** between the contig53 and contig28 perfect matches on original Flye `contig_3` (but verify overlap/sequence before asserting direct equivalence). The direct 8->2 link and via18 route may represent a small repeat/alternative bubble; do not infer the exact finished sequence solely from links.

**Interpretation:** the missing 136kb region was not merely disconnected or omitted because its own separate component was rejected. It appears to occupy the **same large component and a terminal extension leading into the retained 285kb sequence**. The final 006-clean graph (two segments, one 51.8kb self-loop) lacks all candidate markers and retains ~285.9kb suffix. A **final graph path/branch-selection or pruning event** is strongly implicated, but which Unicycler function or decision caused it still needs source/log inspection. Circularity and chromosome/plasmid classification of Flye contig3 remain unproven.

**Next step:** display *all* 005 graph links touching segments 8,18,2,12,1, with segment coverage/depth tags; then inspect installed Unicycler source for the operation between saving `005_bridges_applied.gfa` and `006_final_clean.gfa`. Identify whether removing dead ends, pruning graph components, choosing contigs, or discarding low-depth branches is involved. Preserve original outputs; after diagnosis, consider a targeted validation against the full original 424,575bp Flye contig3 rather than regenerating from scratch.

## 30 December 2026, evening: NCPPB2371 graph edge details and depths

User examined `005_bridges_applied.gfa` per-segment depth tags and key oriented links:

```
segment1  261170bp dp:f:1.000000  CL:z:forestgreen
segment2  132671bp dp:f:0.9965907465622873 CL:z:gold
segment8    4773bp dp:f:1.03657942130258   CL:z:gold
segment12   1201bp dp:f:2.6877346959257715 CL:z:gold
segment18     57bp dp:f:0.43564012527838825 CL:z:forestgreen

12- -> 2+  0M
12+ -> 1+  0M
8+ -> 2-   0M
8+ -> 18+  0M
18+ -> 2-  0M
13+ -> 12- 0M
1+ -> 24+  0M
```

**Interpretation:** missing large segment2 and smaller segment8 have approximately the same relative graph depth as retained segment1 (0.997/1.037 vs 1.000), so a simple global low-depth filter cannot explain their complete absence. Segment12 has elevated depth ~2.688x, consistent with potential repeat/ambiguous bridge handling, but its copy origin is not proven; the two paths involving 8 and 18 may reflect alternative graph representations. The `CL:z:gold` GFA color tags should not be treated as an established semantic status without inspecting Unicycler source. Oriented path from missing to retained DNA: `8+ -> 2- -> 12+ -> 1+`.

The `005→006` change removes all 545 sampled missing-DNA markers but preserves retained-plasmid1; yet source code and full graph path selection still need auditing. **Next targeted question:** what exactly does installed Unicycler v0.5.1 do between writing `005_bridges_applied.gfa` and `006_final_clean.gfa`? Search `unicycler/unicycler.py` for names `005_bridges_applied` and `006_final_clean`, inspect surrounding code with line numbers, and identify called graph cleanup functions. Then inspect only those called functions (without modifying installed environment). Preserve previous confident findings but do not claim causation or software bug until source behavior is verified.

## 30 December 2026: installed Unicycler source exposes potential post-bridging graph-cleanup functions

User located source at `/data/djs217/miniconda3/envs/unicycler-sr/lib/python3.11/site-packages/unicycler`. A grep for literal `005_bridges_applied` and `006_final_clean` in Python source gave **no results**; these may be file constants defined elsewhere. However relevant functions were identified in `assembly_graph.py`:
- `final_clean` line ~878;
- `clean_up_after_bridging_1` line ~1323;
- `clean_up_after_bridging_2` line ~1344;
- `remove_components_without_anchor_segments` line ~1464;
- `remove_components_entirely_used_in_bridges` line ~1481;
- `remove_small_components` line ~447;
- `remove_small_dead_ends` line ~468.

**Do not assume from function names alone which one caused the loss**: trace their actual call order in `unicycler.py` and inspect the code between the two graph saves. The user's `grep -n -C28 ... "$SRC/unicycler.py"` produced no lines because file basenames appear to be expressed symbolically or stored in a constants module.

Suggested inspection:
```bash
SRC=/data/djs217/miniconda3/envs/unicycler-sr/lib/python3.11/site-packages/unicycler
grep -Rn -E 'clean_up_after_bridging|final_clean\(|final_clean|bridges_applied|save_to_gfa|save.*gfa' "$SRC" --include='*.py' | head -100
sed -n '860,920p' "$SRC/assembly_graph.py"
sed -n '1310,1505p' "$SRC/assembly_graph.py"
```
Seek evidence of retained anchor selection, dead-end pruning, per-component path choice, and whether graph segment2 and segment8 would qualify; reserve definitive attribution until code and graph state agree. Existing evidence independently identifies complete loss at 005→006 with almost unit graph depth and graph connectivity to retained sequence.

## 30 December 2026, 19:54 UTC: Unicycler source confirms multi-function post-bridging pruning, possibly of unbridging terminal extension

User examined installed Unicycler v0.5.1 Python source `unicycler/unicycler.py` and `unicycler/assembly_graph.py`. The main pipeline saves `005_bridges_applied.gfa` at `unicycler.py:151`, subsequently calls `graph.clean_up_after_bridging_1(anchor_segments, seg_nums_used_in_bridges)` at **line 154**, then `graph.clean_up_after_bridging_2(seg_nums_used_in_bridges, args.min_component_size, ...)` at **line 155**. The code also contains `graph.final_clean()` at **line 171**, just before the `final_clean` GFA save at line 173. Thus `005→006` encompasses **multiple stages of post-bridging removal/merging**, not just `final_clean()`.

In `assembly_graph.py`:
- `clean_up_after_bridging_1` around line 1323 invokes `remove_unbridging_segments(anchor_seg_nums)`, `remove_components_without_anchor_segments(anchor_seg_nums)`, and `remove_components_entirely_used_in_bridges(seg_nums_used_in_bridges)`.
- `remove_unbridging_segments` around line 1494 has docstring **“Deletes any segments which cannot possibly connect two anchor segments.”** This is a plausible reason for removing genuine single-copy *terminal extensions* that do not link two selected anchors.
- `clean_up_after_bridging_2` around line 1344 includes iterative deletion of segments used in bridges at dead ends, deletion of entirely used-up paths and bubbles based on usedupness, removal of entire used-up components, and then anchor-based cleanup and small-component/dead-end filtering.
- `final_clean` around line 878 itself does only `remove_zero_length_segs`, `merge_small_segments(5)`, `reassign_read_depths`, `normalise_read_depths`, `renumber_segments`, `sort_link_order` and resets paths; it **does not contain** the main pruning loops.

**Evidence-calibrated hypothesis:** omitted NCPPB2371 graph segments **2 (132,671bp)** and **8 (4,773bp)**, with approximately unit depth, might have formed a non-bridging terminal extension that failed to connect two selected anchor segments, causing `remove_unbridging_segments` or subsequent cleanup to prune them despite strong sequence support. The exact culprit **has not been demonstrated** from source alone. This is compatible with the observed graph link `8+→2−→12+→1+` and absent candidate markers in `006_final_clean.gfa`, but a terminal attachment of genuine chromosomal/plasmid DNA is not the same as a false sequence.

**Next decisive and inexpensive test**: inspect `unicycler.py` lines **140–180** to capture *all* calls and optional intermediate saves; inspect `assembly_graph.py` lines **1490–1560** for exact `remove_unbridging_segments` logic. Search the source for anchor selection routines; inspect `unicycler.log` lines **88–106** to identify anchors and any more detailed cleanup log (possibly at verbosity level > saved log). If possible use a **read-only in-memory** `AssemblyGraph` object loaded from 005 GFA, run cleanup functions separately *only in a disposable output directory*, retaining snapshots for before/after candidate marker comparison. Do not alter the original reference FASTA, GFA, or deposited genome.

## 30 December 2026, 20:01 UTC: confirmed Unicycler unbridging deletion rule and cleanup call order

User inspected **actual installed** Unicycler v0.5.1 source:

**`unicycler/unicycler.py` lines 147–173**: save `005_bridges_applied.gfa` (line 151); run `graph.clean_up_after_bridging_1(anchor_segments, seg_nums_used_in_bridges)` (154); run `graph.clean_up_after_bridging_2(...)` (155–156); optionally save intermediate `cleaned.gfa` and `merged.gfa` **only if `args.keep > 2`** (157–163); `graph.merge_all_possible` (161); `graph.final_clean()` (171); save `006_final_clean.gfa` (173). The existing run did not expose intermediate `cleaned`/`merged` snapshots under its original keep setting.

**`assembly_graph.py:1498–1512`** `remove_unbridging_segments(anchor_seg_nums)` contains the following explicit deletion condition for **each non-anchor segment**:
```python
if not (self.search(seg_num, anchor_seg_nums) and
        self.search(-seg_num, anchor_seg_nums)):
    segment_nums_to_remove.append(seg_num)
...
self.remove_segments(segment_nums_to_remove)
```
Thus a graph segment must be able to reach anchors from **both orientations** to avoid removal; a normal-depth terminal extension reachable from only one side can be deleted. The function is invoked in both cleanup passes. **This is a plausible causal mechanism**, not yet proved for NCPPB2371 segments 2 and 8 because their **anchor membership is unknown** and other deletion rules are also present.

**Original log** at `unicycler.log:93`: **9 anchor segments totaling 329,336bp from 19 pre-bridge segments totaling 469,660bp**. They are chosen by `get_anchor_segments(graph,args.min_anchor_seg_len)` in `unicycler.py:93`, function implementation begins at **line 495**. Inspect `unicycler.py:495–565` and original `003_overlaps_removed.gfa` (anchors selected at this stage); segment IDs may change through bridging, so cannot assume numeric IDs remain constant without checking.

**Next high-value check:** identify original 9 anchor segment IDs from the selection function, graph at stage003 and/or log at full verbosity; check whether the long omitted 132,671bp stage005 segment2 and 4,773bp stage005 segment8 were considered anchors, and whether oriented search for each reaches anchors on both sides. If not, the `remove_unbridging_segments` criterion itself may fully explain their exclusion. Alternatively, a post-bridging used-up segment path rule may remove them. Do not yet declare software error or change an official genome.

## 30 December 2026 ~20:04 UTC: uniquely identified nine original anchors — omitted segments 2 and 8 are NON-ANCHORS

The user inspected Unicycler v0.5.1 `get_anchor_segments()` at `unicycler.py:495–565`. It selects candidate anchors based on single-copy status and Nxx thresholds, completed components, long uncertain-copy segments and long segments overall, plus additional special cases. The original log reports **9 anchor segments, total length 329,336bp, from 19 segments, 469,660bp**, after `003_overlaps_removed.gfa`.

Original `003_overlaps_removed.gfa` lengths (bp):
`1:261170, 2:132671, 3:17053, 4:15711, 5:13976, 6:6818, 7:5857, 8:4773, 9:3773, 10:2560, 11:2418, 12:1201, 13:1044, 14:174, 15:170, 16:102, 17:102, 18:57, 19:30`.

**Exact combinatorial audit:** among all 9-of-19 combinations, there is **one and only one** set of original segments whose sequence lengths sum to the logged **329,336 bp**:
`{1, 3, 4, 5, 6, 7, 9, 10, 11}`.
In particular both original GFA **segment 2 (132,671bp, carrying virtually all candidate22/28)** and **segment 8 (4,773bp, carrying candidate53)** are **not anchors**. This conclusion is based on exact original segment lengths plus reported count/total; nonetheless confirm anchor labels in source when feasible.

As shown in the `005_bridges_applied.gfa` oriented edge list, 8+→2−→12+→1+ exists, so segments8/2 form a non-anchor extension connected towards anchor1; the opposite orientation of 8 may have no path to any selected anchor. Unicycler `remove_unbridging_segments` deletes a non-anchor if `search(seg_num,anchors)` **or** `search(-seg_num,anchors)` fails; the function is called immediately after 005 snapshot. **High-confidence mechanistic hypothesis:** the algorithm prunes genuinely supported terminal non-anchor DNA because it does not bridge two anchors. Next step is a direct read-only strand-aware reachability simulation on 005 GFA, using exactly the nine deduced anchors, to test predicted removal and distinguish other cleanup mechanisms. Do not prematurely assert code caused loss without reachability verification. Do not change user-assembled or deposited FASTAs.

## 30 December 2026: two-sided anchor reachability confirms predicted post-bridging deletion of genuine NCPPB2371 extension

User executed a read-only oriented GFA graph simulation on the **saved `005_bridges_applied.gfa`**, using GFA `L` records as directional connections plus reverse-complement links and the exactly inferred original nine Unicycler anchor IDs `{1,3,4,5,6,7,9,10,11}`. A BFS enumerated anchor IDs reachable from **each segment orientation separately**, matching the conceptual criterion in `assembly_graph.py:1503–1512` `remove_unbridging_segments()`: keep non-anchors only if both `search(seg_num,anchors)` and `search(-seg_num,anchors)` find an anchor.

**Observed:**
```
segment 1 (261170bp, retained): anchor=True
  forward reaches anchors [5,6,11]; reverse reaches none
  not deleted by nonanchor rule
segment 2 (132671bp, omitted contigs 22+28): anchor=False
  forward reaches none; reverse reaches [1,5,6,11]
  predicted remove_unbridging_segments deletion=True
segment 8 (4773bp, omitted contig53): anchor=False
  forward reaches [1,5,6,11]; reverse reaches none
  predicted deletion=True
segment 12 (1201bp repeat/junction): anchor=False
  forward reaches [1,5,6,11]; reverse reaches none
  predicted deletion=True
```

**Mechanistic conclusion (high confidence, but not directly instrumented):** the original main Flye linear `contig_3` (424575bp) contained 138677bp that is subsequently absent from final Hybracter output. Virtually all of that region was retained in Plassembler's 005 hybrid Unicycler bridged graph in segments **2 + 8**, with approximately unit read depth and abundant independent Illumina/ONT evidence; the segments were **not selected as anchors** and fail one side of two-sided anchor reachability, meaning the actual installed Unicycler v0.5.1 `remove_unbridging_segments` rule would delete them. Final 006 graph lacks all 545 sampled missing-sequence markers and retains the downstream ~285.9kb segment. Therefore **post-bridging unbridging-segment pruning of a genuine linear terminal extension is the strongly supported cause**. The exact point inside the code path is yet to be confirmed with logging/instrumentation; no need to label as a confirmed bug without deeper understanding of Plassembler's treatment of linear plasmid candidates.

This is an important example of why **independent short-read-first assembly is useful even when Flye assembled the sequence correctly**: it can reveal major postassembly sequence loss that polishing/QV does not reveal. Do not update NCBI/replace previously submitted Hybracter FASTA automatically. Potential next actions: use actual Unicycler `AssemblyGraph` object in-memory to execute `remove_unbridging_segments` on a disposable clone of 005 and measure marker loss; inspect the original 424575bp Flye contig for correct ONT/Illumina supported termini and links to chromosome before producing a reviewed assembly; add pipeline-level completeness safeguards comparing initial Flye and final Hybracter genome coverage and flagging large lost high-depth contigs/intervals.

## 30 December 2026: test biological excision/mobile element hypothesis for NCPPB 2371

**New hypothesis prompted by user:** the 138,677bp prefix omitted from Flye original `contig_3` might encode a **prophage, integrative/conjugative element (ICE), plasmid integration intermediate, or composite mobile genomic island**, potentially excising in a subpopulation. This could explain some ONT read associations with the chromosome and independent large linear contig, but **no such identification or excision has yet been demonstrated**. An ordinary nonmobile linear chromosomal extension pruned by Unicycler remains viable; graph cleaning explanation is not mutually exclusive with biological dynamics.

**Preferred annotation substrate:** original **424,575bp full Flye `contig_3`** (at `ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly.fasta`), annotated as a **linear, unfinished contig**, not asserted circular. The omitted region is Flye 0-based half-open coordinates `0..138677` (1-based 1..138677); retained final plasmid00001 aligns `138677..424575` (1-based 138678..424575). Extract a clearly named immutable copy and verify length plus SHA256; do not overwrite submitted Hybracter assembly.

**Complementary analyses:** Bakta for whole-contig CDS, tRNA, integrase, recombinase, transposase, conjugation/replication proteins; geNomad for viral/plasmid classification and provirus island predictions; ICEfinder/ICEberg3 or CONJscan/MacSyFinder for ICE signatures (relaxase, T4CP, VirB4/T4SS and integrase). Screen annotated features by coordinates around deletion breakpoint and both outer ends. Interpret hallmark combinations, gene organization and insertion-site sequences; one isolated integrase is insufficient evidence of an excisable element.

**Important excision-specific read-level test**: evaluate ONT junctions for (a) occupied host-element junction (attL and attR), (b) empty chromosomal attachment site (attB), (c) circular element end-to-end junction (attP). Require multiple independent high-quality reads spanning each; use competitive references and consistent allele-specific coverage. The 57 ONT read-name links involving candidate53 and chromosome are **not evidence on their own of mixed integrated/excised molecular forms**. Compare read counts and positions to estimate possible structural subpopulations cautiously, accounting for mapping ambiguity, library chimeras and read length. Whole 424,575bp Flye contig already has strong 76x ONT and ~one-copy Illumina support; full-length 424kb element cannot be assumed circular.

**Immediate next action:** extract original full contig3 as a new FASTA under `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/`, verify SHA and lengths, probe availability of `bakta`, `genomad`, `macsyfinder`, `prodigal`, `blastn` and associated databases across existing conda environments; proceed with locally supported annotation and coordinate-aware report. Avoid defaulting to uploading unpublished sequences to external websites.

## 30 December 2026: prepared full-length NCPPB2371 mobile-element annotation substrate, confirmed existing tools

User extracted original primary Flye `contig_3` into `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/NCPPB_2371_Flye_contig3_424575bp.fasta`. Confirmed **424,575bp**, SHA256 of unwrapped uppercase sequence **`510ac4e6bcfa060cbee5e39f43cd1574a95fbe6efb040156cebe45b6cb2b4acc`**. Original Flye 0-based deleted prefix 0..138677 corresponds to 1-based inclusive positions **1–138,677**; retained region starts at **138,678**. The sequence is a *linear Flye contig*, not independently proven complete/circular plasmid or prophage.

Current `trycycler_env` has `/usr/bin/prodigal`, `/usr/bin/blastn`, `/usr/bin/diamond`. No `bakta`, `genomad` or `macsyfinder` on current PATH. However conda environments **`genomad_env`**, **`prokka_env`**, plus PhageBoost environments exist. Next step is activate `genomad_env`, check `genomad --version` and locate existing geNomad DB (`GENOMAD_DB` or a nearby genomic database directory); check Prokka availability in `prokka_env`. Avoid new installation or large database download until current database availability is verified. If present, run `genomad end-to-end INPUT OUTPUT DB --threads 8` into a separate report directory without `--cleanup` so provenance/intermediate annotations are retained. Following geNomad, run Prokka with strain-aware, linear-contig annotation and screen CDS/GFF for phage, integrase, conjugation and replication hallmarks near the deletion breakpoint. Note mobile-element classification alone is not evidence for dynamic excision; independently require attP/attB junction reads and integrated occupied junctions.

## 30 December 2026 ~21:03 UTC: Prokka annotation of full NCPPB2371 Flye contig3 completed

The user successfully ran **Prokka v1.15.6** on `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/NCPPB_2371_Flye_contig3_424575bp.fasta` (one original Flye linear contig, length 424,575bp, SHA256 `510ac4e6bcfa060cbee5e39f43cd1574a95fbe6efb040156cebe45b6cb2b4acc`) with `--kingdom Bacteria --genus Xanthomonas --cpus 8 --prefix NCPPB2371_contig3 --locustag N2371M`.

**Outputs** under `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/prokka_contig3/` including `NCPPB2371_contig3.{tsv,gff,gbk,faa,ffn,txt}`.

**Annotation summary:** 368 CDS, 9 tRNA, no rRNA or CRISPR detected; **164 hypothetical proteins** and **10 transposase-annotated CDS**. Reported mobile gene labels and locus tags:
```
N2371M_00041 IS3 family transposase ISXac3 (273bp)
N2371M_00042 IS3 family transposase ISXac3 (855bp)
N2371M_00135 IS3 family transposase IS1389 (264bp)
N2371M_00136 IS3 family transposase IS1404 (822bp)
N2371M_00174 IS1595 family transposase IS1595 (963bp)
N2371M_00360 IS3 family transposase ISXca2 (216bp)
N2371M_00361 IS3 family transposase IS1404 (822bp)
N2371M_00362 IS3 family transposase IS1389 (264bp)
N2371M_00363 IS3 family transposase ISXca2 (240bp)
N2371M_00364 IS3 family transposase ISXca2 (267bp)
```
The first Prokka log indicates tRNA clusters around **52.6–54.6kb** (5 genes) and **92.5–93.3kb** (4 genes), both inside missing 1–138,677bp Flye prefix. These are potential genomic island integration-site neighbourhoods but can reflect normal bacterial tRNA architecture. No obvious named phage capsid/terminase/portal/tail, integrase, relaxase, or conjugation protein in the user's regexp search of Prokka .tsv: **this does not rule out mobile elements** because many proteins are hypothetical and Prokka is not dedicated prophage/ICE predictor.

**Next analyses:** parse Prokka GFF, not just TSV, for genomic start/end coordinates of all 10 annotated transposase CDS and 9 tRNAs, stratify counts across omitted Flye 1–138,677bp vs retained 138,678–424,575bp. Inspect gene neighbourhoods near positions 1, 138677 and 424575, and optional 52–55kb and 92–93kb tRNA clusters. Then use pre-existing `genomad_env` v1.11.2 with a verified database, plus ICE/conjugation protein domain search if useful. Annotation supports IS-rich region, **not confirmed excision or prophage/ICE**. For testing subpopulation dynamics require evidence of occupied attL/attR and empty attB/circular attP junctions among independent ONT reads. Don't assert circularity or change submitted assembly without further validation.

## 30 December 2026 ~21:15 UTC: Prokka GFF coordinates reveal an IS3 transposase immediately before NCPPB2371 omission boundary

User parsed original 424575bp Flye `contig_3` Prokka GFF with boundary after **1-based position 138677**:
- **omitted region 1–138677**: **127 CDS, 9 tRNAs**.
- **retained region 138678–424575**: **241 CDS, no tRNAs**.
- **no CDS spans boundary**.

**Transposase CDS positions (1-based inclusive):**
```
omitted  42343–42615   +  N2371M_00041 IS3 ISXac3
omitted  42633–43487   +  N2371M_00042 IS3 ISXac3
omitted 137545–137808  +  N2371M_00135 IS3 IS1389
omitted 137826–138647  +  N2371M_00136 IS3 IS1404
retained 168812–169774 + N2371M_00174 IS1595 family
retained 399581–399796 - N2371M_00360 IS3 ISXca2
retained 399878–400699 - N2371M_00361 IS3 IS1404
retained 400717–400980 - N2371M_00362 IS3 IS1389
retained 401025–401264 - N2371M_00363 IS3 ISXca2
retained 401630–401896 - N2371M_00364 IS3 ISXca2
```
An **IS1404-family transposase ends only 30bp before the 138677 split**, immediately preceded by IS1389-family CDS. An additional paired IS1404/IS1389 annotation near **399878–400980bp** lies on opposite strand with reversed gene order, potentially indicating homologous/inverted IS sequence copies. This is a compelling *testable* explanation for repeat-mediated graph complexity, potentially IS-mediated genome rearrangement. **It is NOT proof of an excision breakpoint**, since position 138677 comes from a software pruning decision, not necessarily biological boundary. Nor do transposase labels alone establish these proteins are intact or actively mobile.

**tRNA clusters:** 52560–54643 and 92502–93321 (all within omitted region); their presence may be compatible with integration-site neighborhoods but is nonspecific.

**Next priority:** direct nucleotide **self-comparison** of contig3 around 137545–138647 vs around 399581–401896 (both orientations), quantify identical inverted repeats, length, percent identity and overlap relative to boundary. Use `blastn -task blastn` against whole contig3 or exact pairwise alignment, with a query window ~137200–139200 and an appropriate result table; do not infer rearrangements from protein labels. Afterwards use read-level junction evidence to distinguish biological mixed structures (attB/attP) from simple repeat-mediated assembly confusion. Retain geNomad viral/plasmid annotation in roadmap, database not located yet.

**Caveat:** Earlier shorthand saying five IS in each region conflicts with precise parsed GFF list here: the omitted region currently has **four named IS3 CDS** (00041,00042,00135,00136); retained has **six transposase CDS** (00174 and 00360–00364), total ten. Future descriptions should use **4 omitted / 6 retained**, not 5/5. The line-by-line data are authoritative.

## 30 December 2026 ~21:30 UTC: BLAST verifies 1,218bp 99.59%-identical inverted IS repeat STRADDLING NCPPB2371 Hybracter truncation boundary

User extracted 1-based Flye `contig_3` windows **136,500–140,000** and **397,500–403,000**, and used `blastn -task blastn -dust no` (outfmt qstart qend sstart send length pident mismatch gaps bitscore evalue). Top hit:
```
qstart=971 qend=2188 sstart=3556 send=2339 length=1218 pident=99.589 mismatch=5 gaps=0 bitscore=2175 evalue=0
```
Correct translation to full original Flye `contig_3` **1-based inclusive**:
- **repeat A: 137,470–138,687**, forward coordinate direction,
- **repeat B: 399,838–401,055**, reverse orientation relative to A;
- **1,218bp, 1213/1218 matching nucleotides (99.589%), 5 substitutions, no gaps**.
- **Previously established Hybracter/Plassembler final truncation occurs between bases 138,677 and 138,678**, i.e. **inside repeat A, just 10bp before repeat A's end**.

The first IS-rich locus has predicted IS1389 transposase 137,545–137,808 and IS1404 137,826–138,647. The second IS-rich locus includes predicted IS1404 (399,878–400,699, reverse strand) and IS1389 (400,717–400,980, reverse). Thus not just shared protein annotations: **a substantial near-identical *inverted* DNA repeat spans the exact computational truncation breakpoint**. This is a major mechanistic clue suggesting IS-associated repeat alignment/assembly graph ambiguity and helps explain high-depth segment12 and the loss of non-anchor terminal DNA during Unicycler graph cleanup. It does **not** independently prove actual biological inversion, excision, ICE or prophage.

**Distinguish repeat orientation:** inversion of intervening sequence can be generated by recombination between inverted repeats; *simple excision* into a circle is more naturally associated with *direct* repeats. Alternative structures/heterogeneity must be demonstrated through molecule-level read-supported junctions; don't claim mobile-element activity from a near-perfect repeat pair.

**Next priority:** build an explicit strand-aware test for alternative structural haplotypes across both repeat copies and junctions using ONT reads, including **unique flanks** on both sides of both repeats. Detect primary/secondary/supplementary maps and compare read support for reference (Flye contig3) and inversion/excision candidate arrangements. Also check `geNomad` when database available for prophage/plasmid-specific functions, but repeat/junction ONT mapping is now stronger immediate mechanistic test.

Original submitted Hybracter files remain unchanged. Record this as a case of independent Illumina assembly exposing a ~139kb post-Flye truncation associated with an inverted IS repeat and post-bridging graph pruning, not a proved circular chromosome sequence omission or in vivo excision event.

## 30 December 2026: independent ONT read support for both 1,218bp inverted IS repeats

User mapped Hybracter-selected, filtered ONT reads
`ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2371_filt_trim.fastq.gz`
to **original unmodified Flye assembly of NCPPB2371** with `minimap2 -ax map-ont --secondary=no -t 8 | samtools sort`; indexed BAM:
`short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/ont_vs_original_flye.sorted.bam`.

A read-only CIGAR-aware *reference-span* audit of primary aligned reads (samtools `-F 0x904 -q 20`) required alignment spanning from ≥1,000bp before to ≥1,000bp after each inverted-repeat copy, counting distinct read names. Observed:
```
Repeat A: original Flye contig_3 1-based 137470..138687 -> 72 high-MAPQ spanning ONT reads
Repeat B: original Flye contig_3 1-based 399838..401055 -> 54 high-MAPQ spanning ONT reads
```
Both repeats are 1,218bp, 99.589% identical with five substitutions and occur in opposite orientations; the post-Flye truncation at 138677/138678 lies within copy A.

**Interpretation:** abundant ONT long molecules support the *original Flye* configuration across both repetitive junctions, in combination with the previously demonstrated Illumina-only assembly and approximate single-copy depth. This strongly supports both repeat-copy contexts and genuine omitted DNA. It **does not independently establish excision, inversion, phage/ICE identity or mixed molecular forms**, and MAPQ20 alone cannot exclude all repeat/mapping artifacts. The role of the repeat in triggering Unicycler's post-bridging anchor-pruning algorithm is biologically plausible but not formally observed in an instrumented run.

**Next experimental question:** Do any independent ONT reads support an alternative **inverted interval** between repeats A and B, or an excised circular junction/empty chromosome attachment site? Build candidate junction sequences derived directly from the Flye contig (preserving unique ≥2kb flanks), then competitively align reads for **reference vs alternative** junctions; count independent high-MAPQ molecules spanning *unique sequence on both sides* of each alternative join and characterize support from both ends. Remember inversion between inverted repeats requires two novel junctions, whereas excision into a circle requires appropriate attB and attP (typically direct-repeat-mediated) and attL/attR evidence. Source identity is unknown: do not classify the entire 424kb as a plasmid or the deleted prefix as a prophage on these reads alone. Preserve user-submitted FASTAs.

## 30 December 2026: ONT split-alignment and soft-clipping asymmetry at IS inverted repeat B

User searched `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/ont_vs_original_flye.sorted.bam` around each near-identical inverted repeat with `samtools view -F 0x104` (exclude unmapped and secondary, **but retain supplementary**). Each region includes 3kb flanks of a 1218bp repeat. A per-read name scan counted at least one supplementary alignment, ≥1000bp of CIGAR soft/hard clipping (S/H), and SA optional tags:
```
Repeat A contig_3:134470–141687:
  99 distinct mapped ONT names
  1 with supplementary alignment
  1 with >=1kb clipping
  1 with SA tag
  1 with both supplementary and clipping
Repeat B contig_3:396838–404055:
  78 distinct mapped ONT names
  4 with supplementary alignment
  28 with >=1kb clipping
  29 with SA tag
  4 with both supplementary and clipping
```

**Interpretation:** A marked asymmetry, with repeat B having much more clipping/SA evidence than repeat A, potentially reflecting a repeat-mediated structural variation or simply mapping complications near the distal IS locus. **DO NOT infer 28 independent inversion/excision molecules**, because clipped and SA-tagged read sets overlap and a CIGAR clipping event may arise from reference limitations, read ends, artifacts or mapping ambiguity. 72 and 54 previous MAPQ20 ONT reads spanning both repeat flanks remain strong support for the original Flye arrangement.

**Next decisive read-level test:** summarize each repeat-B read with clipping/SA tags and actual SA partner locus/strand (including mapping to contig_2 chromosome, contig_3 alternate repeat copy, contig_4), mapQ, CIGAR clip location and length, and count independent read names by partner. Then examine whether breakpoints cluster at repeat B and have consistent orientations. Consider capturing all supplementary alignments from the *whole BAM by read name* (not just reads whose supplementary alignments overlap the local genomic region) or parse each primary's SA:Z tag. To test inversion construct two alternative, uniquely flanked breakpoint junctions and require spanning ONT support for both. To test excision require attB and attP plus occupied-state junctions; geNomad annotation is useful but not dispositive.

## 30 December 2026 ~21:50 UTC: all 29 SA-tagged ONT reads near repeat B link to chromosome contig_2, NOT repeat A

User inspected 29 distinct read names with large clipping and/or `SA:Z:` tags from BAM reference region `contig_3:396838-404055`. **Every one of the 29 SA partner references is `contig_2`** (original Flye chromosome contig, 4,828,826bp). SA partner start positions concentrate at **`contig_2:1`** or near **4,803,765–4,827,665**, close to the opposite end of this reference. The `contig_3` local alignments are often very long (beginning at ~364kb up through ~404kb, spanning to its terminal 424,575bp) with a large trailing soft clip or supplementary alignment into contig_2. This means the 29 were **ascertained in a repeat-B window** but their actual split breakpoint may lie at the **end of contig_3**, NOT at repeat B. Do not claim local inversion at repeat B from this ascertainment. The partner associations are compelling candidates for *chromosomal attachment* of contig_3, potentially explaining why Flye labeled contig_2 noncircular and why Plassembler reported the 285,923bp contig3 suffix as plasmid1. However, these SA tags alone do **not** establish physical junction orientation, topology, integration/excision, or whether chromosome contig2 actually contains all this region.

**Immediate decisive analysis:** for every one of the 29 read names (and preferably all reads with `contig_3` → `contig_2` split alignments), extract *all* primary and supplementary alignments from the whole BAM by read name. Calculate reference-alignment start/end using CIGAR and query-alignment start/end using strand-aware clipping and read length. Summarize:
- `contig_3` endpoint aligned coordinate relative to 424,575
- `contig_2` endpoint aligned coordinate relative to 1 / 4,828,826
- query-coordinate adjacency, strand/orientation and gap/overlap for each partner
- distinct read names by unique junction class (contig3-end ↔ chr-start, contig3-end ↔ chr-end, etc.), including both sides of circular chromosome origin.
Require nonrepetitive uniquely aligned ≥1kb flanks on both joined molecules, same read IDs and consistent strand-aware order before claiming integrated region. Compare against source `contig_2` original Flye graph path (`-1,2,1`) and `contig_3` graph path (`3`); examine whether the chromosome end orientation is ambiguous due to circularization choice. **Critical scientific possibility:** the **entire 424,575bp contig3** could form a chromosome extension or alternate structural molecule, rather than an independent plasmid. This would turn previously 'plasmid-associated' deletion into a potential large chromosomal incompleteness. Still no evidence of subpopulation excision, ICE or prophage from Prokka transposase annotations; repeat IS copy A/B 1218bp inverted repeat remains real and well supported (72/54 spanning reads).

## 30 December 2026 ~23:03 UTC: 37 ONT SA-tag associations all reach exact end of original Flye contig_3

User audited ONT primary alignments from existing `ont_vs_original_flye.sorted.bam` overlapping original Flye `contig_3:396838-424575` and parsed SA tags pointing at original Flye chromosome `contig_2`:
```
('chromosome_start', contig3_reaches_end=True): 21 alignments
('chromosome_end_region', contig3_reaches_end=True): 16 alignments
```
All **37 listed contig_3 alignments** (MAPQ60) span precisely through the contig's terminal base **424575** despite starting at differing positions (364427–410851). The SA partner on chromosome starts either at base **1** or within its final ~30kb (**chr positions 4,813,765–4,827,665** out of 4,828,826bp), and has both plus and minus orientations. This strongly suggests significant physical contig3-end/contig2-terminal association; a substantial amount of the contig_3 sequence described as plasmid1 may actually adjoin the chromosome or reflect repeats at the chromosome end. However, **SA start positions alone are insufficient** to prove a *direct, correctly oriented junction*, and some associations may represent chromosome-terminal reference overlap or chimeric alignments. The count is 37 alignment observations; verify distinct read names before describing 37 independent molecules.

**Next essential verification:** parse both primary and SA CIGARs, compute chromosome reference **start and end**, read-oriented query-alignment start/end (including soft/hard clipping and strand), and measure consistent gap/overlap in read coordinates. Then classify which terminal chromosome end is *actually* being reached, check whether read pieces truly abut, and whether orientation is consistent. Distinguish candidate physical integration of contig3 into chromosome from artifactual circular chromosome reference-end alignments and from separate plasmid/cointegrate forms. Need also inspect contig3 *other* end and chromosome topology/terminal repeats before asserting full circular chromosome structure or genome re-release. The approximately 138677bp missing prefix remains unequivocally authentic ONT+Illumina-supported sequence, pruned via Unicycler non-anchor terminal graph cleaning; biological origin remains unresolved.

## 30 December 2026 ~23:03–23:30 UTC: 37 independently named ONT molecules have strand-aware near-adjacent contig3→chromosome split alignment; nearly uniform 11bp gap

User parsed both original Flye `contig_3` BAM primary CIGAR and `SA:Z` partner's CIGAR, accounting for strand-aware clipped query positions, aligned reference intervals, and supplementary chromosome endpoints. **37 unique read names** linked the `contig_3` exact terminal position **424575** to the original main Flye chromosome `contig_2` terminal sequence:
- **21** reads to chromosome **start**, `chr_rs=1`;
- **16** reads to chromosome **end**, mostly `chr_re=4828826` (one at 4828816).
- all 37 had near-adjacent query alignment pieces, **36 computed query gaps of 11bp, one 21bp**. `contig_3` primary MAPQ60, chromosome SA strands both signs.
- This is *much stronger* evidence than mere co-occurrence of SA tags for **physical contig3/contig2 adjacency**, but because both chromosome ends are represented in both mapping orientations, terminal repeat / rearrangement / circular-end mapping remains unresolved. **Do not automatically concatenate 424575bp to 4828826bp into a new chromosome or call all 138677bp 'confirmed missing chromosomal sequence'.**
- Uniform 11bp differences may reflect an actual unrepresented junction of ~11bp (or, less likely, CIGAR clipping method artifact); verify the exact raw read bases in those gaps and consistency across reads.

**Highest-priority immediate validation:** inspect original Flye `contig_2` first/last ~30kb for duplications/inverted repeats or shared termini (Flye graph path `-1,2,1`, circ=N); use `minimap2 -x asm10 -c` on chromosome terminal windows, then extract read-level 11bp gap sequence from the 37 ONT read names (use appropriate strand-aware read coordinates and full primary SEQ, or upstream FASTQ if hard-clipped), calculate consensus and aligned query-gap distribution; include CIGAR and mapping quality checks and a single-molecule example alignment. Only after confirming topology should an assembly plan be proposed.

**Biological hypothesis remains open:** a chromosome-associated insertion/deletion, plasmid integration or mobile element could create complex junctions; however 1218bp inverted IS repeat near deleted boundary + Prokka transposases do not themselves prove active excision/ICE/prophage. Distinguish post-Flye Unicycler pruning mechanism from true biological structural polymorphism.

## 30 December 2026 late: substantial reverse-complement chromosome-terminal alignment changes interpretation of contig3 junction reads

User extracted **first 30,000bp** and **last 30,000bp** of original NCPPB2371 Flye chromosome `contig_2` (length 4,828,826bp), aligned latter (query) to former (target) with `minimap2 -x asm10 -c`. PAF:
```
chromosome_last_30kb 30000 19865 30000 - chromosome_first_30kb 30000 0 8931 8931 10135 60
```
Translation to full original Flye chromosome **1-based inclusive**: reverse-strand query last-window bases **19,866–30,000** = chromosome **4,818,692–4,828,826**, aligned to first-window bases **1–8,931**. This is an **approximately 10kb reverse-complement terminal homology**, but **do not describe it as 10kb of 100% identity**; the 8,931 matches out of a 10,135bp alignment span imply ~88.1% raw matching fraction, with likely large gap(s) or another complex mapping event. Inspect `cg:Z:` CIGAR / `cs` to resolve exactly which aligned sequence and gap(s) underlie the result; MAPQ60 does not establish unique mapping in a 2-window-only reference.

This terminal homology may explain why 37 ONT alignments with the terminal base of `contig_3` have SA partner on **either** original chromosome start (21) or end (16), and in both strands. The 37 same-read contig3-to-chromosome associations remain biologically important, with nearly uniform 11bp query gap, but two SA endpoint classes could result from **one unresolved shared terminal structure**, not two independent integration sites. Further, chromosome `contig_2` Flye graph path `-1,2,1` and `circ=N` are consistent with complex terminal topology, though no topology is yet proven.

**Next high-value read-only test:** inspect PAF field13+ `cg:Z` and optional `cs` to characterise 10kb terminal hit, then compare `contig_3` terminal ~30kb directly to **both** chromosome terminal windows (both strands) with `minimap2 -x asm10 -c`. Clarify if the 37 reads represent actual novel chromosome-contig3 junctions after discounting shared terminal repeat. Also extract per-read the common 11bp interval using original read sequence and strand-correct query coordinates to determine if they encode a real bridging sequence, rather than assume automatic physical chromosomal integration. Consider alternatively mapping ONT to candidate joined structures in both plausible orientations and evaluating unique-flank spanning molecule counts; do not alter submitted genome.

## 30 December 2026 late: terminal chromosome repeat is 6,121M+1,204I+2,810M; contig3 mainly shares short IS repeats with chromosome

User examined detailed PAF between original Flye chromosome `contig_2` first and last 30kb:
```
chromosome_last_30kb 30000 19865 30000 - chromosome_first_30kb 30000 0 8931 8931 10135 60 NM:i:1204 cg:Z:6121M1204I2810M
```
Interpretation: reverse-complement alignment consists of **6,121bp matching block + 1,204bp insertion in the last-30kb query + 2,810bp matching block**. **All 8,931 reference-aligned bases match**, as `NM=1204` is entirely explained by the 1,204bp insertion; the earlier phrase implying 88% mismatched/low identity was misleading. On first 30kb chromosome the alignment covers t0..8931, and on the last 30kb q19865..30000 (reverse). The matching inverted chromosome termini plus insertion strongly confound split alignment classification at chromosome boundary.

User also aligned original full `contig_3` (424,575bp) against Flye chromosome `contig_2` (4,828,826bp) with `minimap2 -x asm10 -c -N20`:
- most significant nontrivial isolated match `contig3[197546:199534]` ↔ `contig2[2174631:2176631]`, +, **1945/2000 (97.25%)**, MAPQ60;
- numerous ≈1203–1237bp high-identity IS repeat hits from `contig3[42276:43513]`, `[137474:138681]`, `[399843:401051]` into diverse chromosome loci, often MAPQ0 (repetitive);
- `contig3[401048:401970]` ↔ `contig2[4821501:4822423]`, reverse, **922/922**, MAPQ60, near chromosome terminal region;
- `contig3[168719:169794]` ↔ `contig2[4472420:4473495]`, reverse, 1075/1075, MAPQ2.
No long unique collinear shared region covering tens of kb; short repeats confound apparent contig3/chromosome relationships. The unusual near-contig2-terminal 922bp hit deserves precise examination as it may be associated with the junction-supporting ONT read alignments.

**Critical interpretation:** Earlier 37 ONT molecules linked the very end of contig3 to chromosome reference start/end with mostly apparent 11bp query gap. With near-identical **inverted** chromosome termini, these may be alternative mappings of the same physical junction, a genuine molecule linking chromosome and separate replicon, or partly an **alignment artefact** caused by chromosome reference termini; their **CIGAR/SA gap of 11bp across 36 reads is unusually invariant and must be checked against actual read bases**, with hard/soft-clip orientations carefully handled. Neither genome integration nor excision is established. Specifically DO NOT assume all the 138,677bp region is a missing section of a completed circular chromosome solely because of the SA associations. Flye primary contig2 circ=N; Hybracter circular chromosome classification does not prove full structure.

**Recommended next step:** inspect nucleotide-level primary/SA alignments for a representative small group of reads and extract junction 11bp sequence directly from original ONT reads (accounting for strand and hard clipping), test whether identical motif and consistent adjacency. Then consider explicit joined-reference competitive alignment plus coverage of chromosome terminals and contig3 extremes. Site near chromosome 4,821,501–4,822,423 with exact 922bp identity to contig3 401,049–401,970 is a potential local repeat, **not** proof of contig3 end joining. A later comprehensive Flye vs final Hybracter scan remains high priority.


## 31 December 2026: identical 11bp sequence in all 37 ONT contig3-end/chromosome-terminal junction reads

User extracted the intervening query sequence between primary contig_3 alignments ending at base 424575 and supplementary contig_2 alignments, normalizing both CIGAR-derived query intervals to the contig_3 alignment orientation and accounting for hard clipping. Source BAM remains `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/ont_vs_original_flye.sorted.bam`; user saved per-read output as `contig3_junction_sequences.tsv` in the same directory.

| Query gap | Sequence in contig_3 orientation | Distinct ONT names | Both alignment MAPQ >=20 |
|---|---|---:|---:|
| 11bp | `ACACGGGGTTC` | 36 | 22 |
| 21bp | `ACACGGGGTTCAGCCAGCGTG` | 1 | 1 |

All **37/37** independent read names contain the same initial 11 bases. The exceptional 21bp interval belongs to read `0e814eb9-1820-40b3-8d13-28373c39cba6`, whose reverse-oriented supplementary alignment contacts contig_2 base 4828816, ten bases short of its terminal base 4828826; the ten additional gap bases may therefore represent unaligned terminal chromosome sequence (verify against reverse complement of the last ten reference bases before concluding). 21 reads contact chromosome start in the same orientation relative to contig_3; 16 contact the chromosome end region in the opposite orientation. The inverted terminal homology means these are not necessarily distinct physical junctions. Some chromosome alignments extend well beyond the homologous terminal tract; explicitly quantify unique-flank evidence on each arm.

This is compelling evidence of a recurrent nucleotide-level junction involving the contig_3 end and chromosome-terminal sequence, rather than randomly clipped read ends. It does not establish that contig_3 is integrated in every molecule, that both chromosomal attachment sites exist independently, or that the 11 bases are absent from every assembly (alignment boundary effects remain possible). Do not edit any submitted genome or assign plasmid/ICE/prophage identity on this evidence alone.

**Next:** inspect the opposite original Flye contig_3 end (base 1), including primary and supplementary contig_3 alignments and SA partners to any contig. Normalize query intervals to contig_3 strand, test adjacency at its left end, report distinct read names and partner orientation/coordinate/MAPQ, and distinguish potential chromosome attachment from contig_3 self-circularization or unresolved repetitive endpoints. Quantify chromosome-terminal alignments extending beyond the shared 8,931/10,135bp inverted terminal segments into unique flanks. Check the exceptional 21bp sequence against chromosome terminal bases and later use uniquely flanked candidate junction references and Illumina mapping before any proposed assembly reconstruction. Absence of split reads at the other end is not proof of absence of a connection.


## 31 December 2026: both ends of original Flye contig_3 are supported by chromosome-terminal ONT junctions

User audited `contig_3:1-30000` in `ont_vs_original_flye.sorted.bam` with samtools `-F 0x104` (retain primary and supplementary, omit unmapped/secondary). Query coordinates of primary/supplementary alignments were normalized to contig_3 orientation. Of 73 distinct read names whose contig_3 alignment began within 100bp of base 1, **all 73** had a near-adjacent SA partner on contig_2; **58** had MAPQ >=20 on both segments. In the supplied output all contig_3 alignments start precisely at base 1, and all query gaps are exactly **10bp**. Chromosome contacts are at base 1 (opposite orientation relative to contig_3) or 4,828,826 (same orientation); several alignments on each side extend substantially beyond the shared inverted chromosome termini. No additional partner contig or contig_3-to-itself junction was reported by this left-end scan. Output: `short-read-first/plasmid-candidates/NCPPB_2371/mobile_element_analysis/contig3_left_junctions.tsv`.

Together with the 37 right-end junction read names (23 MAPQ >=20 on both segments; consensus gap prefix ACACGGGGTTC), the results strongly favor chromosome-associated DNA rather than a simple independent circular plasmid interpretation. This does not prove a single invariant circular genome topology or the absence of a minor separate form. Exact read counts at the two ends are not directly comparable because their previous ascertainment filters differed (right primary-only, left primary+supplementary).

**Next discriminating test:** classify the four contig_3-end x contig_2-terminal-arm combinations using both existing TSVs; require MAPQ >=20 and chromosome alignment extending >=1kb past shared terminal homology (first 8,931bp and last 10,135bp, respectively). This is a conservative positional proxy for unique flanking sequence, not proof of uniqueness; validate continuous alignment/read coverage and flank uniqueness. If both chromosome arms are independently supported at both contig_3 ends, alternative orientations/structural haplotypes (e.g. inversion of one segment between inverted repeats) become a testable hypothesis, rather than merely ambiguous repeat-end mapping. If one complementary pair dominates after unique-flank filtering, a simple single-orientation chromosome is more plausible. Extract 10bp left junction gap bases normalized to contig_3 orientation from full primary read sequence (supplementary records may be hard-clipped); compare with reference terminal sequence and validate against Illumina reads. Inspect Flye repeat graph and candidate junctions before any assembly reconstruction. Preserve submitted FASTAs unchanged.


## 31 December 2026: all four terminal junction classes retain beyond-repeat ONT support

User quantified distinct read names from the left/right junction TSVs with both segment MAPQ >=20 and chromosome reference span extending beyond the known inverted terminal homology (first 8,931bp; last 10,135bp). Results in `mobile_element_analysis/junction_flank_support.tsv`:

| Contig_3 end | Contig_2 arm | All | Both HQ | HQ >=1kb beyond repeat | HQ >=5kb | HQ >=10kb |
|---|---|---:|---:|---:|---:|---:|
| left | chr_start | 31 | 20 | 20 | 12 | 7 |
| left | chr_end | 42 | 38 | 32 | 27 | 18 |
| right | chr_start | 21 | 12 | 10 | 5 | 0 |
| right | chr_end | 16 | 11 | 7 | 0 | 0 |

All four combinations have support at the 1kb threshold. The complementary left→chr_end / right→chr_start combination has stronger support, especially at 5kb. Three combinations retain support at 5kb and both left combinations at 10kb. The fourth has weaker but nonzero support at 1kb. These are reference-span proxies, not verified uninterrupted unique-flank alignments, and the initial left/right read ascertainment differed. Counts are not population allele frequencies. A simple explanation based only on ambiguous alignment confined inside the previously identified terminal repeat appears insufficient; alternative orientations/structural haplotypes remain plausible but require direct competitive remapping, unique sequence checks, and full molecule-level evidence. Do not assert biological inversion as established.

User also checked the additional ten bases in exceptional 21bp right-gap read `0e814eb9-1820-40b3-8d13-28373c39cba6`. Original chr last ten bases = TATGTCGGCT; reverse complement = AGCCGACATA; observed extra gap sequence = AGCCAGCGTG. **Not an exact match** (four matching initial positions, then a difference-rich tail; do not label as an exact chromosome-terminal continuation). One read is insufficient evidence for a distinct insertion; sequencing/alignment differences or local polymorphism remain possible. The 11bp consensus prefix remains supported by all 37 reads.

Next extract left 10bp motif from full primary read SEQ including reads for which contig_3 is supplementary, expressing sequences in contig_3 orientation. Then construct four junction hypotheses using adequate chromosome-arm and contig_3 flanks plus consensus junction sequences, competitively map ONT reads and evaluate continuous unique-flank alignments; validate local junctions independently against Illumina reads/Unicycler assembly, noting short reads cannot by themselves phase across the long inverted repeat. Inspect Flye graph before assembly changes. Preserve original submitted sequences.


## 31 December 2026: left junction consensus is the reverse complement of the right motif minus one base

User extracted full primary BAM SEQ for the left-end junction reads, transformed to contig_3 orientation when primary and contig_3 alignment strands differed, and computed the intervening query bases from CIGARs. Output `mobile_element_analysis/contig3_left_junction_sequences.tsv`:

| Gap | Motif (contig_3 orientation) | Distinct reads | Both MAPQ >=20 |
|---|---|---:|---:|
| 10bp | GAACCCCGTG | 72 | 58 |
| 10bp | GAATCCCATG | 1 | 0 |

The 72/73 consensus motif is particularly striking: reverse complement of right junction consensus `ACACGGGGTTC` is `GAACCCCGTGT`, i.e. precisely the left 10bp motif followed by T. This almost exact inverted relationship suggests a shared terminal sequence/repeat boundary, consistent with the chromosome-terminal inverted homology. Inspect adjoining bases in the original Flye contigs to see whether the 1bp length difference is an alignment-boundary effect. The one low-MAPQ discrepant left motif is not sufficient evidence for another haplotype.

Next build four *test-only* junction sequences with 50kb flanks: (A-left) chr end + GAACCCCGTG + contig3 start; (B-left) reverse complement chr start + GAACCCCGTG + contig3 start; (A-right) contig3 end + ACACGGGGTTC + chr start; (B-right) contig3 end + ACACGGGGTTC + reverse complement chr end. Use ONT reads competitively against all four candidates, retaining secondary hits in PAF for comparison. Require uninterrupted candidate alignments crossing both junction and homologous terminal tract and reaching >=1/5kb into chromosome-arm flank and >=2kb into contig3; screen long indels and inspect alternative alignments. Candidate mapping is independent of the original split-alignment classification but uses the same ONT reads; independent Illumina junction support remains a subsequent test. Reevaluate alternate structures and Flye graph before any proposed assembly updates. No changes to submitted sequences.


## 31 December 2026: competitive junction remapping supports both complementary configurations; investigate replication-axis location

User verified original contig_3 begins TTGGCCT...; `GAACCCCGTG` + its first T is exactly `GAACCCCGTGT`, reverse complement of right motif `ACACGGGGTTC`. The one-base gap difference is therefore consistent with how the reference alignment boundary was chosen.

User created four junction candidates (50kb flanks each, motifs as previously specified, total 400,042bp) and mapped all 13,017 filtered ONT reads with minimap2 2.24-r1122 `-x map-ont -c --secondary=yes -N 10`. PAF and summary `mobile_element_analysis/ont_vs_candidate_junctions.paf` and `candidate_junction_support.tsv`. All passing counts below were continuous single candidate alignments without any >100bp insertion/deletion in the specified interval and primary MAPQ >=20:

| Candidate | >=1kb chromosome flank beyond shared terminal homology | >=5kb beyond |
|---|---:|---:|
| A_left (chr end -> contig3 start) | 31 | 26 |
| A_right (contig3 end -> chr start) | 36 | 31 |
| B_left (RC chr start -> contig3 start) | 19 | 11 |
| B_right (contig3 end -> RC chr end) | 19 | 11 |

Both complementary configurations have compelling molecule-level local junction support. A is more frequent among qualifying alignments, but not an unbiased population frequency. The same ONT reads were reused, so this is an alternative mapping method, not independent sequencing; the full 424kb segment was not phased end-to-end by individual reads. Local junction evidence is compatible with alternate orientations of contig_3 relative to contig_2; further exclude mixed strains/other topologies/artefacts and independently test junctions with Illumina. Do not claim biological reversibility, excision, or function.

User specifically asks whether the candidate inversion is opposite oriC, citing Kojic et al. (2020), *Microbiological Research* 241:126583, doi:10.1016/j.micres.2020.126583 (PMID 32919223). That paper documented inversion boundaries in homologous prophage-like repeats on opposite replichores and an inversion asymmetric about the origin–terminus axis; a valuable mechanistic precedent, not evidence of the mechanism here. The candidate inversion boundaries now implicated are near the original contig_2/contig_3 terminal junctions, not automatically the internal 1,218bp IS pair or post-Flye deleted-prefix boundary.

**Next:** annotate the original entire Flye FASTA (or locate verified dnaA coordinates from existing annotations and map them back to original contig_2/3). Prokka v1.15.6 available in `prokka_env`; existing contig3-only annotation does not locate oriC on contig2. Identify dnaA and ori-neighbourhood (dnaN, recF, gyrB where applicable), confirm via cumulative GC skew and ideally oriC/dif context or reference synteny; dnaA alone is only a proxy. A provisional test-only arrangement A = contig2 + 10bp left motif + contig3 + 11bp right motif has length 5,253,422bp, ignoring other contigs and assuming no additional duplicated/unrepresented bases; contig3 midpoint ~5,041,124 (1-based), its geometric opposite ~2,414,413 on contig2. If oriC lies near that coordinate, candidate inversion is approximately terminus-centered. If oriC lies elsewhere, quantify asymmetry/circular distances to both boundaries. Do not assume Flye coordinate 1 is oriC nor modify submitted sequences.


## 31 December 2026: dnaA and conserved replication-gene neighbourhood locate candidate inversion across the opposite-origin region

User annotated complete original Flye assembly with Prokka (v1.15.6 environment; successful in 2.37 min, outputs `mobile_element_analysis/prokka_original_flye/NCPPB2371_Flye.gff` etc.) and identified four contiguous replication-neighbourhood genes on contig_2, all reverse strand (1-based inclusive):

| Gene | Start | End | Strand |
|---|---:|---:|---|
| gyrB | 2566071 | 2568515 | - |
| recF | 2568630 | 2569736 | - |
| dnaN | 2570785 | 2571885 | - |
| dnaA | 2572162 | 2573490 | - |

Transcriptional order dnaA–dnaN–recF–gyrB supports the replication-origin neighbourhood. Using dnaA midpoint 2,572,826 as an **approximate oriC proxy**, candidate A length 5,253,422bp predicts its geometric antipode at 5,199,537bp. In candidate A the contig_3 segment occupies 4,828,837..5,253,411 (1-based inclusive), placing this antipode **inside contig_3**, at original contig_3 base 370,701, ~370.7kb from its left boundary and ~53.9kb from its right. The candidate inversion midpoint 5,041,124 is ~158.4kb from the geometric antipode. Thus a terminus-region-spanning but asymmetric inversion is a strong positional hypothesis, intriguingly analogous to Kojic et al. (2020), DOI 10.1016/j.micres.2020.126583. Do not equate geometric antipode with experimentally established ter or assert precise breakpoints inside the shared homologous repeat. Both proposed configurations are still test-only; no assembly changes.

Next calculate windowed GC skew and cumulative G-C excess for both provisional configurations, rotated at dnaA midpoint. Arrangement A = contig2 + left motif + contig3 + right motif; B = contig2 + RC(right motif) + RC(contig3) + RC(left motif). Compare skew polarity and extrema relative to estimated ori/ter and contig3 boundaries; consider dif site and comparative reference synteny to refine replication terminus, and independently validate local junctions with Illumina. Original sequence versions remain intact.


## 31 December 2026: GC skew transition maps to same locus in both alternative orientations; configuration B has more balanced putative replichores

User produced `mobile_element_analysis/candidate_gc_skew.tsv` and `candidate_gc_skew.pdf`, using 10kb nonoverlapping windows rotated at dnaA midpoint (original contig_2 base 2,572,826). Reviewed both uploads: 1,052 records (526 windows per configuration, including final partial window), length 5,253,422bp each. Both have strong positive skew on first stable replichore and negative on second, with cumulative G-C maximum inside contig_3 in both.

| Metric | A | B |
|---|---:|---:|
| Cumulative G-C max distance from dnaA | 2,410,000 | 2,530,000 |
| Maximum cumulative G-C | 38,507 | 40,296 |
| Geometric antipode distance from dnaA | 2,626,711 | 2,626,711 |
| Peak offset from antipode | 216,711 | 96,711 |
| Opposing arc length | 2,843,422 | 2,723,422 |
| Total G-C excess | -3,696 | -342 |
| Whole sequence GC skew (G-C)/(G+C) | -0.001084 | -0.000100 |
| Approximate original contig_3 boundary coordinate corresponding to peak (A forward/B reverse) | 153,989 | 150,587 |

Linear detrending by subtracting the total G-C imbalance distributed over sequence length does not change either peak window. Both extrema correspond within 3.4kb on original contig_3, finer than the 10kb window resolution, and are roughly 12–15kb downstream of post-Flye truncation at contig_3 base 138,677. Thus the skew transition tracks the same underlying sequence region during its reversal; alternative configuration B places it 120kb closer to geometric antipode, producing putative replichore lengths 2.530/2.723Mb (vs A 2.410/2.843Mb). B has near-zero global G-C excess, consistent with more balanced strand compositional bias. However A has greater ONT local junction support, and these are sequence-composition proxies rather than observed replication termination, differential fitness, ancestral orientation, or population frequencies. Both orientations can be recent/ongoing relative to long-term GC skew and no biological reversibility yet demonstrated. Actual dif/ter locus should be refined; the association with the prior IS/truncation boundary remains spatial only.

Next inspect the original contig_3 neighbourhood ~130–175kb, use confirmed closely related Xanthomonas dif site/reference synteny to test the ~150–154kb GC-skew transition, and independently test nucleotide-level junctions with Illumina reads. Short reads cannot phase across the ~10kb terminal repeat by themselves. Preserve submitted assemblies and separate sequence-recovery benefit from structural-diagnosis and polishing outcomes.


## 31 December 2026: hypothetical-protein block near GC-skew transition and experimentally characterized Xanthomonas dif reference

User inspected original Flye contig_3 Prokka GFF CDS overlapping 130–175kb. The IS3 transposase annotations at 137545..137808 and 137802..138647 immediately precede truncation boundary 138677. All **31 consecutive CDS N2371F_04229 through N2371F_04259** (138763..162312, ~23.55kb) are annotated hypothetical proteins, including both approximate GC-skew peak coordinates (~150–154kb). An apparent 1,900bp gap between annotated CDS at 156550 and 158451 merits inspection for noncoding features, but a CDS-only listing cannot establish it is devoid of other features. IS1595 transposase annotated at 168812..169774. This is a poorly characterized region, not demonstrated prophage, ICE, or dif; do not infer function from annotations alone.

Relevant published experimental reference: Yen et al. (2002), *Applied and Environmental Microbiology* 68:2924–2933, DOI 10.1128/AEM.68.6.2924-2933.2002 (PMID 12039751). Fig. 6 reports X. campestris pv. campestris 17 dif 28bp sequence **ACTTCGCATAATGTATATTATGTCAGAA** (11bp/6bp/11bp arms/core/arm). Authors mapped dif approximately opposite oriC and characterized minimal oriC in the 273bp dnaA–dnaN intergenic interval. NCPPB2371 has a 276bp dnaA–dnaN gap (contig2 2571886..2572161, both genes reverse-strand), a better presumptive oriC interval than dnaA midpoint; difference ~0.8kb is negligible at current 10kb skew resolution. Kono et al. (2011), BMC Genomics 12:19, DOI 10.1186/1471-2164-12-19, provides supplementary genome-wide predicted dif sequences and notes dif localization need not exactly coincide with replication termination.

Next scan the complete original Flye assembly (all contigs, both strands, exact and near matches) using Yen Fig. 6 reference motif, without preselecting the GC-skew region. Report 1-based positions and mismatches; evaluate genome-wide uniqueness, conserved XerC/D half-sites and core, intergenic context, and synteny from close reference genomes. A match near predicted skew transition would support chromosome dimer resolution site identification, not prove exact fork-meeting position or recombination mechanism. No changes to any assembly.


## 31 December 2026: unique genome-wide near-match to published Xanthomonas dif motif lies in inferred termination region

User scanned all original Flye contigs on both strands for 28bp matches to experimentally characterized X. campestris 17 dif (Yen et al. 2002 Fig. 6), using five exact seeds to exhaustively enumerate windows with <=4 substitutions (no indels). Exactly **one** match reported in `mobile_element_analysis/dif_site_candidates.tsv`: contig_3 143694..143721, minus strand, `ATTTCGCATAATGTATATTATGTCAAGG`, four substitutions vs `ACTTCGCATAATGTATATTATGTCAGAA`. Core TGTATA is identical (6/6); first 11bp half-site 10/11, second 8/11; mismatches at motif positions 2,26,27,28. Candidate is situated in 612bp interval between CDS N2371F_04234 (142879..143181, -) and N2371F_04235 (143794..144132, +), so apparently intergenic between divergent hypothetical CDS (verify other features). About 5kb downstream of omitted-prefix boundary 138677, and ~6.9–10.3kb before the two projected GC-skew maxima on original contig_3. This is compelling sequence/context evidence for a **putative chromosomal dif site**, not experimental functional proof or proof of exact fork convergence.

Refined presumptive oriC midpoint 2,572,023.5 (dnaA–dnaN interval). Candidate dif midpoint 143,707.5 on contig3. Provisional A maps dif to 4,972,543.5 -> clockwise 2,400,520 bp and opposite arc 2,852,902bp (226,191bp deviation from geometric antipode). Provisional B maps to 5,109,705.5 -> clockwise 2,537,682 and opposite arc 2,715,740bp (89,029bp deviation). These values are consistent with GC-skew evidence for asymmetric terminus-spanning inversion and more balanced B, despite stronger local ONT junction support for A. No direct demonstration of biological reversibility or ancestry.

Next verify candidate dif and flanking context in independent Illumina-only Unicycler assembly and locate it in final Hybracter assembly (especially plasmid-associated 285,923bp contig3 suffix previously retained). If reported on a plasmid contig, that is additional evidence of possible chromosome/plasmid misclassification, not conclusive alone. Compare motif to homologous sites of closely related Xanthomonas reference strains and validate local junctions with short reads; motif search is limited to one reference and <=4 substitutions, not comprehensive dif-family prediction. Preserve submitted FASTAs.


## 31 December 2026: independent Illumina assembly corroborates putative dif; Hybracter labels its sequence plasmid00001

User ran `seqkit locate -p ATTTCGCATAATGTATATTATGTCAAGG` on three assemblies. Exact unique minus-strand hit in each:
- original Flye `contig_3` 143694..143721;
- independent Illumina-only Unicycler `29` 5017..5044;
- final Hybracter `plasmid00001` 5017..5044.

The identical sequence and offset (143694 - 138677 = 5017) support the previous direct alignment of the retained suffix and demonstrate that the **putative chromosomal dimer-resolution site is on a Hybracter plasmid-labelled noncircular contig**. This is additional evidence of chromosome/plasmid misclassification when interpreted with both complementary ONT junction pairs, GC skew and single-copy-like depth. The motif alone does not prove chromosome identity or its function; complete structural phasing and independent local junction validation remain pending. The exact motif is corroborated by de novo Illumina assembly, not merely short-read polishing.

User's hypothesis about size-dependent classification is consistent with Plassembler's documented method (https://plassembler.readthedocs.io/en/stable/method/; Bouras et al., 2023, Bioinformatics, doi:10.1093/bioinformatics/btad409): contigs longer than the specified chromosome length threshold are classified as chromosomal, while smaller contigs enter the putative plasmid partition. It is not simply a largest-contig-only heuristic, and not every resulting smaller contig necessarily represents a biological plasmid. Confirm the actual threshold/version from this run's logs rather than assuming default. NCPPB2371 Flye contig2 was noncircular (4,828,826bp), yet classified as chromosome; contig3 424,575bp classified in plasmid workflow, which reconstructed retained 285,898bp suffix (final contig 285,923bp) and lost 138,677bp prefix during 005→006 internal Unicycler graph cleanup. Distinguish size-based initial classification/partitioning from the downstream sequence-loss mechanism, not an Illumina sequencing deficiency or post-polishing loss.

**Broader study:** systematic original-Flye-to-final-Hybracter comparison across all evaluable completed hybrid assemblies, separately quantify omitted sequence intervals and chromosome-to-plasmid assignment red flags (original linear Flye components and length threshold, final noncircular plasmid, copy depth near 1, chromosomal marker/dif neighbourhood, comparative synteny, ONT junction support, Illumina-only confirmation). Include all eligible rather than selecting on detected discrepancy, and avoid presuming plasmids are false solely from size or noncircularity. NCPPB2371 is a strong demonstration that independent short-read assembly can diagnose sequence loss and misclassification in a workflow already using Illumina data. Preserve all original submitted FASTAs and consider evidence-backed versioned corrections only after topology validation.


## 31 December 2026: plan a representative configuration-A assembly update for NCBI and a separate inversion study

User requests a revised NCPPB 2371 assembly for update of existing NCBI submission, representing one conservative chromosome orientation and documenting both alternatives in a paper rather than duplicating the inverted segment. Provisional selection: configuration A, supported by 26 and 31 high-MAPQ continuous ONT junction reads with >=5kb beyond terminal homology versus 11 and 11 for B. Do not treat counts as unbiased haplotype frequencies or infer reversibility/ancestry; B has more balanced replichore lengths but less local ONT support in this assay.

Added `scripts/reconstruct_ncppb2371_candidate.py` (commit b3466aa66fc9f261c02ab9d7a3ca83c2e112ca82), syntax checked and tested with synthetic length-matched sequences for expected lengths, rotation coordinates and refusal to overwrite. Not executed against actual server input yet. Constructs original Flye contig_2 (4,828,826bp) + GAACCCCGTG (10bp) + contig_3 (424,575bp) + ACACGGGGTTC (11bp), total 5,253,422bp. Retains existing final Hybracter plasmid00002 (51,767bp) unchanged *provisionally*; two-sequence total 5,305,189bp. Excludes former plasmid00001 as separate sequence since its sequence is represented within the reconstructed chromosome. Test-only FASTAs unrotated and rotated at dnaA–dnaN intergenic midpoint to place both joins inside mapping reference; manifest records SHA256 input/output, source intervals, junction sequences and coordinates. No declared circularity, polished status, or NCBI submission readiness. New output directory only; original submitted and Flye files remain unchanged.

Run:
```bash
cd ~/PROJECTS/02_assembling-bacterial-genomes
git pull --ff-only
conda activate trycycler_env
python3 scripts/reconstruct_ncppb2371_candidate.py \
    --flye ncppb-dec-26/hybracter-hybrid/processing/assemblies/NCPPB_2371/assembly.fasta \
    --hybracter ncppb-dec-26/hybracter-hybrid/FINAL_OUTPUT/complete/NCPPB_2371_final.fasta \
    --out-dir short-read-first/plasmid-candidates/NCPPB_2371/reconstruction_A_v0
```

Validation before release: compare all original Flye/final components and independent Illumina contigs against candidate; confirm recovery of omitted prefix, no unintended duplication, chromosome integrity, repeat tract and both junction consensus/base support, both junctions in A, verify plasmid00002 circular closure, sequence content vs original contig4 and independence from chromosome (do not discard unexplained original contig4 bases without checking). Map all ONT and Illumina reads competitively including plasmid candidate; evaluate coverage/discordance and alternative orientation-specific alignments without enforcing every read onto A. Re-polish representative chromosome with Illumina using conservative methods, inspect changes near joins and repeats, preserve all stage FASTAs and review ONT alternative haplotype, orient at dnaA only after validation; CheckM2/GTDB-Tk QC and contamination/FCS checks; retain raw data and original submission. Confirm original NCBI accession(s), BioSample/BioProject and public status before requested sequence update; NCBI Genome Submission Portal offers update to existing genome, not new unrelated record (https://www.ncbi.nlm.nih.gov/genbank/wgs_update/). No upload/submission performed. A later manuscript can make alternative junction evidence assessable via exact test sequences, read IDs/coverage, quantitative GC skew and putative dif, without duplicating sequences in the representative GenBank record.


## 31 December 2026: Configuration-A reconstruction generated on server; BioSample exists, first assembly status to be confirmed

User ran repository reconstruction script successfully after fast-forward to b227694. Output directory `short-read-first/plasmid-candidates/NCPPB_2371/reconstruction_A_v0`. Manifest confirms 5,253,422bp candidate chromosome + 51,767bp unchanged provisional plasmid00002 = 5,305,189bp, zero Ns in both; reconstruction uses original c2 + 10bp motif + original c3 + 11bp motif. Mapping rotation cut after original c2 base 2,572,023. Rotated join intervals (0-based half-open): left 2256803..2256813; right 2681388..2681399. Output SHA256: unrotated b26c0e804f18a72aaae0a6c3ec8f107c20278b1c81771c23c76f566510ae8b27; mapping d038a2fdc4f7f5f4e9185d872230f96e0784c50b84093198179a652578f8e17b. Inputs Flye SHA256 59a87b5adb23c451c739316583132868a0ee45c0353b49ccb7340dd72b781a06, Hybracter df3090a07244c9d37364bec1ff7f6b8ae4bbdfe6922f03047f72097180faa37f. No polishing and no NCBI submission yet.

User reports they do not think they already submitted NCPPB 2371 assembly. Screenshot shows NCBI BioSample **SAMN66384710**, BioProject **PRJNA1437458**, SRA sample **SRS32106807**, organism *Xanthomonas euvesicatoria* pv. *amorphophalli*, pathotype strain NCPPB 2371; sample name 2371. No Assembly link visible in screenshot; web search found no matching public genome and direct BioSample/Assembly query unavailable via retrieval. Absence of public result does not establish absence of a private/pending submission. Check NCBI Genome Submission Portal for pending records before submission; if no prior submission, **submit validated candidate A as first version**, using existing BioSample/BioProject, rather than deliberately releasing erroneous Hybracter output or requesting an update. Preserve original pipeline output and checksums locally for study.

Next compare source assemblies to candidate rotated reference via minimap2 asm5, report union of query coverage and target assignment, with split matches expected from reference rotation. Specifically original contig4 (~101,833bp) vs provisional circular 51,767bp plasmid: align to doubled plasmid sequence for possible repeated/circular redundant representation; do not assume redundancy until observed. Independently ensure candidate represents Illumina-only contigs 22/28/53 previously lost, and final plasmid00001 lies in candidate chromosome. Then map ONT and Illumina read alignments, assess junction support and depth, verify plasmid closure and independence, polish and QC. No submission performed.


## 31 December 2026: provisional configuration-A assembly sequence-content audit succeeds

User ran seqkit and minimap2 2.24-r1122 asm5 comparisons to `reconstruction_A_v0/candidate_A_for_mapping.fasta`. Candidate contains two sequences, 5,305,189bp total, no gaps, N50 5,253,422, GC 64.85%. PAFs in reconstruction directory. Original Flye contig_2 fully accounted for in two exact MAPQ60 alignments due rotation (2,572,023 + 2,256,803bp); contig_3 fully exact 424,575bp MAPQ60 to chromosome [2256813,2681388) rotated. Original contig_4 101,833bp fully accounted for by three reverse-strand alignments to 51,767bp plasmid candidate: query [0,4340), [4340,56107), [56107,101833) -> target [0,4340), [0,51767), [6041,51767), respectively; all MAPQ60, middle and first exact, last 45,725/45,727 matches. This is consistent with near-two-copy redundant circular representation of the plasmid in original linear Flye contig, not loss of unique sequence. Need independent read support for plasmid closure/monomer representation; biological multimeric forms not excluded.

Original final Hybracter chromosome fully exact (same 4,828,826bp as Flye, split due rotation); original plasmid00002 exactly retained. Former plasmid00001 285,923bp aligns end-to-end to reconstructed chromosome target [2395490,2681413) with 285,922/285,923 matches, MAPQ60. Crucial: alignment extends **25bp beyond original contig_3 end** (11bp right junction motif + 14bp of following chromosome sequence in candidate A). This suggests the extra 25bp in old plasmid1 were locally reconstructed chromosome-continuation sequence rather than unrepresented independent DNA; verify exact CIGAR/base-level differences, cannot regard as independent Illumina-only evidence because Plassembler used hybrid reads.

Independent short-read Unicycler contigs 22 (93,964), 28 (37,474), 53 (4,747) all align **100% exact end-to-end** MAPQ60 to chromosome, restoring all 136,185bp of previously omitted contig sequence; contig29 (30,042bp containing dif) also exact end-to-end. These are de novo short-read assembly corroboration; perfect Flye recovery is expected by construction. Still validate all read coverage, topology, base accuracy and partial/other independent short-read contigs before calling complete.
Next map same Hybracter-selected ONT and fastp paired Illumina reads to rotated candidate A including plasmid candidate, get MAPQ20 coverage/breadth and evaluate both chromosome joins (B structural reads should not be forced onto A) and original plasmid linearization junction by rotating/doubling candidate plasmid for separate QC. Review sequence discrepancy and polish representative only after read-level checks. No NCBI submission yet.

## 31 December 2026: candidate A raw-read coverage audit

User successfully mapped Hybracter QC-selected ONT reads (13,017 input sequences; minimap2 2.24-r1122, `-ax map-ont -t 8`) and fastp-filtered paired Illumina reads (BWA-MEM 0.7.18-r1243-dirty, `-t 8`) competitively to both sequences of `reconstruction_A_v0/candidate_A_for_mapping.fasta`. Input paths: `ncppb-dec-26/hybracter-hybrid/processing/qc/NCPPB_2371_filt_trim.fastq.gz` and `processing/qc/fastp/NCPPB_2371_{1,2}.fastq.gz` under the same Hybracter directory. Sorted/indexed BAMs `ont_vs_A.sorted.bam` and `illumina_vs_A.sorted.bam`; summary `read_coverage_summary.txt` in reconstruction directory. `samtools coverage -q 0` and `-q 20` (mapping quality):

| Technology | Replicon | MAPQ cutoff | Covered bases | Breadth (%) | Mean depth | Mean baseQ | Mean MAPQ |
|---|---|---:|---:|---:|---:|---:|---:|
| ONT | chromosome | 0 | 5253422 | 100 | 84.5291 | 44.6 | 59.9 |
| ONT | chromosome | 20 | 5253422 | 100 | 84.5251 | 44.6 | 60 |
| ONT | plasmid | 0 | 51767 | 100 | 688.405 | 43.4 | 60 |
| ONT | plasmid | 20 | 51767 | 100 | 688.405 | 43.4 | 60 |
| Illumina | chromosome | 0 | 5253422 | 100 | 316.379 | 40.3 | 59 |
| Illumina | chromosome | 20 | 5222691 | 99.415 | 311.413 | 40.3 | 60 |
| Illumina | plasmid | 0 | 51767 | 100 | 405.445 | 40.3 | 54 |
| Illumina | plasmid | 20 | 50364 | 97.2898 | 367.748 | 40.3 | 59.7 |

Both platforms cover every candidate base before MAPQ filtering; selected ONT retained 100% breadth on both replicons at MAPQ >=20. Illumina MAPQ20 breadth excludes 30,731 chromosomal and 1,403 plasmid bases, consistent with possible repeat mapping ambiguity, not absence of supporting sequence; localize these intervals and assess local depth before interpreting. Plasmid/chromosome mean depth ratios (all MAPQ) are approximately 8.14 ONT and 1.28 Illumina; do not equate these with biological copy number since library and read selection biases can differ. This is strong sequence-content support, not proof of base-level accuracy, circularity or whole-molecule phasing. The BAMs are QC mappings, not dedicated polishing inputs. Next examine recovered region and MAPQ20 coverage gaps, then independently evaluate plasmid circularity and finalize sequence quality. No sequence changes or submission performed.

## 31 December 2026: restored chromosome interval has strong independent read coverage

`samtools coverage -r chromosome_candidate_A:2256814-2395490` on the existing competitive ONT/Illumina BAMs confirms the entire previously discarded 138,677bp interval (candidate 1-based inclusive) is covered:

| Technology | MAPQ cutoff | Covered bases | Breadth (%) | Mean depth | Mean baseQ | Mean MAPQ |
|---|---:|---:|---:|---:|---:|---:|
| ONT | 0 | 138677 | 100 | 75.6386 | 44.8 | 59.8 |
| ONT | 20 | 138677 | 100 | 75.6362 | 44.8 | 60 |
| Illumina | 0 | 138677 | 100 | 286.639 | 40.3 | 59 |
| Illumina | 20 | 138180 | 99.6416 | 281.994 | 40.3 | 60 |

All-MAPQ mean depths are 89.5% (ONT) and 90.6% (Illumina) of whole-chromosome means (84.5291x and 316.379x). Thus no evidence that this sequence was omitted because of gross read scarcity. Note these are mappings of the datasets used in the workflow, not independent biological samples. Independent Illumina-only de novo contigs provide additional corroboration. File `recovered_region_coverage.txt`.

User generated `illumina_MAPQ20_gaps.tsv` (1-based inclusive intervals of zero depth, `samtools depth -aa -Q 20`, sorted descending). Four of six largest chromosomal gaps fall in the opposing chromosome terminal-repeat arms adjacent to the reconstructed joins: 2251203–2256332 (5130bp), 2681946–2686899 (4954bp), 2247150–2248934 (1785bp), 2688084–2689813 (1730bp). Combined 13,599bp. Other large chromosomal intervals 5052131–5056766 (4636bp) and 622204–626801 (4598bp) need annotation/alignment if attributing to particular repeats; don't infer repeat identity from size. Largest plasmid interval 51009–51767 (759bp) reaches original linearization point; check alternate rotation; not necessarily caused by linearization alone. Other small plasmid gaps include 29543–29777 (235bp), 22285–22493 (209bp). Coverage at MAPQ0 was complete, and high-MAPQ ONT coverage complete on both replicons. Next use circular junction QC, keeping the original reference unchanged. No sequence changes or submission performed.

## 31 December 2026: retained plasmid circular junction span support

User rotated only `plasmid00002_candidate` (length 51,767bp) by 25,883bp in separate two-replicon QC reference `candidate_A_plasmid_rotated_qc.fasta` (chromosome unchanged, original plasmid junction now at 0-based boundary 25,884). Mapped same QC-selected ONT FASTQ competitively to both sequences with minimap2 2.24-r1122 `-t 8 -x map-ont -c`, PAF `ont_vs_plasmid_rotated_qc.paf`; 13,017 reads processed. Counted unique read names with primary (tp:A:P) alignment to plasmid, MAPQ >=20, spanning junction with specified minimum reference span each side:

| Flank on each side (bp) | Unique spanning ONT reads |
|---:|---:|
| 1000 | 677 |
| 2000 | 647 |
| 5000 | 580 |
| 10000 | 422 |

Very strong evidence for the candidate plasmid end-to-start adjacency, subject to CIGAR continuity audit (reference span alone does not exclude large indels). This is not proof of exclusive physical monomeric topology; tandem plasmid multimers could also support the junction. Combined with original Flye contig4 near-two-copy redundancy and 100% both-platform coverage, supports the 51,767bp representative plasmid unit. Next inspect junction-spanning CIGARs for large indels and alignment identities, before polishing/QC. No candidate sequence changes or submission performed.

## 31 December 2026: plasmid circular junction continuity confirmed

User checked `cg:Z:` PAF CIGAR strings of MAPQ20 primary junction-spanning ONT alignments against the separate rotated QC reference, excluding alignments having an insertion >100bp within the test window or deletion/skipped reference segment >100bp overlapping the window. Results (`plasmid_junction_continuity.tsv`):

| Minimum flank each side (bp) | Distinct spanning reads | Distinct reads without large indels | Median full-alignment identity (%) |
|---:|---:|---:|---:|
| 1000 | 677 | 676 | 99.695 |
| 2000 | 647 | 647 | 99.693 |
| 5000 | 580 | 580 | 99.692 |
| 10000 | 422 | 422 | 99.688 |

Very strong local evidence for plasmid circular junction/representative 51,767bp unit (422 alignments with at least 10kb reference on each side, no indel >100bp within that window). Median identity is full-alignment PAF matches/block length, not window-specific. Physical multimeric forms not excluded. Retain plasmid in representative assembly. Structural evidence sufficient to proceed to conservative sequence polishing and final QC, preserving v0, documenting changes and inspecting ambiguous repeats and manual chromosome joins before acceptance. No sequence editing or NCBI submission yet.

## 31 December 2026: Polypolish reports zero corrections to candidate A

User confirmed both polishing tools available in trycycler_env (Polypolish 0.6.0, Pypolca 0.3.1; 232GB free on /data). Used existing BWA index, mapped fastp R1 and R2 separately with `bwa mem -t 8 -a` against `reconstruction_A_v0/candidate_A_for_mapping.fasta`; ran Polypolish filter on the two SAMs and Polypolish polish with default settings (fraction_invalid 0.2, fraction_valid 0.5, max_errors 10, min_depth 5). Files under `reconstruction_A_v0/illumina_polishing`: alignments_1.sam, alignments_2.sam, filtered_1.sam, filtered_2.sam, polypolish_filter.log, polypolish.log, candidate_A_v1_polypolish.fasta. Filter reported 13,895,015 alignments before and 13,636,261 after filtering; polish stage reported 13,316,623 high-quality end-to-end alignments retained. Per-contig results:

| Replicon | Length (bp) | Polypolish mean depth | Zero-depth bases | Positions changed |
|---|---:|---:|---:|---:|
| chromosome | 5,253,422 | 307.5x | 3 | 0 |
| plasmid | 51,767 | 393.4x | 2 | 0 |

Output sequence IDs append _polypolish. Seqkit stats unchanged: 2 records, 5,305,189bp, no gaps, GC 64.85%. Polypolish's estimated accuracy 100% (Q infinity) reflects its lack of proposed changes, not proof of perfect sequence. Verify sequence-only equality ignoring FASTA IDs, then run Pypolca 0.3.1 in careful mode on the Polypolish output with the same paired reads, retain logs/intermediate assemblies and inspect corrections before accepting. Strong example of different contributions of Illumina assembly-based QC versus consensus polishing. No NCBI submission.

## 31 December 2026: Pypolca also reports zero variants; no consensus changes

User confirmed v0 and Polypolish v1 nucleotide sequences identical with `cmp <(seqkit seq -s -w 0 "$CAND") <(seqkit seq -s -w 0 "$POL/candidate_A_v1_polypolish.fasta")`. Pypolca 0.3.1 successful run (326.41s), `pypolca run -a "$POL/candidate_A_v1_polypolish.fasta" -1 "$R1" -2 "$R2" -t 8 -o "$POL/pypolca_careful" --careful`; min_alt 4, min_ratio 3, memory limit 2G. Dependencies samtools 1.21, freebayes 1.3.6, BWA 0.7.18-r1243-dirty. Pypolca's log reported zero variants selected (subsequent raw VCF line count was eight; inspect records before attributing these to FreeBayes or calling them variants); Pypolca reports 0 substitution errors, 0 insertion/deletion errors, assembly size 5,305,189bp. Corrected FASTA `illumina_polishing/pypolca_careful/pypolca_corrected.fasta`, report `pypolca.report`, VCF `pypolca.vcf`, parent log `pypolca_careful.log`. Pipeline says identical to input; verify sequence-only equality with v0 and count VCF records. Reported quality 100.0/QV100 are algorithmic estimates, not literal proof of perfection. This study illustrates that zero proposed short-read consensus corrections is compatible with a major assembly-processing structural deficiency discovered using independent Illumina assembly. Original structurally curated candidate A can be retained with no nucleotide changes if equality confirms. Next final independent completeness/contamination and taxonomic QC (existing established pipeline/database), verify original pending submission status and prepare clean submission metadata; use one representative chromosome configuration. No NCBI submission.

## 31 December 2026: final sequence identity confirmed; CheckM2 misses the major assembly deficiency

User confirmed sequence-only identity of unpolished v0 vs Pypolca corrected FASTA using `cmp` with `seqkit seq -s -w 0`. Seqkit still 2 sequences, 5,305,189bp, 0 gaps, 64.85% GC. Raw VCF count using `awk '!/^#/ {n++} END {print n+0}'` returned **8** non-header lines despite Pypolca's zero-variant/correction report. This count can include blank/nonvariant records; inspect actual tab-delimited fields and FILTER, REF/ALT before interpretation, and do not claim FreeBayes found no variants. Confirmed zero applied nucleotide changes irrespective of this discrepancy.

CheckM2 1.1.0 in `checkm2-validated` successfully ran `checkm2 predict --threads 8 --input "$CAND" "$HYBRID" --output-directory "$DIR/checkm2_comparison"` against both the structurally curated candidate and original Hybracter final assembly; report `checkm2_comparison/quality_report.tsv`.

| Metric | Original Hybracter | Candidate A |
|---|---:|---:|
| Completeness (%) | 99.99 | 100.00 |
| Contamination (%) | 0.22 | 0.22 |
| Genome size (bp) | 5166516 | 5305189 |
| Contigs | 3 | 2 |
| N50 (bp) | 4828826 | 5253422 |
| Predicted CDS | 4344 | 4471 |
| Mean gene length | 341.5435 | 340.8012 |
| Coding density | 0.86 | 0.86 |
| GC fraction (rounded) | 0.65 | 0.65 |

Both used neural network specific model and translation table 11. Net genome size gain 138,673bp (distinct from 138,677bp removed prefix because of small differences in junction representation), CDS count gain 127 (not necessarily all unique recovered genes). Completeness difference just 0.01 percentage points and unchanged contamination despite the documented large chromosome deficiency; illustrates limitations of these summary metrics as structural/sequence-content QC. Candidate A is ready for final taxonomic and submission provenance checks after VCF inspection. No NCBI submission.

## 31 December 2026: eight raw SNP candidates are reference-genotype records, not corrections

User inspected eight non-header VCF records. All are chromosomal SNPs with haploid GT=0, AC=0, AF=0, QUAL 0 or approximately 3–10e-14, reference observations outnumber alternative observations. FILTER is '.', not a PASS claim. Raw alternative read fractions (AO/(RO+AO)) range 20.4–38.1%, and ALT:REF ratios all <1 (far below Pypolca careful threshold 3). Six have essentially complete ALT strand imbalance (SAF/SAR), often low ALT mean base quality (QA/AO). Two (1,635,382 and 1,941,220) have ALT support on both strands, but reference remains strongly supported and haploid call reference; possible minor variants or mapping/sequencing artefacts, not proven polymorphisms. No consensus changes warranted on these data.

| Position (candidate A, 1-based) | REF | ALT | RO | AO | ALT forward | ALT reverse |
|---:|---|---|---:|---:|---:|---:|
| 750196 | C | T | 249 | 83 | 83 | 0 |
| 1635382 | C | T | 236 | 78 | 44 | 34 |
| 1788636 | T | G | 219 | 56 | 0 | 56 |
| 1941220 | T | C | 207 | 97 | 54 | 43 |
| 2843817 | C | T | 243 | 78 | 78 | 0 |
| 3547747 | A | G | 210 | 129 | 128 | 1 |
| 4126379 | G | C | 210 | 64 | 0 | 64 |
| 4680254 | G | A | 270 | 72 | 0 | 72 |

Thus raw FreeBayes VCF contains eight records, but Pypolca report and independently confirmed sequence equality establish zero applied changes; prior claim of no raw calls corrected. Search of local assembling-bacterial-genomes tree for NCPPB 2371 in *bac120.summary.tsv returned no matches. Next verify taxonomy with existing GTDB-Tk installation/database (or relevant existing separate project records), then prepare submission. No NCBI submission.

## 31 December 2026: final GTDB species confirmation

User activated existing gtdbtk Conda environment and ran GTDB-Tk 2.8.0, R232 reference data (/data/djs217/databases/gtdbtk/release232), skani 0.4.0, 8 CPUs, `gtdbtk ani_rep --batchfile "$DIR/gtdbtk_batch.tsv" --out_dir "$DIR/gtdbtk_ani_comparison" --cpus 8`. Batch compared original Hybracter and candidate A. Completed successfully; `gtdbtk.ani_closest.tsv`:

| Assembly | Closest GTDB representative | skani ANI (%) | AF | GTDB species | Circumscription criteria |
|---|---|---:|---:|---|---|
| Original Hybracter | GCF_020880415.1 | 98.43 | 0.8651 | Xanthomonas euvesicatoria | True |
| Reconstructed A | GCF_020880415.1 | 98.41 | 0.8652 | Xanthomonas euvesicatoria | True |

Both assigned to same species, compatible with existing BioSample name X. euvesicatoria pv. amorphophalli (pathovar identity based on metadata, not ANI). Minor ANI/AF differences do not indicate reduced assembly accuracy. Final structural, coverage, polishing (zero applied changes), CheckM2 and taxonomic QC completed. Configuration A final sequence 5,305,189bp (5,253,422bp chromosome + 51,767bp plasmid), 0 Ns; use original mapping FASTA as source since verified nucleotide-identical to both polished outputs. Prepare a separate NCBI non-WGS FASTA with chromosome/location and complete/circular topology metadata, plasmid unnamed (no established name), strain/organism matching BioSample SAMN66384710 and BioProject PRJNA1437458. NCBI guide https://www.ncbi.nlm.nih.gov/genbank/genomesubmit/ . Verify sequence-only identity after formatting. Check the Submission Portal for a pending or existing assembly first; new version-1 submission if none. No upload or submission performed. Preserve all original pipeline files and alternative-configuration evidence.

## 31 December 2026: NCBI submission FASTA prepared and verified

User generated `reconstruction_A_v0/ncbi_submission/NCPPB_2371.fasta` from `candidate_A_for_mapping.fasta` by changing only the FASTA definition lines to `chromosome` with location=chromosome and `plasmid1` with plasmid-name=unnamed, both organism=Xanthomonas euvesicatoria pv. amorphophalli, strain=NCPPB 2371, topology=circular, completeness=complete. `cmp` of sequence-only SeqKit output confirms exact nucleotide equality; SeqKit statistics unchanged (2 sequences, 5,305,189bp, 5,253,422bp N50, 0 gaps, 64.85% GC). SHA256 of formatted submission FASTA: `717a67498628c61cd1ee089890151471213d9338e75af335d9d5452c2fc9bfff`; local `ncbi_submission/SHA256SUMS` holds checksum. Recommend selectively committing small QC tables/log extracts and checksum, not bulky alignment/immediate generated files; keep exact FASTA locally pending NCBI release unless intentional public deposition agreed. Verify no pending submission in NCBI portal, retrieve actual Flye/Hybracter versions for metadata. No submission made yet.

## 31 December 2026: submitted to NCBI (SUB16754103)

User committed the eight selected validation artifacts and SHA256SUMS to main at `098e4ee8`. Submission FASTA transferred from server to Mac with scp; Mac `shasum -a 256 NCPPB_2371.fasta` matched documented SHA256 exactly. User provided NCBI Genome Submission Portal screenshot on 31 December 2026: **SUB16754103**, title `NCPPB_2371.fasta genome submission`, status Submitted / Awaiting processing, release following processing, BioProject PRJNA1437458, BioSample SAMN66384710. No public GCA, GenBank or replicon accessions yet; record when assigned and verify released sequence identity. Portal summary says "This WGS submission will be released following processing" despite intended complete circular chromosome + plasmid and previously recommended non-WGS route; ask user to check submission classification or clarify with NCBI staff using existing SUB, not create duplicate. Exact original Flye version still pending verification from assembly log/Conda environment. Do not claim accepted, released or complete assembly designation until NCBI confirms.

**Later 31 December 2026 status:** automatic acknowledgment from NCBI GenBank staff at 16:00:41 UTC confirms receipt by the Genome processing system, SUB16754103 is a submission ID only and accessions follow review if no issues. User's later portal screenshot shows Genomes: Queued (NCPPB_2371.fsa), release following processing. No accession or acceptance yet. Source: user-provided acknowledgment email and portal screenshot; no private contact details included.
