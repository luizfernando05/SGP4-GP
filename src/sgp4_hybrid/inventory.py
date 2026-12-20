"""Validate and audit inventory JSON without accessing orbital data."""
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

TEXT_FIELDS = (
    "international_designator", "launch_date", "planned_gp_source", "notes",
)
LIST_FIELDS = (
    "aliases", "countries", "institutions", "eligibility_reasons", "unresolved_questions",
)
EVIDENCE_FIELDS = (
    "identity_evidence", "cubesat_evidence", "brazilian_role_evidence", "leo_evidence",
    "comparison_evidence",
)
CHOICES = {
    "classification": {"brazilian_mission", "brazilian_participation", "international", "unresolved", "disputed"},
    "verification_status": {"pending", "partial", "verified", "disputed"},
    "candidate_cohort": {"brazilian", "international", "unassigned"},
    "eligibility_status": {"pending", "eligible", "excluded"},
}
REQUIRED = {
    "mission_name", "norad_catalog_id", "sources", "coverage",
    *TEXT_FIELDS, *LIST_FIELDS, *EVIDENCE_FIELDS, *CHOICES,
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _key(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def _date(value, field):
    _require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value),
             f"{field} must use YYYY-MM-DD")
    return date.fromisoformat(value)


def _sources(sources):
    _require(isinstance(sources, dict), "sources must map reference IDs to evidence records")
    for key, source in sources.items():
        _require(_text(key) and isinstance(source, dict), "invalid source reference")
        _require(all(_text(source.get(k)) for k in ("reference", "claim")),
                 f"source {key} requires a reference and a claim")
        _require(source.get("status") in ("pending", "verified", "disputed"),
                 f"source {key} has invalid verification status")
        if source.get("checked_on") is not None or source["status"] == "verified":
            _date(source.get("checked_on"), f"source {key} checked_on")


def _coverage(row):
    coverage = row["coverage"]
    if coverage is None:
        return
    _require(isinstance(coverage, dict), "coverage must be an object or null")
    ref = coverage.get("source_id")
    _require(_text(ref) and row["sources"].get(ref, {}).get("status") == "verified",
             "coverage requires a verified source reference")
    count = coverage.get("record_count")
    _require(count is None or (type(count) is int and count >= 0),
             "record_count must be null or a nonnegative integer")
    _require(_text(coverage.get("product")), "coverage requires the observed GP product")
    if count == 0:
        _require(coverage.get("start_date") is None and coverage.get("end_date") is None,
                 "zero records cannot have observed coverage dates")
        return
    start = _date(coverage.get("start_date"), "coverage start_date")
    end = _date(coverage.get("end_date"), "coverage end_date")
    checked = _date(row["sources"][ref]["checked_on"], "coverage checked_on")
    _require(start <= end <= checked, "coverage dates contradict the source check")
    if row["launch_date"] is not None:
        _require(start >= _date(row["launch_date"], "launch_date"), "coverage predates launch")


def _row(row):
    _require(isinstance(row, dict), "candidate must be an object")
    _require(REQUIRED <= row.keys(), f"missing required fields: {sorted(REQUIRED - row.keys())}")
    _require(_text(row["mission_name"]), "mission_name must be nonempty")
    catalog_id = row["norad_catalog_id"]
    _require(catalog_id is None or (type(catalog_id) is int and catalog_id > 0),
             "norad_catalog_id must be null or a positive integer")
    for field in TEXT_FIELDS:
        _require(row[field] is None or _text(row[field]), f"{field} must be text or null")
    for field in (*LIST_FIELDS, *EVIDENCE_FIELDS):
        _require(isinstance(row[field], list) and all(_text(v) for v in row[field]),
                 f"{field} must be a list of nonempty strings")
    for field, choices in CHOICES.items():
        _require(_text(row[field]) and row[field] in choices, f"invalid {field}")
    _require(row["eligibility_reasons"], "provide eligibility reasons even when pending")
    launch = row["launch_date"]
    launched = _date(launch, "launch_date") if launch is not None else None
    if row["international_designator"] is not None:
        designator = re.fullmatch(r"(\d{4})-\d{3}[A-Za-z]{1,3}", row["international_designator"])
        _require(designator and (launched is None or int(designator[1]) == launched.year),
                 "international designator must be YYYY-NNNpiece and agree with launch year")
    _sources(row["sources"])
    for field in EVIDENCE_FIELDS:
        _require(all(ref in row["sources"] for ref in row[field]), f"missing provenance for {field}")
    if catalog_id is not None:
        _require(row["identity_evidence"], "catalog ID requires identity provenance")
    classification = row["classification"]
    cohort = row["candidate_cohort"]
    if classification in {"brazilian_mission", "brazilian_participation", "international"}:
        _require(row["brazilian_role_evidence"], "classification requires role evidence")
    _require(cohort != "brazilian" or classification in {"brazilian_mission", "brazilian_participation"},
             "Brazilian candidate cohort requires documented Brazilian role")
    _require(cohort != "international" or classification == "international",
             "international candidate cohort requires international classification")
    _coverage(row)
    verified = row["verification_status"] == "verified"
    if verified:
        _require(row["identity_evidence"] and catalog_id is not None
                 and all(row["sources"][ref]["status"] == "verified" for ref in row["identity_evidence"]),
                 "verified status requires verified catalog identity evidence")
    if row["eligibility_status"] == "eligible":
        fields = ("identity_evidence", "brazilian_role_evidence", "leo_evidence",
                  "cubesat_evidence" if cohort == "brazilian" else "comparison_evidence")
        _require(verified and cohort != "unassigned" and row["coverage"] is not None
                 and (row["coverage"].get("record_count") or 0) > 0
                 and all(row[f] and all(row["sources"][ref]["status"] == "verified"
                                        for ref in row[f]) for f in fields),
                 "eligible candidates require verified identity, role, LEO, cohort evidence and coverage count")
        _require(row["countries"] and row["institutions"] and launch,
                 "eligible candidates require countries, institutions and launch date")


