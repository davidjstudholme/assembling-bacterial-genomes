# Xanthomonas pathovar roadmap

[Review table](pathovar_review.tsv) · [Handover and source key](HANDOVER.md) · [Genome catalogue](GENOME_CATALOGUE.md)

**First question: how far do published transfers apply to the strains held here?** A species type strain anchors a species name. A pathotype anchors the use of a pathovar name. A genome can support species placement without establishing host specificity. Preserve these distinctions in every paper and database update.

The [13 December 2026 catalogue snapshot](https://github.com/davidjstudholme/assembling-bacterial-genomes/blob/e7cb67cfd4abfac0c4046cec4b40ea72111ad4d6/GENOME_CATALOGUE.md) contains 59 isolate rows with 23 explicit pathovar labels. Of these, 33 still use *X. axonopodis*. The review table also includes NCPPB 1061, identified in a paper but missing a recorded label. Other blank and species-only records remain outside this initial screen.

## 0. Unblock current NCBI submissions (30 December 2026)

- [ ] Reply to the NCPPB 2228 chromosome-completeness query by **27 January 2027**; verify terminal continuity before stating circularity.
- [ ] Follow up the NCPPB 481 Fix request and verify chromosome/plasmid topology, identity and names; investigate the 391 bp sequence.
- [ ] Reconcile original chromosome accessions and previous plasmid submissions for NCPPB 577 and 885; respond to the joint NCBI inquiry.
- [ ] Resolve NCPPB 557 submission ownership/login access; correct the existing submission rather than creating a duplicate.
- [ ] Check NCPPB 840 and 2368 public release on/after 2 January 2027; record versioned WGS/GCA accessions and compare released sequences with submission FASTAs. Automated PGAP validation is not final release.

Detailed evidence and strain IDs: [30 December NCBI checkpoint](docs/ncbi-submission-checkpoint-2026-12-30.md). These are archive-curation actions, not taxonomic determinations.

## 1. Reconcile the strongest published matches

| Priority | Evidence | Deliverable |
|---|---|---|
| *ricini* | [Badel et al. (2026)](https://doi.org/10.1007/s40858-026-00789-6) propose *X. euvesicatoria* pv. *ricini*. Their pathotype ICMP 5747 is NCPPB 1063, also LMG 861. | Connect their [PRJNA814626](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA814626) to our [GCA_053571465.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_053571465.1/) by strain identity. Record separate conclusions for 113, 488, 535, 1324, 1473, 1684, 2369 and 3662. The nine-isolate question extends the published pathotype study. |
| *rhynchosiae* | [Constantin et al. (2016)](https://doi.org/10.1111/ppa.12461) give NCPPB 1827 = LMG 8021 for *X. citri* pv. *rhynchosiae*. | Document why the catalogue already uses *X. citri*. Identify what independently supports 2060 and 2914. |
| *plantaginis* and *barbareae* | [Harrison et al. (2023)](https://doi.org/10.3390/taxonomy3010003) retained these examples with *X. campestris* in the same study that transferred 20 other pathovars. | Link NCPPB 1061 to the published *plantaginis* assembly GCA_020813075.1. Keep the [newer release](ncbi_release_2026-12-13.tsv) JCHROJ000000000 distinct. The paper’s *barbareae* 983 and our 942 are different isolates. |

## 2. Assess the outstanding historical names

These are open **repository reviews**. The list does not establish that a name remains unresolved in the literature. The reference numbers below come from [Bull et al. (2010)](https://www.isppweb.org/SMC_Files/Bull%20et%20al.%202010%20JPP%20List.pdf), covering names through 2007. Use them to search for subsequent revisions under alternative collection numbers.

| Recorded pathovar | Historical NCPPB reference | Other NCPPB isolates here |
|---|---:|---|
| cassiae | 2973 | 478, 645, 1475 |
| maculifoliigardeniae | 971 | 972, 2352 |
| bauhiniae | 1335 | 1629 |
| betlicola | 2972 | 485 |
| cajani | 573 | 2063 |
| cyamopsidis | 637 | 3758 |
| khayae | 536 | 646 |
| nakataecorchori | 1337 | 1594 |
| desmodiigangetici | 577 | — |
| desmodiilaxiflori | 3086 | — |
| desmodiirotundifolii | 885 | — |
| patelii | 840 | — |
| gummisudans | 2182 | — |

Start with *cassiae* and *maculifoliigardeniae*. Both have a historical reference and multiple additional strains, so each can support a study of within-pathovar consistency. For singletons, report the placement of the individual strain and identify independent holdings. Multiple collection aliases of one strain count once. The three *Desmodium* names are separate cases. For 3086 and 1337 search spelling variants against the original descriptions before standardising the epithets.

## 3. Check names that are easy to conflate

- [Studholme et al. (2020)](https://doi.org/10.1094/PHYTO-03-19-0098-LE) transferred *musacearum* to *X. vasicola* and described *X. vasicola* pv. *vasculorum*. Preserve the distinction from the type D isolate [NCPPB 900](NCPPB_900.md) described as *X. axonopodis* pv. *vasculorum*. A shared epithet is insufficient for reassignment.
- Use [Young et al. (2010)](https://doi.org/10.1111/j.1365-3059.2009.02210.x) as the starting point for the four *X. dyei* records. Check each combination and strain separately, especially *eucalypti* versus *eucalyptorum*.
- See [Nyagatare and the lablab collection](BEAN_XANTHOMONADS.md). Keep database usage of *X. cannabis* pv. *phaseoli*, published species placement and evidence of disease on common bean as separate claims.

## 4. Publication decision

Produce a strain-by-strain table linking the original designation, collection aliases, proposed combination, source and versioned assembly. Distinguish a previously published transfer, independent confirmation in additional strains, a conflicting assignment and insufficient evidence. A taxonomic paper is justified only where a gap survives the literature and identity checks. Otherwise publish the corrected cross-references and assembly evidence as a resource.
