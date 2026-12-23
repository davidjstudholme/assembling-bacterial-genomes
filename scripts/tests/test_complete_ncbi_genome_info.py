import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("coverage", Path(__file__).parents[1] / "complete_ncbi_genome_info.py")
cov = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cov)


class CoverageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.qc = self.root / "si-dec-2026/hybracter-hybrid/processing/qc/seqkit"
        self.qc.mkdir(parents=True)
        self.row = dict(project="si-dec-2026", sample="4", biosample="SAMN66383384",
                        output_path="si-dec-2026_4.fsa", output_bp="5142236")
        self.stats("long", "4_filt_trim.fastq.gz", 18212, 479816877)
        self.stats("r1", "4_1.fastq.gz", 5027580, 714444503)
        self.stats("r2", "4_2.fastq.gz", 5027580, 714202026)

    def stats(self, tag, filename, nreads, bp):
        (self.qc / f"4_{tag}.txt").write_text(
            "file\tformat\ttype\tnum_seqs\tsum_len\n"
            f"qc/{filename}\tFASTQ\tDNA\t{nreads}\t{bp}\n")

    def test_real_isolate4_counts(self):
        m = cov.coverage(self.root, self.row)
        self.assertEqual(m["assembly_bp"], 5142236)
        self.assertEqual(m["reported_coverage"], "371x")
        self.assertEqual(m["ont_bp"], 479816877)

    def test_mismatched_mates(self):
        self.stats("r2", "4_2.fastq.gz", 5027579, 714202026)
        with self.assertRaisesRegex(ValueError, "mate counts differ"):
            cov.coverage(self.root, self.row)

    def test_wrong_sample(self):
        self.stats("r1", "5_1.fastq.gz", 5027580, 714444503)
        with self.assertRaisesRegex(ValueError, "unexpected read input"):
            cov.coverage(self.root, self.row)


if __name__ == "__main__":
    unittest.main()
