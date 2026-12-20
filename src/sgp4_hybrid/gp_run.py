"""Write a reproducible GP CSV inspection bundle from an existing local file."""
import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from .gp_csv import initialize_omm_record, timestamp, validate_gp_csv
from .manifest import build_manifest, write_manifest
from .paths import ROOT, project_paths


def _explicit_utc(value):
    if not isinstance(value, str):
        raise ValueError("Expected an explicit UTC timestamp")
    normalized, explicit = timestamp(value)
    if not explicit:
        raise ValueError("Expected an explicit UTC timestamp")
    return normalized + "Z"


def _acquisition_metadata(data, digest, object_id):
    """Check only the safe fields in a manually prepared acquisition record."""
    record = json.loads(data)
    if not isinstance(record, dict) or record.get("source_product") != "Space-Track GP_History":
        raise ValueError("Invalid acquisition source")
    if record.get("norad_cat_id") != object_id or record.get("sha256") != digest:
        raise ValueError("Acquisition object or SHA-256 does not match the file")
    if record.get("format") != "CSV" or record.get("transfer_status") != "completed":
        raise ValueError("Expected a completed CSV transfer")
    retrieved = _explicit_utc(record.get("retrieved_at_utc"))
    scope = record.get("scope")
    start, end = record.get("requested_epoch_start_utc"), record.get("requested_epoch_end_utc")
    if scope == "epoch_range":
        start, end = _explicit_utc(start), _explicit_utc(end)
        if start >= end:
            raise ValueError("Requested epoch range must be increasing")
    elif scope != "all_available_history" or start is not None or end is not None:
        raise ValueError("Unrecognized acquisition scope")
    return {
        "source_product": "Space-Track GP_History", "format": "CSV",
        "scope": scope, "requested_epoch_start_utc": start, "requested_epoch_end_utc": end,
        "retrieved_at_utc": retrieved, "transfer_status": "completed",
        "norad_cat_id": object_id, "sha256": digest,
    }


def inspect_gp_file(input_csv, *, dataset_kind, object_id, expected_designator=None,
                    permitted_omissions=(), acquisition_record=None, check_initialization=False,
                    project_root=ROOT, storage_root=None):
    """Save reports and normalized data in a fresh directory. Never modify the input."""
    if dataset_kind not in {"synthetic", "provider"}:
        raise ValueError("dataset_kind must be synthetic or provider")
    if dataset_kind == "synthetic" and acquisition_record is not None:
        raise ValueError("A synthetic input cannot have provider provenance")
    paths = project_paths(project_root, storage_root=storage_root)
    if not paths["storage_root"].is_dir():
        raise FileNotFoundError("Create or mount the configured storage root first.")
    csv_path = Path(input_csv).expanduser().resolve()
    omissions = sorted(set(permitted_omissions))
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}-{uuid4().hex}"
    run_dir = paths["outputs"] / "gp_csv_pilot" / dataset_kind / run_id
    run_dir.mkdir(parents=True, exist_ok=False)

    warnings = []
    inputs = []
    provenance = None
    normalized, rejections = [], []
    initialization = {"status": "not_requested"}
    report = {"status": "failed"}
    try:
        snapshot = csv_path.read_bytes()
        digest = sha256(snapshot).hexdigest()
        inputs.append({"file_name": csv_path.name, "sha256": digest, "size_bytes": len(snapshot)})
        fixture = paths["project_root"] / "tests" / "fixtures" / "gp.synthetic.csv"
        if dataset_kind == "provider" and fixture.is_file() and snapshot == fixture.read_bytes():
            raise ValueError("The bundled synthetic fixture cannot be used as provider data")
        if acquisition_record is not None:
            metadata_path = Path(acquisition_record).expanduser().resolve()
            metadata = metadata_path.read_bytes()
            inputs.append({"file_name": metadata_path.name, "sha256": sha256(metadata).hexdigest()})
            provenance = _acquisition_metadata(metadata, digest, object_id)
        elif dataset_kind == "provider":
            warnings.append("Acquisition provenance was not supplied. Transfer and retrieval time remain unverified.")
        normalized, rejections, report = validate_gp_csv(
            snapshot, object_id=object_id, expected_designator=expected_designator,
            permitted_omissions=omissions,
        )
    except (OSError, ValueError, TypeError) as error:
        report["status"] = "failed"
        report["error_type"] = type(error).__name__
        report["error_stage"] = "input_or_provenance"

    if check_initialization:
        if report["status"] == "failed" or not normalized:
            initialization = {"status": "not_run"}
        else:
            try:
                initialize_omm_record(normalized[0])
            except Exception as error:
                initialization = {"status": "failed", "error_type": type(error).__name__}
                report["status"] = "failed"
            else:
                initialization = {"status": "passed", "source_row": normalized[0]["source_row"],
                                  "gravity_model": "WGS72"}

    outputs = ["normalized_records.jsonl", "rejections.txt", "manifest.txt", "validation_report.txt"]
    with (run_dir / outputs[0]).open("x", encoding="utf-8", newline="\n") as stream:
        for record in normalized:
            stream.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
    write_manifest(run_dir / outputs[1], {"dataset_kind": dataset_kind, "rejections": rejections})
    manifest = build_manifest(
        project_root=paths["project_root"], run_id=run_id,
        configuration={
            "dataset_kind": dataset_kind, "norad_cat_id": object_id,
            "expected_designator": expected_designator,
            "permitted_metadata_omissions": omissions, "check_initialization": check_initialization,
        },
        sources=provenance, dependencies=["sgp4"] if check_initialization else [], warnings=warnings,
        outputs=[run_dir / name for name in outputs],
        limitations=["File inspection only. Observed record dates do not establish complete GP history."],
    )
    manifest.update(inputs=inputs, status=report["status"])
    write_manifest(run_dir / outputs[2], manifest)
    report.update(
        run_id=run_id, dataset_kind=dataset_kind, norad_cat_id=object_id,
        provenance_status="hash_and_metadata_checked" if provenance else "not_supplied",
        initialization=initialization, warnings=warnings, outputs=outputs,
    )
    pending = run_dir / "validation_report.pending"
    write_manifest(pending, report)
    pending.rename(run_dir / outputs[3])
    return run_dir, report
