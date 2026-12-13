# Exeter sequencing project 10225

[Read QC by report](qc.tsv) · [Methods guide](../SEQUENCING_METHODS.md)

Three MultiQC 1.9 reports and their corresponding R1 Krona reports contain 196 observations. All raw R1 and R2 length fields show 151 bp. Report generation dates distinguish the files and do not establish sequencing dates.

| Report date | Run | Labels | Raw R1, millions | Post-filter Q30 bases |
| --- | --- | --- | ---: | ---: |
| 25 January 2021 | V0078 batch 2 | 48 preparation-sheet matches | 3.9–9.4 | 94.4–96.6% |
| 29 January 2021 | V0078 | 70 numeric plus nc1–4 and pos1–4 | 0.0–1.2 | 81.7–94.2% |
| 19 February 2021 | V0086 | Same 70 numeric labels | 0.4–3.3 | 82.0–95.8% |

Ranges exclude the eight control labels. The two V0078 files with “(1)” in their filenames contain the 29 January cohort. Keep both V0078 reports. The shared numeric labels do not demonstrate that V0086 was a top-up or that outputs were combined. In particular, 1067, 1946 and 2654 display 0.0 million R1 reads in January but have nonzero Krona counts. The displayed millions are rounded.

## Library preparation evidence

The “Library preparation” sheet of the project 10225 workbook is dated 18 November 2020. It lists NEBNext Ultra II FS, quarter reactions, AMPure XP beads and barcode set A (E6440S). Its 48 labels match the 25 January report exactly. The sheet heading gives a 100–500 ng protocol range, which does not establish actual input mass per library.

The “Upload to LIMS” tab records project 3425 for those 48 entries. The table therefore uses the original and new plate positions from the preparation sheet. The new position is blank for 8816. All 47 recorded new positions agree with the LIMS wells. Do not transfer this preparation protocol to the 70 numeric labels without a separate preparation record.

## Reading the data

Each row joins a MultiQC sample to a Krona dataset by exact label within its report. The label column strips the repeated project prefix where present. Raw mate counts are millions of reads per mate. Lengths are the FastQC Length fields for raw and trimmed rows. The fastp columns give Q30 bases after filtering and reads passing filters, both as percentages. Krona counts refer to the R1 screen only. “No hits” does not measure contamination.

[Historical Xcc commands](https://github.com/davidjstudholme/xcc-unicycler-assemblies/blob/main/command.txt) have eight matching isolate numbers. The three numbers 2586, 2654 and 4037 also occur in the [identification study](https://github.com/davidjstudholme/ncppb-xanthomonas-identification/blob/main/manifests/expanded_inventory.tsv), and 2251 occurs in the [Xvm study](https://github.com/davidjstudholme/xvm-genome-assembly). These are leads for reconciling historical data. Establish the run accession or FASTQ identity independently before attributing methods to an assembly.
