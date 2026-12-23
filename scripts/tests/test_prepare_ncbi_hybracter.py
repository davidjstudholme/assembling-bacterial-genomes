import importlib.util
import hashlib
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("prep", Path(__file__).parents[1] / "prepare_ncbi_hybracter.py")
prep = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prep)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "test_final.fasta"
        self.stats = self.path.with_name("test_per_contig_stats.tsv")

    def fixture(self, records, complete=True):
        self.path.write_text("".join(f">{i} len={len(s)}\n{s}\n" for i, s, _, _ in records))
        self.stats.write_text("contig_name\tlength\tcontig_type\tcircular\n" + "".join(
            f"{i}\t{len(s)}\t{k}\t{c}\n" for i, s, k, c in records))
        return {"Total_assembly_length": str(sum(len(s) for _, s, _, _ in records)),
                "Number_of_contigs": str(len(records)), "Longest_contig_coverage": "50"}

    def test_complete_with_plasmid(self):
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", "ACGT"*100, "plasmid", "True")])
        output, audit, issues = prep.prepare(self.path, summary, "[organism=Example species] [strain=X]", True)
        self.assertFalse(issues)
        self.assertIn("[location=chromosome] [topology=circular] [completeness=complete]", output[0][0])
        self.assertIn("[plasmid-name=unnamed1]", output[1][0])
        self.assertEqual(audit[0]["input_sequence_sha256"], audit[0]["output_sequence_sha256"])

    def test_incomplete_and_trim(self):
        summary = self.fixture([("contig1", "NN" + "ACGT"*1000000 + "N", "", "")])
        output, audit, issues = prep.prepare(self.path, summary, "[organism=Example species] [strain=X]", False)
        self.assertFalse(issues)
        self.assertNotIn("topology", output[0][0])
        self.assertEqual(audit[0]["terminal_ns_removed"], 3)
        self.assertEqual(len(output[0][1]), 4000000)

    def test_short_and_ambiguous(self):
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", "ACGT"*30+"N", "plasmid", "False")])
        _, _, issues = prep.prepare(self.path, summary, "source", True)
        self.assertTrue(any("under 200" in i for i in issues))
        self.assertTrue(any("non-circular" in i for i in issues))

    def test_multiple_chromosomes(self):
        summary = self.fixture([("chr1", "ACGT"*600000, "chromosome", "True"),
                                ("chr2", "ACGT"*600000, "chromosome", "True")])
        _, _, issues = prep.prepare(self.path, summary, "source", True)
        self.assertTrue(any("2 chromosome assignments" in i for i in issues))

    def test_reverse_complement_rotation_duplicate(self):
        first = "ACGTCCTAGGA" * 30 + "TAC"
        reverse = first.translate(str.maketrans("ACGT", "TGCA"))[::-1]
        second = reverse[19:] + reverse[:19]
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", first, "plasmid", "True"),
                                ("p2", second, "plasmid", "True")])
        output, audit, issues = prep.prepare(self.path, summary, "source", True)
        self.assertEqual(len(output), 3)
        self.assertNotEqual(audit[1]["input_sequence_sha256"], audit[2]["input_sequence_sha256"])
        self.assertTrue(any("duplicate sequence" in i and "reverse complement and circular rotation" in i
                            for i in issues))
        self.assertIsNone(prep.sequence_equivalence(first, second, False))

    def test_identical_and_distinct_same_length_plasmids(self):
        first = "ACGTCCTAGGA" * 30 + "TAC"
        self.assertEqual(prep.sequence_equivalence(first, first, False), "identical")
        second = first[:-1] + "G"
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", first, "plasmid", "True"),
                                ("p2", second, "plasmid", "True")])
        _, _, issues = prep.prepare(self.path, summary, "source", True)
        self.assertTrue(any("same-length plasmids" in i for i in issues))
        self.assertFalse(any("duplicate sequence" in i for i in issues))

    def test_approved_curation(self):
        first = "ACGTCCTAGGA" * 30 + "TAC"
        reverse = first.translate(str.maketrans("ACGT", "TGCA"))[::-1]
        second = reverse[19:] + reverse[:19]
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", first, "plasmid", "True"),
                                ("p2", second, "plasmid", "True")])
        d = dict(drop_seqid="p2", keep_seqid="p1",
                 drop_sha256=hashlib.sha256(second.encode()).hexdigest(),
                 keep_sha256=hashlib.sha256(first.encode()).hexdigest(),
                 reason="approved identical circular plasmid")
        raw = self.path.read_bytes()
        output, audit, issues = prep.prepare(self.path, summary, "source", True, [d])
        self.assertFalse(issues)
        self.assertEqual(len(output), 2)
        self.assertEqual(output[1][1], first)
        self.assertEqual(audit[2]["curation_action"], "removed_exact_duplicate")
        self.assertEqual(audit[2]["output_bp"], 0)
        self.assertEqual(audit[2]["curation_kept_seqid"], "p1")
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(len(audit), 3)
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            prep.prepare(self.path, summary, "source", True, [dict(d, drop_sha256="wrong")])
        with self.assertRaisesRegex(ValueError, "conflicting"):
            prep.prepare(self.path, summary, "source", True, [d, d])

    def test_curate_non_equivalent_rejected(self):
        first = "ACGT"*100
        second = first[:-1] + "A"
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True"),
                                ("p1", first, "plasmid", "True"),
                                ("p2", second, "plasmid", "True")])
        d = dict(drop_seqid="p2", keep_seqid="p1",
                 drop_sha256=hashlib.sha256(second.encode()).hexdigest(),
                 keep_sha256=hashlib.sha256(first.encode()).hexdigest(),
                 reason="test")
        with self.assertRaisesRegex(ValueError, "no longer exactly circular-equivalent"):
            prep.prepare(self.path, summary, "source", True, [d])

    def test_corrupted_stats(self):
        summary = self.fixture([("chr", "ACGT"*1000000, "chromosome", "True")])
        self.stats.write_text("contig_name\tlength\tcontig_type\tcircular\nchr\t5\tchromosome\tTrue\n")
        with self.assertRaisesRegex(ValueError, "length disagreement"):
            prep.prepare(self.path, summary, "source", True)

    def test_metadata(self):
        self.assertEqual(prep.source_qualifiers(("PRJNA123", "SAMN123", "Example species", "A (1)"), "strain"),
                         "[organism=Example species] [strain=A (1)]")
        with self.assertRaises(ValueError):
            prep.source_qualifiers(("", "", "", ""), "strain")


if __name__ == "__main__":
    unittest.main()
