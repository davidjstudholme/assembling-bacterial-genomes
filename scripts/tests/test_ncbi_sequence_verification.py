"""Offline regression tests for sequence-content verification."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_ncbi_sequences import classify, read_fasta, reverse_complement, content_hash


class VerificationTests(unittest.TestCase):
    def test_order_and_multiplicity(self):
        a = [b"ACGT", b"AACC", b"AACC"]
        self.assertEqual(classify(a, list(reversed(a))), "identical_sequence_multiset")
        self.assertEqual(content_hash(a), content_hash(list(reversed(a))))
        self.assertNotEqual(classify(a, [b"ACGT", b"AACC", b"CCCC"]),
                            "identical_sequence_multiset")

    def test_reverse_complement(self):
        self.assertEqual(classify([b"AACG"], [b"CGTT"]), "equivalent_reverse_complement")
        self.assertEqual(reverse_complement(reverse_complement(b"ACGTRYSWKMBDHVN")),
                         b"ACGTRYSWKMBDHVN")

    def test_rotation(self):
        self.assertEqual(classify([b"AACG"], [b"ACGA"]),
                         "rotation_equivalent_circularity_unverified")
        self.assertEqual(classify([b"AACG"], [b"GTTC"]),
                         "rotation_equivalent_circularity_unverified")

    def test_differences(self):
        self.assertEqual(classify([b"AACG"], [b"AAC"]),
                         "different_contig_lengths")
        self.assertEqual(classify([b"AACG"], [b"AATG"]),
                         "different_sequence_content")

    def test_fasta_wrapping_and_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.fasta"
            p.write_text(">first\nac\ngt\n>second description\nAA\n")
            self.assertEqual(read_fasta(p), [b"ACGT", b"AA"])
            p.write_text(">first\nACGT\n>empty\n")
            with self.assertRaises(ValueError):
                read_fasta(p)
