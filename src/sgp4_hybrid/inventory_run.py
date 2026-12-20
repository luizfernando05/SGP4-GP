"""Save one inventory audit and its provenance in a fresh output directory."""
import json
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from .inventory import audit_inventory, parse_inventory
from .manifest import build_manifest, write_manifest
from .paths import project_paths


def save_inventory_audit(inventory_file, *, expected_kind, project_root, storage_root=None):
    """Validate the selected file, then save a report and manifest without overwriting."""
    paths = project_paths(project_root, storage_root=storage_root)
    if not paths["storage_root"].is_dir():
        raise FileNotFoundError("Create or mount the configured storage root first.")
    inventory_file = Path(inventory_file).expanduser().resolve()
    snapshot = inventory_file.read_bytes()
    report = audit_inventory(parse_inventory(snapshot, expected_kind=expected_kind))
    kind = report["dataset_kind"]
    run_id = str(uuid4())
    run_dir = paths["outputs"] / "inventory_audits" / kind / run_id
    report_path = run_dir / "audit.json"
    manifest_path = run_dir / "manifest.json"
    manifest = build_manifest(
        project_root=paths["project_root"],
        run_id=run_id,
        configuration={"dataset_kind": kind},
        inputs=[inventory_file],
        dependencies=[],
        outputs=[report_path, manifest_path],
        warnings=[],
        limitations=["Inventory metadata audit only. GP coverage and eligibility require separate evidence."],
    )
    if manifest["inputs"][0]["sha256"] != sha256(snapshot).hexdigest():
        raise ValueError("Inventory changed during the audit. Run the audit again.")
    payload = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
    run_dir.mkdir(parents=True, exist_ok=False)
    with report_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload + "\n")
    write_manifest(manifest_path, manifest)
    return report_path, manifest_path
