# NCPPB 900 (B386) — from a draft genome to three replicons

[Harrison & Studholme (2014), FEMS Microbiology Letters 360, 113–116](https://doi.org/10.1111/1574-6968.12607) report that A. C. Hayward collected B386 from sugarcane at Ravine Creuse, Réunion, in 1960. Their six-gene analysis placed this fatty-acid type D strain in *Xanthomonas axonopodis*. The shared pathovar name *vasculorum* can cause confusion with *X. vasicola* pv. *vasculorum*. Use the collection number to connect the records.

| Record | Identifier |
|---|---|
| Historical WGS project covering both draft versions | [JPHD00000000](https://www.ncbi.nlm.nih.gov/nuccore/JPHD00000000) |
| Newer project and sample | [PRJNA1437458](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1437458) · [SAMN56511391](https://www.ncbi.nlm.nih.gov/biosample/SAMN56511391) |
| Assembly linked in the [catalogue](GENOME_CATALOGUE.md) | [GCA_060952565.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_060952565.1/) |

The public assembly has not been checked for sequence identity to the local files. The historical figures below come from the [four-page article](https://academic.oup.com/femsle/article/360/2/113/2908277). No separate supplement was identified.

## What the repository actually contains

The [run catalogue](assembly_runs.tsv) records three Hybracter outputs. Links lead to the directories containing the final FASTAs. Coverage refers to the longest contig.

| Run | Sample label | Coverage | Chromosome (bp) | Plasmid 1 (bp) | Plasmid 2 (bp) | Total (bp) |
|---|---|---:|---:|---:|---:|---:|
| [900](PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-900/FINAL_OUTPUT/complete/) | NCPPB_900 | 89× | 4,860,225 | 127,146 | 13,702 | 5,001,073 |
| [Xav](PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-Xav/FINAL_OUTPUT/complete/) | NCPPB_900 | 89× | 4,860,225 | 127,146 | 13,702 | 5,001,073 |
| [shallow-coverage](PRJNA1437458-xanthomonas/hybracter-hybrid-results/hybracter-hybrid-shallow-coverage/FINAL_OUTPUT/complete/) | NNCPPB_900 | 9× | 4,869,684 | 127,146 | 13,702 | 5,010,532 |

**Three records represent two distinct FASTA files.** The 89× files share Git blob `62805c5fbc7f4956addf5b12c28cdc7baeb4c7f9`. Count them once in sequence comparisons. The 9× file (blob `406f90ab2e1187b005e201c2c1cc0a5a26db4eba`) uses the historical spelling NNCPPB_900 for the same strain.

Both plasmid sequences match exactly between the 89× and 9× files after removing FASTA headers and whitespace, in the stored orientation and order. The chromosome accounts for the entire **9,459 bp net length difference**. This does not establish a single insertion. Only the 89× chromosome header explicitly records circularity. The 9× small plasmid header reports a long-read copy estimate of 0.0×, so agreement between outputs alone cannot establish independent long-read support.

## What became of the two proposed plasmids?

The 2014 study reported 322 Velvet contigs in 150 scaffolds. Gap filling reduced the contig count to 206. Reference-guided ordering then produced 52 scaffolds. The authors used both a chromosome and pXCV183 as ordering references, which matters when interpreting scaffold lengths.

| 2014 observation | Candidate in the newer assembly | Question still open |
|---|---|---|
| A 13.7 kb contig (`scf_31858_2.1.contig_1`) resembled pPHB194. | 13,702 bp | Does the historical contig account for the complete smaller replicon? The rounded lengths agree. |
| A roughly 140 kb scaffold (`scf_31858_1.2`) resembled pXCV183. | 127,146 bp | How much of the apparent discrepancy reflects gaps or ordering in the scaffold? Report the old scaffold span and its non-gap length separately. |

The two historical assignments remain hypotheses for the newer sequences. A useful publication figure would show which draft contigs correspond to each modern replicon, with gaps and ambiguous placements marked separately. Keep the original Velvet and subsequently ordered versions distinct to expose any influence of the ordering reference.

## Two further questions

- **How reproducible is the chromosome structure?** Summarise the locations and sizes of differences between the two distinct versions, accounting for the arbitrary start of a circular chromosome. Report unresolved regions separately. The longer assembly need not be the more accurate one.
- **How much did fragmentation affect annotation?** The paper reported 457 predicted pseudogenes under PGAP 2.7. Separate historical calls at contig ends or gaps from internal calls, and distinguish changes in sequence continuity from changes in annotation software. A simple difference in pseudogene totals would conflate both effects.
