import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.gp_csv import validate_gp_csv

FIXTURE = Path(__file__).parent / "fixtures" / "gp.synthetic.csv"


def sample_rows():
    reader = csv.DictReader(io.StringIO(FIXTURE.read_text(encoding="utf-8")))
    return reader.fieldnames, list(reader)


def csv_bytes(fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


class GPValidationTest(unittest.TestCase):
    def test_valid_fixture_preserves_six_digit_identifier_and_reports_missing_publication(self):
        records, rejects, report = validate_gp_csv(FIXTURE.read_bytes(), object_id=123456)
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["creation_date_explicit_utc_fraction"], 0.5)
        self.assertEqual(report["epoch_start_utc"], "2025-01-01T00:00:00.123456Z")
        self.assertEqual([row["NORAD_CAT_ID"] for row in records], [123456, 123456])
        self.assertEqual([row["creation_date_status"] for row in records], ["explicit_utc", "missing"])
        self.assertEqual(rejects, [])

    def test_missing_header_and_missing_value_are_distinct(self):
        fields, rows = sample_rows()
        _, rejects, report = validate_gp_csv(csv_bytes([f for f in fields if f != "BSTAR"], rows),
                                             object_id=123456)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["missing_required_columns"], ["BSTAR"])
        self.assertEqual(len(rejects), 2)
        rows[0]["BSTAR"] = ""
        records, rejects, report = validate_gp_csv(csv_bytes(fields, rows), object_id=123456)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(rejects[0]["fields"], ["BSTAR"])
        self.assertEqual(records[0]["source_row"], 2)

    def test_epoch_object_and_numeric_rejections(self):
        fields, rows = sample_rows()
        for field, value, reason in (
            ("EPOCH", "2025-02-30T00:00:00", "invalid_epoch"),
            ("NORAD_CAT_ID", "44885", "object_mismatch"),
            ("OBJECT_ID", "2019-093G", "designator_mismatch"),
            ("ECCENTRICITY", "1", "out_of_range"),
            ("MEAN_MOTION", "NaN", "invalid_number"),
            ("INCLINATION", "181", "out_of_range"),
            ("MEAN_ANOMALY", "360", "out_of_range"),
        ):
            with self.subTest(field=field):
                row = {**rows[0], field: value}
                _, rejects, _ = validate_gp_csv(csv_bytes(fields, [row]), object_id=123456,
                                                 expected_designator="2024-001ZZ")
                self.assertEqual(rejects[0]["reason"], reason)

    def test_publication_values_never_fall_back_to_epoch(self):
        fields, rows = sample_rows()
        rows[0]["CREATION_DATE"] = "malformed"
        rows[1]["CREATION_DATE"] = "2025-01-02 03:04:05"
        records, _, report = validate_gp_csv(csv_bytes(fields, rows), object_id=123456)
        self.assertEqual(report["creation_date_status_counts"], {"invalid": 1, "timezone_unconfirmed": 1})
        self.assertTrue(all(row["CREATION_DATE_UTC"] is None for row in records))
        records, _, report = validate_gp_csv(csv_bytes([f for f in fields if f != "CREATION_DATE"], rows),
                                             object_id=123456)
        self.assertIn("CREATION_DATE", report["absent_optional_columns"])
        self.assertEqual(report["creation_date_status_counts"], {"missing": 2})

    def test_repeated_epoch_revisions_and_identical_duplicate(self):
        fields, rows = sample_rows()
        revised = {**rows[0], "GP_ID": "3", "ELEMENT_SET_NO": "2", "MEAN_MOTION": "15.14"}
        records, rejects, report = validate_gp_csv(csv_bytes(fields, [rows[0], rows[0], revised]),
                                                   object_id=123456)
        self.assertEqual([row["source_row"] for row in records], [1, 3])
        self.assertEqual(rejects[0]["duplicate_of"], 1)
        self.assertEqual(report["repeated_epoch_groups"], 1)
        self.assertEqual(records[0]["same_epoch_group_size"], 2)
        inconsistent = {**revised, "GP_ID": "1"}
        records, rejects, report = validate_gp_csv(csv_bytes(fields, [rows[0], inconsistent]),
                                                   object_id=123456)
        self.assertEqual(records, [])
        self.assertEqual(report["rejection_counts"], {"conflicting_gp_id": 2})

    def test_explicit_metadata_omissions_never_override_contradictions(self):
        fields, rows = sample_rows()
        reduced = [f for f in fields if f != "REF_FRAME"]
        records, _, report = validate_gp_csv(csv_bytes(reduced, rows), object_id=123456)
        self.assertEqual(report["status"], "failed")
        records, _, report = validate_gp_csv(csv_bytes(reduced, rows), object_id=123456,
                                             permitted_omissions=("REF_FRAME",))
        self.assertEqual(records[0]["metadata_assumptions"], ["REF_FRAME"])
        rows[0]["REF_FRAME"] = "GCRF"
        _, rejects, _ = validate_gp_csv(csv_bytes(fields, rows), object_id=123456,
                                         permitted_omissions=("REF_FRAME",))
        self.assertEqual(rejects[0]["reason"], "incompatible_metadata")

    def test_empty_invalid_and_malformed_csv_are_file_failures(self):
        for raw, reason in (
            (b"", "empty_csv"), (b"\xff", "invalid_utf8"),
            (FIXTURE.read_bytes() + b'"unfinished', "csv_parse_error"),
        ):
            with self.subTest(reason=reason):
                accepted, rejected, summary = validate_gp_csv(raw, object_id=123456)
                self.assertEqual(summary["file_error"], reason)
                self.assertEqual(summary["status"], "failed")
                self.assertEqual(summary["source_rows_read"], len(accepted) + len(rejected))
