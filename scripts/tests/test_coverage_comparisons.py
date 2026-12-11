"""Tests using the maintainer's NCPPB 1132 MUMmer 3.1 pilot metrics."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare_coverage_assemblies import parse_report

REPORT = """[Sequences]
TotalSeqs 2 2
AlignedSeqs 2(100.00%) 2(100.00%)
[Bases]
TotalBases 4994731 4994684
AlignedBases 4994697(100.00%) 4994683(100.00%)
UnalignedBases 34(0.00%) 1(0.00%)
[Alignments]
1-to-1 5 5
AvgIdentity 99.99 99.99
M-to-M 5 5
AvgIdentity 99.98 99.98
[Feature Estimates]
Breakpoints 6 6
Relocations 2 2
Translocations 0 0
Inversions 0 0
Insertions 1 1
InsertionSum 45 1
TandemIns 0 0
TandemInsSum 0 0
[SNPs]
TotalSNPs 13 13
TotalGSNPs 7 7
TotalIndels 5 5
TotalGIndels 2 2
"""


class ReportTests(unittest.TestCase):
    def test_pilot(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pilot.report"
            path.write_text(REPORT)
            row = parse_report(path)
            self.assertEqual(row["corrected_total_snps"], 13)
            self.assertEqual(row["shallow_total_indels"], 5)
            self.assertEqual(row["corrected_1to1_identity"], 99.99)
            self.assertEqual(row["corrected_unaligned_bp"], 34)
            self.assertEqual(row["shallow_unaligned_bp"], 1)
            self.assertAlmostEqual(float(row["corrected_aligned_percent"]), 99.99931928, places=6)

    def test_missing_metric(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.report"
            path.write_text(REPORT.replace("TotalSNPs 13 13\n", ""))
            with self.assertRaises(ValueError):
                parse_report(path)

    def test_inconsistent_bases(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.report"
            path.write_text(REPORT.replace("UnalignedBases 34", "UnalignedBases 35"))
            with self.assertRaises(ValueError):
                parse_report(path)
