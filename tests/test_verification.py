import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sgp4_hybrid.verification import _run_tests, run_verification


class VerificationTest(unittest.TestCase):
    def test_success_links_distinct_audits_and_matching_manifest(self):
        real = ROOT / "configs" / "inventory.brazilian_candidates.json"
        with TemporaryDirectory() as storage:
            with patch("sgp4_hybrid.verification._run_tests", return_value={"status": "passed", "ran": 14}):
                path, report = run_verification(storage_root=storage, real_inventory=real)
                later, synthetic_only = run_verification(storage_root=storage)
            self.assertEqual(report, json.loads(path.read_text(encoding="utf-8")))
            self.assertEqual(report["status"], "passed")
            self.assertEqual(report["runtime"], "local")
            self.assertNotEqual(path.parent, later.parent)
            self.assertEqual(synthetic_only["audits"]["real"]["status"], "not_requested")
            outputs = report["output_locations"]
            for kind in ("synthetic", "real"):
                audit_path = path.parent / outputs[f"{kind}_audit"]
                self.assertEqual(audit_path.parent.name, kind)
                audit = json.loads(audit_path.read_text(encoding="utf-8"))
                self.assertEqual(audit["dataset_kind"], kind)
                self.assertNotIn("unresolved_questions", audit["candidates"][0])
            manifest = json.loads((path.parent / outputs["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["run_id"], report["run_id"])
            self.assertEqual(manifest["status"], report["status"])
            self.assertEqual(manifest["inputs"], report["inputs"])
            self.assertEqual(report["inputs"][1]["sha256"], sha256(real.read_bytes()).hexdigest())
            self.assertTrue(all((path.parent / name).is_file() for name in outputs.values()))

    def test_failed_or_incomplete_tests_cannot_publish_success(self):
        for status in ("failed", "incomplete"):
            with self.subTest(status=status), TemporaryDirectory() as storage:
                with patch("sgp4_hybrid.verification._run_tests", return_value={"status": status}):
                    path, report = run_verification(storage_root=storage)
                self.assertTrue(path.is_file())
                self.assertEqual(report["status"], "failed")
                self.assertEqual(report["audits"]["synthetic"]["status"], "passed")
                self.assertEqual(report["errors"][0]["stage"], "tests")

    def test_exceptions_and_invalid_real_selection_are_recorded_without_raw_details(self):
        fixture = ROOT / "tests" / "fixtures" / "inventory.synthetic.json"
        with TemporaryDirectory() as storage:
            with patch("sgp4_hybrid.verification._run_tests", side_effect=RuntimeError("private test detail")):
                path, report = run_verification(storage_root=storage, real_inventory=fixture)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["tests"]["error_type"], "RuntimeError")
            self.assertEqual(report["audits"]["real"]["status"], "failed")
            self.assertFalse((path.parent / "real").exists())
            for output in path.parent.rglob("*.txt"):
                self.assertNotIn("private test detail", output.read_text(encoding="utf-8"))

    def test_subprocess_counts_failures_and_rejects_empty_or_skipped_suite(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            tests = root / "tests"
            tests.mkdir()
            self.assertEqual(_run_tests(root)["status"], "incomplete")
            test_file = tests / "test_example.py"
            test_file.write_text(
                "import unittest\n"
                "class Example(unittest.TestCase):\n"
                "    def test_failure(self):\n"
                "        self.fail('private diagnostic')\n"
                "    @unittest.skip('pending')\n"
                "    def test_skip(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            result = _run_tests(root)
            self.assertEqual((result["status"], result["ran"], result["failures"], result["skipped"]),
                             ("failed", 2, 1, 1))
