"""Tests for conservative recommendation rules."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recommend_preferred_assemblies import choose, read_mode, short_circles, recommendations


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

    def test_invalidated_run_not_selected_or_compared(self):
        old = row("Hybracter", 9000000, 9000000, "True")
        new = row("Hybracter", 5000000, 5000000, "True")
        for record, directory in ((old, "old"), (new, "new")):
            record.update(run_directory=directory, sample_id="NCPPB_1",
                          source_log="", historical_name_flag="yes" if directory == "old" else "no",
                          assembly_fasta=directory + ".fasta")
        groups = {"NCPPB_1": [(old, "collection_identifier"), (new, "collection_identifier")]}
        exclusions = {("old", "NCPPB_1"): {}}
        result, = recommendations(Path("."), groups, [], exclusions)
        self.assertEqual(result["preferred_fasta"], "new.fasta")
        self.assertEqual(result["assembly_count"], 2)
        self.assertEqual(result["eligible_assembly_count"], 1)
        self.assertEqual(result["invalidated_assembly_count"], 1)
        self.assertEqual(result["alternative_fastas"], "")
        self.assertNotIn("length_disagreement", result["review_flags"])
        pref = dict(isolate_key="NCPPB_1", run_directory="old", sample_id="NCPPB_1", note="test")
        with self.assertRaises(ValueError):
            recommendations(Path("."), groups, [pref], exclusions)

    def test_all_invalidated(self):
        record = row("Hybracter", 5000000, 5000000, "True")
        record.update(run_directory="old", sample_id="NCPPB_1")
        result, = recommendations(Path("."), {"NCPPB_1": [(record, "collection_identifier")]},
                                  [], {("old", "NCPPB_1"): {}})
        self.assertEqual(result["recommendation_status"], "review")
        self.assertEqual(result["preferred_fasta"], "")
        self.assertEqual(result["eligible_assembly_count"], 0)
