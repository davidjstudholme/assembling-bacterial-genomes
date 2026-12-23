import importlib.util
from pathlib import Path
import tempfile
import unittest
import tarfile

spec = importlib.util.spec_from_file_location(
    "shortread", Path(__file__).resolve().parents[1] / "prepare_ncbi_shortread.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TestPrepare(unittest.TestCase):
    def test_batches_and_omissions(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root, qc, dest = [base / x for x in ("repo", "qc", "out")]
            for directory in (root / "short-read-first", qc / "input",
                              qc / "checkm2", qc / "gtdbtk-ani", dest):
                directory.mkdir(parents=True)
            plan, checkm, ani, reads = [], [], [], []
            for sample, (project, bp, bs, organism, strain, release, tax) in m.SAMPLES.items():
                source = root / project / "unicycler-short-reads" / sample / "assembly.fasta"
                source.parent.mkdir(parents=True)
                source.write_text(">long depth=10\n" + "ACGT"*5000 +
                                  "\n>short\n" + "C"*100 + "\n")
                (qc / "input" / f"{sample}.fna").write_bytes(source.read_bytes())
                f1, f2 = f"{sample}_R1.fq.gz", f"{sample}_R2.fq.gz"
                plan.append(dict(sample=sample, project=project, r1_status="found",
                                 r2_status="found", r1_filename=f1, r2_filename=f2,
                                 r1_path=f1, r2_path=f2))
                checkm.append(dict(Name=sample, Completeness=100, Contamination=0.5,
                                   Genome_Size=20100, Total_Contigs=2))
                ani.append(dict(user_genome=sample, reference_taxonomy=tax,
                                satisfies_gtdb_circumscription_criteria="True",
                                skani_ani=98, skani_af=0.9))
                for f in (f1, f2):
                    reads.append(dict(file=f, format="FASTQ", num_seqs=1000, sum_len=2000000))
            for path, records in [(root/"short-read-first/assembly_plan.tsv", plan),
                                  (qc/"checkm2/quality_report.tsv", checkm),
                                  (qc/"gtdbtk-ani/gtdbtk.ani_closest.tsv", ani),
                                  (qc/"input-read-stats.tsv", reads)]:
                m.table(path, list(records[0]), records)
            audit = m.prepare(root, qc, dest)
            self.assertEqual(len(audit), 4)
            self.assertTrue(all(x["omitted_bp"] == 100 for x in audit))
            self.assertTrue(all(x["nominal_coverage_x"] == "200.00" for x in audit))
            archives = sorted((dest/"archives").glob("*.tar.gz"))
            self.assertEqual(len(archives), 2)
            counts = []
            for archive in archives:
                with tarfile.open(archive, "r:gz") as t:
                    counts.append(len(t.getmembers()))
                    self.assertTrue(all(x.name.endswith(".fsa") for x in t.getmembers()))
            self.assertEqual(sorted(counts), [1, 3])
            self.assertEqual(len(m.rows(dest/"contig_audit.tsv")), 8)
            self.assertTrue(any("identity-review" in x.name for x in archives))


if __name__ == "__main__":
    unittest.main()
