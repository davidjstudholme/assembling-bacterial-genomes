"""Regression tests for NCBI assembly report parsing; no network access."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from update_ncbi_metadata import parse_reports, flatten, combine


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
