"""Validate a single-object GP CSV snapshot and retain source row lineage."""
import csv
import io
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

METADATA = {
    "CENTER_NAME": "EARTH",
    "REF_FRAME": "TEME",
    "TIME_SYSTEM": "UTC",
    "MEAN_ELEMENT_THEORY": "SGP4",
}
ANGLES = ("RA_OF_ASC_NODE", "ARG_OF_PERICENTER", "MEAN_ANOMALY")
NUMERIC = (
    "MEAN_MOTION", "ECCENTRICITY", "INCLINATION", *ANGLES,
    "BSTAR", "MEAN_MOTION_DOT", "MEAN_MOTION_DDOT",
)
INTEGERS = ("EPHEMERIS_TYPE", "ELEMENT_SET_NO", "REV_AT_EPOCH")
OMM_FIELDS = (
    "NORAD_CAT_ID", "EPOCH", "OBJECT_ID", "CLASSIFICATION_TYPE", *NUMERIC, *INTEGERS,
)
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?P<offset>Z|\+00:00)?"
)


class InvalidField(ValueError):
    """A validation reason that can be saved without including raw input."""

    def __init__(self, field, reason):
        self.field = field
        self.reason = reason


def timestamp(value):
    """Read an ISO timestamp with microsecond precision and optional UTC marker."""
    match = TIMESTAMP.fullmatch(value)
    if not match:
        raise ValueError("Unsupported timestamp format")
    normalized = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return normalized.replace(tzinfo=None).isoformat(timespec="microseconds"), bool(match["offset"])


def _integer(value, field, *, positive=False):
    if not re.fullmatch(r"[0-9]{1,18}", value):
        raise InvalidField(field, "invalid_integer")
    number = int(value)
    if positive and number == 0:
        raise InvalidField(field, "out_of_range")
    return number


def _number(value, field):
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value):
        raise InvalidField(field, "invalid_number")
    try:
        decimal = Decimal(value)
        floating = float(decimal)
    except (InvalidOperation, OverflowError, ValueError):
        raise InvalidField(field, "invalid_number") from None
    if not math.isfinite(floating) or (decimal != 0 and floating == 0):
        raise InvalidField(field, "outside_float_range")
    valid = {
        "MEAN_MOTION": lambda x: x > 0,
        "ECCENTRICITY": lambda x: 0 <= x < 1,
        "INCLINATION": lambda x: 0 <= x <= 180,
    }
    if field in ANGLES and not 0 <= decimal < 360:
        raise InvalidField(field, "out_of_range")
    if field in valid and not (valid[field](decimal) and valid[field](floating)):
        raise InvalidField(field, "out_of_range")
    return value


def _publication(value):
    if not value:
        return None, "missing"
    try:
        parsed, explicit_utc = timestamp(value)
    except ValueError:
        return None, "invalid"
    if not explicit_utc:
        return None, "timezone_unconfirmed"
    return parsed + "Z", "explicit_utc"


def _fields(row, object_id, designator, omissions):
    catalog = _integer(row["NORAD_CAT_ID"], "NORAD_CAT_ID", positive=True)
    if catalog != object_id:
        raise InvalidField("NORAD_CAT_ID", "object_mismatch")
    identifier = row["OBJECT_ID"]
    if not re.fullmatch(r"[0-9]{4}-[0-9]{3}[A-Z]{1,3}", identifier):
        raise InvalidField("OBJECT_ID", "invalid_designator")
    if designator is not None and identifier != designator:
        raise InvalidField("OBJECT_ID", "designator_mismatch")
    if row["CLASSIFICATION_TYPE"] != "U":
        raise InvalidField("CLASSIFICATION_TYPE", "expected_unclassified")
    try:
        epoch, _ = timestamp(row["EPOCH"])
    except ValueError:
        raise InvalidField("EPOCH", "invalid_epoch") from None
    result = {
        "NORAD_CAT_ID": catalog,
        "OBJECT_ID": identifier,
        "CLASSIFICATION_TYPE": "U",
        "EPOCH": epoch + "Z",
        **{field: _number(row[field], field) for field in NUMERIC},
        **{field: _integer(row[field], field) for field in INTEGERS},
    }
    if result["EPHEMERIS_TYPE"] != 0:
        raise InvalidField("EPHEMERIS_TYPE", "unsupported_ephemeris_type")
    applied = []
    for field, expected in METADATA.items():
        value = row.get(field, "")
        if not value and field in omissions:
            value = expected
            applied.append(field)
        if value != expected:
            raise InvalidField(field, "incompatible_metadata" if value else "missing_metadata")
        result[field] = value
    result["metadata_assumptions"] = applied
    result["GP_ID"] = _integer(row["GP_ID"], "GP_ID", positive=True) if row.get("GP_ID") else None
    result["CREATION_DATE_UTC"], result["creation_date_status"] = _publication(row.get("CREATION_DATE"))
    return result


