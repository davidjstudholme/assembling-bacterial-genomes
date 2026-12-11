"""Offline tests of conservative deposited assembly matching."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from match_ncbi_assemblies import compare


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.run = dict(project_directory="PRJNA1", sample_id="NCPPB_123",
                        run_directory="run1", assembly_fasta="a.fasta",
                        bioproject="PRJNA1", assembly_method="Hybracter",
                        assembly_length_bp="5000000", contig_count="1", n50_bp="5000000")
        self.remote = dict(genbank_accession="GCA_123456789.1", assembly_status="current",
                           biosample="SAMN123", organism_strain="NCPPB 123",
                           biosample_strain="NCPPB123", biosample_isolate="",
                           reported_bioproject="PRJNA1", assembly_method="Hybracter v. 0.12.0",
                           total_sequence_length="5000000", number_of_contigs="1",
                           contig_n50="5000000")

    def test_unique(self):
        result, = compare([self.run], [], [self.remote], {})
        self.assertEqual(result["match_status"], "unique_exact_metadata")
        self.assertEqual(result["project_agreement"], "yes")

    def test_ambiguous(self):
        other = dict(self.run, run_directory="run2")
        rows = compare([self.run, other], [], [self.remote], {})
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["match_status"] == "ambiguous_exact_metadata" for r in rows))

    def test_excluded(self):
        result, = compare([self.run], [], [self.remote], {("run1", "NCPPB_123"): {}})
        self.assertEqual(result["match_status"], "no_local_candidate")

    def test_conflicting_identity(self):
        result, = compare([self.run], [], [dict(self.remote, biosample_strain="NCPPB 999")], {})
        self.assertEqual(result["match_status"], "conflicting_strain_identifiers")

    def test_missing_statistic(self):
        result, = compare([self.run], [], [dict(self.remote, contig_n50="")], {})
        self.assertEqual(result["match_status"], "no_exact_metadata")

    def test_no_guess_at_numeric_id(self):
        result, = compare([self.run], [], [dict(self.remote, organism_strain="123",
                                               biosample_strain="123")], {})
        self.assertEqual(result["match_status"], "unrecognised_strain_identifier")
