"""Tests for conservative recommendation rules."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recommend_preferred_assemblies import choose, read_mode, short_circles


def row(method, length, n50, complete="", mode="unknown"):
    return dict(assembly_method=method, assembly_length_bp=str(length),
                n50_bp=str(n50), hybracter_complete=complete,
                read_mode=mode, assembly_fasta="example.fasta")


class RecommendationTests(unittest.TestCase):
    def test_truncated_hybrid(self):
        hybrid = row("Hybracter", 300000, 30000, "False")
        short = row("Unicycler", 5000000, 150000, mode="short_only")
        self.assertIs(choose([hybrid, short])[0], short)

    def test_complete_hybrid(self):
        hybrid = row("Hybracter", 5000000, 5000000, "True")
        short = row("Unicycler", 4950000, 150000, mode="short_only")
        self.assertIs(choose([hybrid, short])[0], hybrid)

    def test_hybrid_unicycler_not_dismissed(self):
        hybrid = row("Hybracter", 5000000, 5000000, "True")
        other = row("Unicycler", 4950000, 150000, mode="hybrid")
        self.assertIsNone(choose([hybrid, other])[0])

    def test_log_and_circular_screen(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "unicycler.log").write_text("Command: /bin/unicycler -1 r1.fq -2 r2.fq -l long.fq\n")
            self.assertEqual(read_mode(root, dict(assembly_method="Unicycler", source_log="unicycler.log")), "hybrid")
            path = root / "assembly.fasta"
            path.write_text(">1 circular=true\nACGT\n>2\nACGT\n")
            self.assertEqual(short_circles(path), [("1", 4)])