def validate_inventory(document, *, expected_kind=None):
    """Raise ValueError on inconsistent records, with candidate context."""
    _require(isinstance(document, dict) and type(document.get("schema_version")) is int
             and document["schema_version"] == 1, "expected inventory schema_version 1")
    kind = document.get("dataset_kind")
    _require(kind in ("synthetic", "real"), "invalid dataset_kind")
    _require(expected_kind is None or kind == expected_kind,
             f"expected a {expected_kind} inventory, got {kind}")
    rows = document.get("candidates")
    _require(isinstance(rows, list), "candidates must be a list")
    ids, names = set(), set()
    for index, row in enumerate(rows, start=1):
        try:
            _row(row)
            _require(row.get("record_kind", "synthetic") == kind,
                     "record_kind must match dataset_kind")
            catalog_id = row["norad_catalog_id"]
            if catalog_id is not None:
                _require(catalog_id not in ids, f"duplicate catalog ID {catalog_id}")
                ids.add(catalog_id)
            for name in [row["mission_name"], *row["aliases"]]:
                normalized = _key(name)
                _require(normalized not in names, f"duplicate name or alias {name!r}")
                names.add(normalized)
        except ValueError as error:
            raise ValueError(f"candidate {index}: {error}") from error


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_inventory(path, *, expected_kind=None):
    """Read and validate an inventory file."""
    return parse_inventory(Path(path).read_bytes(), expected_kind=expected_kind)


def parse_inventory(data, *, expected_kind=None):
    """Validate a JSON snapshot read from an inventory file."""
    document = json.loads(data, object_pairs_hook=_unique_keys)
    validate_inventory(document, expected_kind=expected_kind)
    return document


def export_inventory(document, path):
    """Write canonical JSON with candidates ordered by normalized mission name."""
    validate_inventory(document)
    ordered = {**document, "candidates": sorted(document["candidates"], key=lambda r: _key(r["mission_name"]))}
    payload = json.dumps(ordered, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
    Path(path).write_text(payload + "\n", encoding="utf-8", newline="\n")


def audit_inventory(document):
    """Summarize candidate evidence and omissions for the inventory notebook."""
    validate_inventory(document)
    rows = document["candidates"]
    counts = {field: dict(sorted(Counter(row[field] for row in rows).items())) for field in CHOICES}
    return {
        "dataset_kind": document["dataset_kind"],
        "candidate_count": len(rows),
        "counts": counts,
        "planned_gp_sources": dict(sorted(Counter(row["planned_gp_source"] or "unknown" for row in rows).items())),
        "coverage_status": {
            "verified": sum(row["coverage"] is not None and row["coverage"].get("record_count") != 0
                            for row in rows),
            "verified_empty": sum(row["coverage"] is not None and row["coverage"].get("record_count") == 0
                                  for row in rows),
            "unknown": sum(row["coverage"] is None for row in rows),
        },
        "candidates": [
            {
                "mission_name": row["mission_name"],
                "cohort": row["candidate_cohort"],
                "verification_status": row["verification_status"],
                "eligibility": row["eligibility_status"],
                "reasons": row["eligibility_reasons"],
                "planned_gp_source": row["planned_gp_source"],
                "coverage": row["coverage"],
                "record_count": row["coverage"].get("record_count") if row["coverage"] else None,
                "source_status": {key: source["status"] for key, source in row["sources"].items()},
                "missing_fields": sorted(field for field in REQUIRED if row[field] in (None, [], {})),
                "unresolved_questions": row["unresolved_questions"],
            }
            for row in sorted(rows, key=lambda row: _key(row["mission_name"]))
        ],
    }
