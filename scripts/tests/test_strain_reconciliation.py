"""Regression tests for isolate reconciliation."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "reconcile", Path(__file__).resolve().parents[1] / "reconcile_strain_identifiers.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def run(project, sample):
    return {"project_directory": project, "sample_id": sample}


class ReconciliationTests(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(mod.canonical("NCPPB-113"), "NCPPB_113")
        self.assertEqual(mod.canonical("NCPPB113"), "NCPPB_113")
        self.assertEqual(mod.canonical("whri 3851a"), "WHRI_3851A")
        self.assertIsNone(mod.canonical("NCPPB_113_ricini"))
        self.assertIsNone(mod.canonical("NNCPPB_900"))

    def test_pending_not_merged(self):
        runs = [run("A", "NCPPB_900"), run("A", "NNCPPB_900")]
        alias = dict(project_directory="A", sample_id="NNCPPB_900",
                     proposed_isolate_id="NCPPB_900", status="pending", note="Possible typo")
        self.assertEqual(len(mod.reconcile(runs, [alias])), 2)
        alias["status"] = "approved"
        alias["note"] = "Verified against manifest (test fixture)"
        self.assertEqual(len(mod.reconcile(runs, [alias])), 1)

    def test_local_scope(self):
        self.assertEqual(len(mod.reconcile([run("A", "P765"), run("B", "P765")], [])), 2)

    def test_punctuation_grouping(self):
        self.assertEqual(len(mod.reconcile([run("A", "NCPPB113"), run("B", "NCPPB_113")], [])), 1)
