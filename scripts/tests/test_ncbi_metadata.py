"""Regression tests for NCBI assembly report parsing; no network access."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from update_ncbi_metadata import parse_reports, flatten, combine, validate_rows


class NCBIMetadataTests(unittest.TestCase):
    def fixture(self):
        return {
            "accession": "GCA_123456789.2",
            "organism": {"organismName": "Xanthomonas sp.", "taxId": 338,
                         "infraspecificNames": {"strain": "NCPPB 123"}},
            "assemblyInfo": {"biosample": {"accession": "SAMN123456",
                              "attributes": [{"name": "strain", "value": "NCPPB 123"}]},
                             "assemblyMethod": "Hybracter",
                             "pairedAssembly": {"accession": "GCF_123456789.2"}},
            "assemblyStats": {"totalSequenceLength": "5000000", "numberOfContigs": 2,
                              "contigN50": 4900000},
        }

    def test_flatten(self):
        row = flatten(self.fixture(), ["PRJNA123"])
        self.assertEqual(row["organism_strain"], "NCPPB 123")
        self.assertEqual(row["biosample_strain"], "NCPPB 123")
        self.assertEqual(row["biosample"], "SAMN123456")
        self.assertEqual(row["paired_accession"], "GCF_123456789.2")
        self.assertEqual(row["assembly_method"], "Hybracter")
        self.assertEqual(row["contig_n50"], 4900000)

    def test_reject_wrong_source(self):
        with self.assertRaises(ValueError):
            parse_reports('{"accession":"GCF_123456789.2"}')

    def test_deduplicate_by_version(self):
        a = self.fixture()
        b = dict(a, accession="GCA_123456789.1")
        rows = combine({"PRJNA1": [a, b], "PRJNA2": [a]})
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["queried_bioprojects"], "PRJNA1;PRJNA2")

    def test_conflicting_reports(self):
        a = self.fixture()
        b = dict(a, assemblyStats={"totalSequenceLength": "10"})
        with self.assertRaises(ValueError):
            combine({"PRJNA1": [a], "PRJNA2": [b]})

    def test_cli_snake_case(self):
        # Reduced fixture reflecting the Datasets 18.42.0 report supplied
        # by the maintainer; accession inferred from the paired/version fields.
        report = {
            "accession": "GCA_041481705.1",
            "current_accession": "GCA_041481705.2",
            "paired_accession": "GCF_041481705.1",
            "assembly_info": {
                "release_date": "2024-08-26",
                "sequencing_tech": "Illumina NovaSeq; Oxford Nanopore PromethION",
                "submitter": "The Xanthomonas Threats project",
            },
            "assembly_stats": {
                "total_sequence_length": "4917739",
                "number_of_contigs": 1,
                "contig_n50": 4917739,
                "genome_coverage": "300",
            },
            "checkm_info": {
                "completeness": 99.56, "contamination": 0.07,
                "checkm_version": "v1.2.3", "checkm_marker_set": "Xanthomonas",
                "checkm_marker_set_rank": "genus",
            },
            "organism": {
                "infraspecific_names": {"strain": "NCPPB 1062"},
                "organism_name": "Xanthomonas sp. NCPPB 1062",
                "tax_id": 487523,
            },
        }
        row = flatten(report, ["PRJNA1129555"])
        self.assertEqual(row["organism_strain"], "NCPPB 1062")
        self.assertEqual(row["total_sequence_length"], "4917739")
        self.assertEqual(row["contig_n50"], 4917739)
        self.assertEqual(row["current_accession"], "GCA_041481705.2")
        self.assertEqual(row["paired_accession"], "GCF_041481705.1")
        self.assertEqual(row["checkm_completeness"], 99.56)
        self.assertEqual(row["checkm_contamination"], 0.07)
        self.assertEqual(row["submitter"], "The Xanthomonas Threats project")

    def test_reject_empty_nested_metadata(self):
        with self.assertRaises(ValueError):
            validate_rows([flatten({"accession": "GCA_123456789.1"}, ["PRJNA1"])])
