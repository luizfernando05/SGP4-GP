"""Run offline project checks and publish a terminal execution report."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from .inventory import audit_inventory, parse_inventory
from .manifest import build_manifest, write_manifest
from .paths import ROOT, project_paths

# Keep raw subprocess output and tracebacks out of persistent reports.
_TEST_PROGRAM = """
import contextlib
import json
import os
import unittest

with open(os.devnull, "w", encoding="utf-8") as sink:
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner(stream=sink).run(suite)
print(json.dumps({
    "ran": result.testsRun,
    "failures": len(result.failures),
    "errors": len(result.errors),
    "skipped": len(result.skipped),
    "expected_failures": len(result.expectedFailures),
    "unexpected_successes": len(result.unexpectedSuccesses),
    "successful": result.wasSuccessful(),
}))
"""


def _utc():
    return datetime.now(timezone.utc)


def _run_tests(root):
    process = subprocess.run(
        [sys.executable, "-c", _TEST_PROGRAM],
        cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, timeout=180, check=True,
    )
    result = json.loads(process.stdout)
    if not result["successful"]:
        result["status"] = "failed"
    elif not result["ran"] or result["skipped"]:
        result["status"] = "incomplete"
    else:
        result["status"] = "passed"
    return result


def _audit(path, kind, input_record):
    snapshot = path.read_bytes()
    if input_record["sha256"] != sha256(snapshot).hexdigest():
        raise ValueError("Inventory changed after hashing.")
    audit = audit_inventory(parse_inventory(snapshot, expected_kind=kind))
    # Keep the shared report focused on public names, counts and review states.
    # Free-form source metadata, notes and reasons stay in the selected inventory.
    del audit["planned_gp_sources"]
    for candidate in audit["candidates"]:
        for field in ("reasons", "unresolved_questions", "source_status", "planned_gp_source", "coverage"):
            del candidate[field]
    return audit


def run_verification(*, project_root=ROOT, storage_root=None, real_inventory=None,
                     runtime="local"):
    """Run the tests and selected audits. Return the final report path and result."""
    if runtime not in {"local", "colab"}:
        raise ValueError("runtime must be local or colab")
    paths = project_paths(project_root, storage_root=storage_root)
    root = paths["project_root"]
    if not paths["storage_root"].is_dir():
        raise FileNotFoundError("Create or mount the configured storage root first.")

    started = _utc()
    run_id = f"{started:%Y%m%dT%H%M%S%fZ}-{uuid4().hex}"
    run_dir = paths["outputs"] / "verification_runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    report_path = run_dir / "execution_report.txt"
    manifest_path = run_dir / "run_manifest.txt"
    log_path = run_dir / "test_log.txt"

    selected = {"synthetic": root / "tests" / "fixtures" / "inventory.synthetic.json"}
    if real_inventory is not None:
        selected["real"] = Path(real_inventory).expanduser().resolve()

    warnings = []
    manifest = build_manifest(
        project_root=root, run_id=run_id,
        configuration={"runtime": runtime, "audits": list(selected)},
        inputs=selected.values(), dependencies=[], warnings=warnings,
        limitations=["Offline software tests and inventory metadata only."],
    )
    errors = []
    missing = []
    outputs = {"test_log": log_path.name, "manifest": manifest_path.name, "report": report_path.name}
    if manifest["code_revision"] is None:
        missing.append("Git revision")
    for kind, record in zip(selected, manifest["inputs"]):
        # Save the basename and digest rather than the original filesystem path.
        record["file_name"] = Path(record.pop("path")).name
        record["dataset_kind"] = kind
        if record["sha256"] is None:
            missing.append(f"{kind} input SHA-256")

    test_details = {}
    try:
        test_details = _run_tests(root)
    except Exception as error:
        test_details = {"status": "failed", "error_type": type(error).__name__}
    if test_details["status"] != "passed":
        errors.append({"stage": "tests", "reason": test_details["status"],
                       "error_type": test_details.get("error_type")})
    if test_details.get("expected_failures"):
        warnings.append("The suite reported expected failures.")
    write_manifest(log_path, test_details)

    audits = {"synthetic": {"status": "pending"}, "real": {"status": "not_requested"}}
    for (kind, path), input_record in zip(selected.items(), manifest["inputs"]):
        try:
            audit = _audit(path, kind, input_record)
            audit_path = run_dir / kind / "inventory_audit.txt"
            audit_path.parent.mkdir()
            write_manifest(audit_path, audit)
        except Exception as error:
            audits[kind] = {"status": "failed", "error_type": type(error).__name__}
            errors.append({"stage": f"{kind} audit", "error_type": type(error).__name__})
        else:
            relative = audit_path.relative_to(run_dir).as_posix()
            outputs[f"{kind}_audit"] = relative
            audits[kind] = {"status": "passed", "candidate_count": audit["candidate_count"],
                            "output": relative}
    status = "failed" if errors else "passed"
    manifest.update(status=status, outputs=list(outputs.values()))
    write_manifest(manifest_path, manifest)
    report = {
        "schema_version": 1,
        "run_id": run_id,
        "timestamp_utc": started.isoformat(),
        "completed_at_utc": _utc().isoformat(),
        "runtime": runtime,
        "status": status,
        "code_revision": manifest["code_revision"],
        "inputs": manifest["inputs"],
        "tests": test_details,
        "audits": audits,
        "output_locations": outputs,
        "errors": errors,
        "warnings": warnings,
        "missing_information": missing,
    }
    # Publish the report last. A stopped run without this file is incomplete.
    pending = run_dir / "execution_report.pending"
    write_manifest(pending, report)
    pending.rename(report_path)
    return report_path, report
