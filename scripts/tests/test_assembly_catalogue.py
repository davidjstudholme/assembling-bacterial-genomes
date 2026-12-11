"""Small regression tests; run with python3 -m unittest discover -s scripts/tests."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

spec = importlib.util.spec_from_file_location(
    "catalogue", Path(__file__).resolve().parents[1] / "generate_assembly_catalogue.py"
)
catalogue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalogue)


class CatalogueTests(unittest.TestCase):
    def test_fasta_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assembly.fasta"
            path.write_text(">one circular=true\nACGTNN\n>two\nGGCC\n>three\nAA\n")
            result = catalogue.fasta_stats(path)
            self.assertEqual(result["assembly_length_bp"], 12)
            self.assertEqual(result["contig_count"], 3)
            self.assertEqual(result["n50_bp"], 6)
            self.assertEqual(result["l50"], 1)
            self.assertEqual(result["gc_percent"], "60.0000")
            self.assertEqual(result["ambiguous_bases"], 2)
            self.assertEqual(result["n_bases"], 2)
            self.assertEqual(result["_circular"], 1)

    def test_unicycler_variant(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            relative = "PRJNA123/NCPPB_1.unfiltered.unicycler/assembly.fasta"
            path = root / relative
            path.parent.mkdir(parents=True)
            path.write_text(">one circular=true\nACGT\n")
            row, = catalogue.collect_unicycler(root, [relative], {relative})
            self.assertEqual(row["sample_id"], "NCPPB_1")
            self.assertEqual(row["assembly_variant"], "unfiltered")
            self.assertEqual(row["circular_contigs"], 1)
            self.assertEqual(row["bioproject"], "PRJNA123")
            self.assertNotIn("hybracter_complete", row)

    def test_empty_contig_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assembly.fasta"
            path.write_text(">one\n>two\nACGT\n")
            with self.assertRaises(ValueError):
                catalogue.fasta_stats(path)


    def test_spades_final_contigs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            relative = "X_fragariae/04_spades/NCPPB_1469.spades/contigs.fasta"
            path = root / relative
            path.parent.mkdir(parents=True)
            path.write_text(">NODE_1_length_6_cov_10\nACGTNN\n>NODE_2_length_4_cov_20\nGGCC\n")
            log = (path.parent / "spades.log").relative_to(root).as_posix()
            row, = catalogue.collect_spades(root, [relative], {relative, log})
            self.assertEqual(row["sample_id"], "NCPPB_1469")
            self.assertEqual(row["assembly_method"], "SPAdes")
            self.assertEqual(row["assembly_length_bp"], 10)
            self.assertEqual(row["n50_bp"], 6)
            self.assertEqual(row["circular_contigs"], "")
            self.assertEqual(row["source_log"], log)
            self.assertEqual(row["bioproject"], "")
            self.assertNotIn("hybracter_complete", row)


if __name__ == "__main__":
    unittest.main()
