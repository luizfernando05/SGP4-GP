import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.gp_run import inspect_gp_file

FIXTURE = Path(__file__).parent / "fixtures" / "gp.synthetic.csv"


class GPInspectionTest(unittest.TestCase):
    def test_unique_bundles_preserve_raw_file_and_record_stable_hash(self):
        with TemporaryDirectory() as storage:
            snapshot = FIXTURE.read_bytes()
            options = {"dataset_kind": "synthetic", "object_id": 123456, "storage_root": storage}
            first, report = inspect_gp_file(FIXTURE, **options)
            second, _ = inspect_gp_file(FIXTURE, **options)
            self.assertEqual(report["status"], "passed")
            self.assertNotEqual(first, second)
            self.assertEqual(FIXTURE.read_bytes(), snapshot)
            for out in (first, second):
                manifest = json.loads((out / "manifest.txt").read_text(encoding="utf-8"))
                self.assertEqual(manifest["inputs"][0]["sha256"], hashlib.sha256(snapshot).hexdigest())
                self.assertEqual(len((out / "normalized_records.jsonl").read_text().splitlines()), 2)
                self.assertEqual(json.loads((out / "rejections.txt").read_text())["rejections"], [])
                self.assertTrue((out / "validation_report.txt").is_file())

    def test_io_and_initialization_failures_never_report_success(self):
        with TemporaryDirectory() as storage:
            options = {"dataset_kind": "synthetic", "object_id": 123456, "storage_root": storage}
            run, report = inspect_gp_file(Path(storage) / "missing.csv", **options)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["error_type"], "FileNotFoundError")
            with patch("sgp4_hybrid.gp_run.initialize_omm_record", side_effect=ValueError("private diagnostic")):
                run, report = inspect_gp_file(FIXTURE, check_initialization=True, **options)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["initialization"]["status"], "failed")
            self.assertNotIn("private diagnostic", (run / "validation_report.txt").read_text())

    def test_manual_provenance_requires_matching_hash_and_completed_transfer(self):
        with TemporaryDirectory() as storage:
            folder = Path(storage)
            source = folder / "test_only.csv"
            snapshot = FIXTURE.read_bytes().replace(b"123456", b"44885").replace(b"2024-001ZZ", b"2019-093G")
            source.write_bytes(snapshot)
            ledger = folder / "acquisition.json"
            metadata = {
                "source_product": "Space-Track GP_History", "format": "CSV", "norad_cat_id": 44885,
                "scope": "all_available_history", "transfer_status": "completed",
                "retrieved_at_utc": "2025-01-03T12:00:00Z", "sha256": hashlib.sha256(snapshot).hexdigest(),
                "unapproved_field": "do not copy",
            }
            options = {"dataset_kind": "provider", "object_id": 44885, "storage_root": storage,
                       "expected_designator": "2019-093G", "acquisition_record": ledger}
            ledger.write_text(json.dumps(metadata))
            root, report = inspect_gp_file(source, **options)
            self.assertEqual(report["provenance_status"], "hash_and_metadata_checked")
            self.assertEqual(report["status"], "passed")
            self.assertNotIn("do not copy", (root / "manifest.txt").read_text())
            for corrupt in ({"sha256": "wrong"}, {"transfer_status": "partial"}):
                ledger.write_text(json.dumps({**metadata, **corrupt}))
                _, report = inspect_gp_file(source, **options)
                self.assertEqual(report["status"], "failed")

    def test_bundled_fixture_cannot_be_registered_as_provider_input(self):
        with TemporaryDirectory() as storage:
            _, report = inspect_gp_file(FIXTURE, dataset_kind="provider", object_id=123456,
                                        storage_root=storage)
            self.assertEqual(report["status"], "failed")
