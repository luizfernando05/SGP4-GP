import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sgp4_hybrid.inventory import load_inventory, validate_inventory
from sgp4_hybrid.inventory_run import save_inventory_audit

FIXTURE = ROOT / "tests" / "fixtures" / "inventory.synthetic.json"
SEED = ROOT / "configs" / "inventory.brazilian_candidates.json"


class InventoryRunTest(unittest.TestCase):
    def test_real_seed_requires_real_selection_and_keeps_eligibility_pending(self):
        with self.assertRaisesRegex(ValueError, "expected a synthetic inventory"):
            load_inventory(SEED, expected_kind="synthetic")
        real = load_inventory(SEED, expected_kind="real")
        self.assertTrue(real["candidates"])
        self.assertTrue(all(row["eligibility_status"] == "pending" and row["coverage"] is None
                            for row in real["candidates"]))
        synthetic = load_inventory(FIXTURE)
        real["candidates"].append(synthetic["candidates"][0])
        with self.assertRaisesRegex(ValueError, "record_kind"):
            validate_inventory(real)

    def test_real_catalog_id_requires_identity_provenance(self):
        real = load_inventory(SEED, expected_kind="real")
        real["candidates"][0]["identity_evidence"] = []
        with self.assertRaisesRegex(ValueError, "requires identity provenance"):
            validate_inventory(real)

    def test_save_isolated_from_checkout_and_records_audited_input(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            checkout = root / "checkout"
            storage = root / "Drive Example"
            checkout.mkdir()
            storage.mkdir()
            with self.assertRaisesRegex(ValueError, "expected a real inventory"):
                save_inventory_audit(FIXTURE, expected_kind="real",
                                     project_root=checkout, storage_root=storage)
            self.assertFalse((storage / "outputs").exists())
            report, manifest = save_inventory_audit(
                FIXTURE, expected_kind="synthetic", project_root=checkout, storage_root=storage,
            )
            self.assertEqual(report.parent.parent, storage / "outputs" / "inventory_audits" / "synthetic")
            self.assertFalse((checkout / "outputs").exists())
            audit = json.loads(report.read_text(encoding="utf-8"))
            run = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(audit["dataset_kind"], "synthetic")
            self.assertEqual(run["run_id"], report.parent.name)
            self.assertEqual(run["inputs"][0]["sha256"], sha256(FIXTURE.read_bytes()).hexdigest())
            self.assertEqual(run["outputs"], [str(report), str(manifest)])
            next_report, _ = save_inventory_audit(
                FIXTURE, expected_kind="synthetic", project_root=checkout, storage_root=storage,
            )
            self.assertNotEqual(report, next_report)
            self.assertTrue(report.exists())

    def test_missing_storage_root_is_not_created(self):
        with TemporaryDirectory() as folder:
            missing = Path(folder) / "unmounted"
            with self.assertRaises(FileNotFoundError):
                save_inventory_audit(FIXTURE, expected_kind="synthetic",
                                     project_root=ROOT, storage_root=missing)
            self.assertFalse(missing.exists())
