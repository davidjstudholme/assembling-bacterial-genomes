"""Tests of deposited-evidence selection."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from deposited_assembly_evidence import select_deposited
from recommend_preferred_assemblies import recommendations


class DepositTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(run_directory="a", sample_id="NCPPB_1", assembly_fasta="a.fasta",
                      historical_name_flag="no", assembly_method="Hybracter",
                      assembly_length_bp="5000000", n50_bp="5000000",
                      hybracter_complete="True", source_log="")
        self.b = dict(self.a, run_directory="b", assembly_fasta="b.fasta")

    def evidence(self, row, kind="sequence_verified", fingerprint="same"):
        return dict(row, evidence_type=kind, fingerprint=fingerprint,
                    genbank_accession="GCA_123456789.1", match_status="unique_exact_metadata")

    def test_verified_over_metadata(self):
        best, reason, _ = select_deposited([self.a, self.b],
            [self.evidence(self.a, "metadata"), self.evidence(self.b)])
        self.assertIs(best, self.b)
        self.assertEqual(reason, "sequence_verified_current_deposit")

    def test_equivalent_duplicates(self):
        best, _, alternatives = select_deposited([self.b, self.a],
            [self.evidence(self.b), self.evidence(self.a)])
        self.assertIs(best, self.a)
        self.assertEqual(alternatives, ["b.fasta"])

    def test_conflicting_sequences(self):
        best, reason, _ = select_deposited([self.a, self.b],
            [self.evidence(self.a), self.evidence(self.b, fingerprint="different")])
        self.assertIsNone(best)
        self.assertEqual(reason, "conflicting_verified_deposits")

    def test_failed_verification_not_metadata_fallback(self):
        best, reason, _ = select_deposited([self.a],
            [self.evidence(self.a, "verification_requires_review")])
        self.assertIsNone(best)
        self.assertEqual(reason, "deposited_sequence_requires_review")

    def test_manual_preference_overrides(self):
        groups = {"NCPPB_1": [(self.a, "collection_identifier"), (self.b, "collection_identifier")]}
        pref = dict(isolate_key="NCPPB_1", run_directory="b", sample_id="NCPPB_1", note="Reviewed")
        result, = recommendations(Path("."), groups, [pref],
                                    deposited={"NCPPB_1": [self.evidence(self.a)]})
        self.assertEqual(result["preferred_fasta"], "b.fasta")
        self.assertEqual(result["recommendation_status"], "manual")
        self.assertEqual(result["preferred_current_ncbi_accessions"], "")

    def test_excluded_candidate_not_selected(self):
        best, _, _ = select_deposited([self.b], [self.evidence(self.a)])
        self.assertIsNone(best)

    def test_metadata_only(self):
        best, reason, _ = select_deposited([self.a, self.b], [self.evidence(self.a, "metadata")])
        self.assertIs(best, self.a)
        self.assertEqual(reason, "unique_exact_current_deposit_metadata")
