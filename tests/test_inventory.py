import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.inventory import audit_inventory, export_inventory, load_inventory, validate_inventory

FIXTURE = Path(__file__).parent / "fixtures" / "inventory.synthetic.json"


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.document = load_inventory(FIXTURE)
        self.first, self.second, _ = self.document["candidates"]

    def test_audit_preserves_large_id_and_unknown_coverage(self):
        self.assertEqual(self.first["norad_catalog_id"], 987654321)
        audit = audit_inventory(self.document)
        self.assertEqual(audit["dataset_kind"], "synthetic")
        self.assertEqual(audit["coverage_status"], {"verified": 0, "verified_empty": 0, "unknown": 3})
        self.assertIn("coverage", audit["candidates"][0]["missing_fields"])
        self.assertEqual(audit["counts"]["eligibility_status"]["excluded"], 1)

    def test_duplicate_identifiers(self):
        self.second.update(norad_catalog_id=self.first["norad_catalog_id"],
                           sources=self.first["sources"], identity_evidence=["fixture"])
        with self.assertRaisesRegex(ValueError, "duplicate catalog ID"):
            validate_inventory(self.document)

    def test_duplicate_aliases_include_normalized_mission_names(self):
        self.second["aliases"] = ["  synthetic  br ALPHA  "]
        with self.assertRaisesRegex(ValueError, "duplicate name or alias"):
            validate_inventory(self.document)
        self.second["aliases"] = [self.first["mission_name"].lower()]
        with self.assertRaisesRegex(ValueError, "duplicate name or alias"):
            validate_inventory(self.document)

    def test_missing_required_fields_and_provenance(self):
        self.first["identity_evidence"] = []
        with self.assertRaisesRegex(ValueError, "identity provenance"):
            validate_inventory(self.document)
        self.first["identity_evidence"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "missing provenance"):
            validate_inventory(self.document)
        del self.first["mission_name"]
        with self.assertRaisesRegex(ValueError, "missing required fields"):
            validate_inventory(self.document)

    def test_cohort_and_eligibility_require_evidence(self):
        self.first["candidate_cohort"] = "international"
        with self.assertRaisesRegex(ValueError, "international classification"):
            validate_inventory(self.document)
        self.first["candidate_cohort"] = "brazilian"
        self.first["eligibility_status"] = "eligible"
        with self.assertRaisesRegex(ValueError, "verified identity, role"):
            validate_inventory(self.document)
        self.first["leo_evidence"] = ["fixture"]
        self.first["coverage"] = {
            "start_date": "2024-02-01", "end_date": "2024-12-01",
            "source_id": "fixture", "record_count": 11, "product": "Synthetic GP product",
        }
        validate_inventory(self.document)
        self.assertEqual(audit_inventory(self.document)["coverage_status"]["verified"], 1)

    def test_coverage_dates_and_source_status(self):
        coverage = {
            "start_date": "2023-12-01", "end_date": "2024-02-01",
            "source_id": "fixture", "record_count": None, "product": "Synthetic GP product",
        }
        self.first["coverage"] = coverage
        with self.assertRaisesRegex(ValueError, "predates launch"):
            validate_inventory(self.document)
        coverage["start_date"] = "2024-03-01"
        with self.assertRaisesRegex(ValueError, "contradict"):
            validate_inventory(self.document)
        coverage.update(start_date=None, end_date=None, record_count=0)
        self.assertEqual(audit_inventory(self.document)["coverage_status"]["verified_empty"], 1)
        self.first["sources"]["fixture"]["status"] = "pending"
        with self.assertRaisesRegex(ValueError, "verified source reference"):
            validate_inventory(self.document)

    def test_export_is_stable_across_candidate_order_and_reload(self):
        with TemporaryDirectory() as folder:
            first = Path(folder) / "first.json"
            second = Path(folder) / "second.json"
            export_inventory(self.document, first)
            reloaded = load_inventory(first)
            reloaded["candidates"].reverse()
            export_inventory(reloaded, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
