# Outlier sensitivity for Dorado-quality associations

After running `scripts/summarise_dorado_qc.py` on project 12388, run:

```bash
python3 scripts/dorado_outlier_sensitivity.py \
  polishing-analysis/dorado_read_quality.tsv \
  --out polishing-analysis/dorado_outlier_sensitivity.tsv
```

Reports per-project full-data and leave-one-isolate-out Spearman rho values for original ONT yield, pass-read N50, median read mean-Q, and percentage of bases in reads of mean Q>=20, against reported Illumina comparison blocks and, where available, net edit events. The tabular output names the isolate excluded and the retained sample count. No p-values or significance claims are calculated. This is a *descriptive sensitivity analysis* and cannot disentangle taxonomic, batch, GC, repeat, structural or quality confounders.

NCPPB_2436 is an important potential influence point (301 Polypolish blocks, mostly in the first part of the chromosome). Do not assume deleting this isolate solves all biases. Prefer an independent complete chromosome alignment (Medaka round 2 versus final) and targeted review of the first 20 kb before defining true edits or gene effects.
