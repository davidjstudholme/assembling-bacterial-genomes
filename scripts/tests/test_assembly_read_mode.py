"""Read-mode parser regression tests."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly_read_mode import read_mode


class ReadModeTests(unittest.TestCase):
    def parse(self, log):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "unicycler.log").write_text(log)
            return read_mode(root, {"assembly_method": "Unicycler",
                                    "source_log": "unicycler.log"})

    def test_legacy_runner(self):
        self.assertEqual(self.parse(
            "Command: /opt/Unicycler-0.5.1/unicycler-runner.py -1 a.fq -2 b.fq -o sample\n"
            "Command: /bin/spades.py -1 a.fq -2 b.fq\n"), "short_only")

    def test_python_runner(self):
        self.assertEqual(self.parse(
            "Command: python3 /opt/unicycler-runner.py --short1=a.fq --short2=b.fq --long=c.fq\n"), "hybrid")

    def test_conflicting_modes(self):
        self.assertEqual(self.parse(
            "Command: unicycler -1 a.fq -2 b.fq\n"
            "Command: unicycler -1 a.fq -2 b.fq -l c.fq\n"), "unknown")

    def test_unrecognised_command(self):
        self.assertEqual(self.parse("Command: spades.py -1 a.fq -2 b.fq\n"), "unknown")
