#!/usr/bin/env python3
"""Small regression test for the Hybracter comparison summariser (stdlib only).

Run: python3 -m unittest discover -s tests -p 'test_hybracter_polishing.py'
"""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "summarise_hybracter_polishing.py"

class TestPolishingSummary(unittest.TestCase):
    def test_counts_missing_and_intervals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            comparison = root / "test-project" / "hybracter-hybrid" / "supplementary_results" / "comparisons" / "strain_A"
            comparison.mkdir(parents=True)
            (comparison / "polypolish_vs_medaka_round_2.txt").write_text(
                " 2 differences\n"
                "    medaka_round_2:contig_1 100-130: AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n"
                "        polypolish:contig_1 100-130: AAAAAAAAAAAAAAAAAAAAAAGAAAAAAAA\n"
                "                                      *\n"
                "    medaka_round_2:contig_1 500-530: CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC\n"
                "        polypolish:contig_1 500-530: CCCCTCCCCCCCCCCCCCCCCCCCCCCCCCC\n"
                "                                      *\n"
            )
            (comparison / "pypolca_vs_polypolish.txt").write_text(" 0 differences\n")
            out = root / "summary"
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), str(root / "test-project"),
                 "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            with (out / "stage_counts.tsv").open() as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual(len(rows), 4)
            by_stage = {r["stage"]: r for r in rows}
            self.assertEqual(by_stage["medaka_1"]["status"], "missing_file")
            self.assertEqual(by_stage["polypolish"]["reported_difference_blocks"], "2")
            self.assertEqual(by_stage["polypolish"]["context_regions"], "2")
            self.assertEqual(by_stage["pypolca"]["reported_difference_blocks"], "0")
            with (out / "intervals.tsv").open() as f:
                intervals = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual(len(intervals), 2)

if __name__ == "__main__":
    unittest.main()