def validate_gp_csv(data, *, object_id, expected_designator=None, permitted_omissions=()):
    """Return normalized records, rejections and a summary for original CSV bytes."""
    if type(object_id) is not int or object_id <= 0:
        raise ValueError("object_id must be a positive integer")
    omissions = set(permitted_omissions)
    if omissions - METADATA.keys():
        raise ValueError("Unrecognized permitted metadata omission")
    accepted, rejected = [], []
    seen = {}
    gp_id_rows = defaultdict(list)
    source_count = 0
    file_error = None
    missing_headers = []
    absent_optional_headers = []
    first_line = None
    try:
        reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        header = [name.strip() for name in next(reader, [])]
        required = set(OMM_FIELDS) | (METADATA.keys() - omissions)
        missing_headers = sorted(required - set(header))
        absent_optional_headers = sorted({"CREATION_DATE", "GP_ID"} - set(header))
        if not header:
            file_error = "empty_csv"
        elif "" in header or len(set(header)) != len(header):
            file_error = "invalid_header"
        elif missing_headers:
            file_error = "missing_required_columns"

        while header:
            first_line = reader.line_num + 1
            values = next(reader, None)
            if values is None:
                break
            source_count += 1
            ref = {"source_row": source_count, "start_line": first_line, "end_line": reader.line_num}
            if file_error:
                rejected.append({**ref, "reason": file_error})
                continue
            if len(values) != len(header):
                rejected.append({**ref, "reason": "column_count_mismatch"})
                continue
            row = {field: value.strip() for field, value in zip(header, values)}
            absent = [field for field in OMM_FIELDS if not row[field]]
            if absent:
                rejected.append({**ref, "reason": "missing_required_values", "fields": sorted(absent)})
                continue
            try:
                normalized = _fields(row, object_id, expected_designator, omissions)
            except InvalidField as error:
                rejected.append({**ref, "reason": error.reason, "fields": [error.field]})
                continue
            key = tuple(values)
            if key in seen:
                rejected.append({**ref, "reason": "duplicate_row", "duplicate_of": seen[key]})
                continue
            seen[key] = source_count
            normalized.update(ref)
            accepted.append(normalized)
            if normalized["GP_ID"] is not None:
                gp_id_rows[normalized["GP_ID"]].append(source_count)
    except UnicodeDecodeError:
        file_error = "invalid_utf8"
    except csv.Error:
        file_error = "csv_parse_error"
        if first_line is not None:
            source_count += 1
            rejected.append({
                "source_row": source_count, "start_line": first_line,
                "end_line": reader.line_num, "reason": "csv_parse_error",
            })

    conflicts = {row for rows in gp_id_rows.values() if len(rows) > 1 for row in rows}
    if conflicts:
        kept = []
        for row in accepted:
            if row["source_row"] in conflicts:
                rejected.append({
                    **{key: row[key] for key in ("source_row", "start_line", "end_line")},
                    "reason": "conflicting_gp_id", "fields": ["GP_ID"],
                })
            else:
                kept.append(row)
        accepted = kept
    if not source_count and not file_error:
        file_error = "no_data_rows"
    if len({row["OBJECT_ID"] for row in accepted}) > 1:
        file_error = file_error or "conflicting_designators"
    epochs = Counter(row["EPOCH"] for row in accepted)
    for row in accepted:
        row["same_epoch_group_size"] = epochs[row["EPOCH"]]
    reasons = Counter(row["reason"] for row in rejected)
    missing_fields = Counter(field for row in rejected
                             if row["reason"] in {"missing_required_values", "missing_metadata"}
                             for field in row["fields"])
    summary = {
        "status": "failed" if file_error or not accepted else "partial" if rejected else "passed",
        "file_error": file_error,
        "source_rows_read": source_count,
        "accepted_rows": len(accepted),
        "rejected_rows": len(rejected),
        "rejection_counts": dict(reasons),
        "missing_required_columns": missing_headers,
        "missing_required_value_counts": dict(missing_fields),
        "absent_optional_columns": absent_optional_headers,
        "epoch_start_utc": min(epochs, default=None),
        "epoch_end_utc": max(epochs, default=None),
        "repeated_epoch_groups": sum(count > 1 for count in epochs.values()),
        "creation_date_status_counts": dict(Counter(row["creation_date_status"] for row in accepted)),
        "creation_date_explicit_utc_fraction": (
            sum(row["CREATION_DATE_UTC"] is not None for row in accepted) / len(accepted) if accepted else None
        ),
        "metadata_assumption_counts": dict(Counter(
            field for row in accepted for field in row["metadata_assumptions"]
        )),
    }
    return accepted, sorted(rejected, key=lambda row: row["source_row"]), summary


def initialize_omm_record(record):
    """Initialize a library Satrec directly from validated GP fields."""
    from sgp4 import omm
    from sgp4.api import Satrec, WGS72

    fields = {field: str(record[field]) for field in OMM_FIELDS}
    fields["EPOCH"] = fields["EPOCH"].removesuffix("Z")
    satellite = Satrec()
    omm.initialize(satellite, fields, WGS72)
    if satellite.satnum != record["NORAD_CAT_ID"] or satellite.error:
        raise ValueError("SGP4 initialization failed or changed the catalog ID")
    return satellite
