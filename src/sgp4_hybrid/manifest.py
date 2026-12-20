"""Build and save explicit provenance for a local or Colab run."""
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from uuid import uuid4

from .paths import ROOT


def _revision(root):
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True,
            text=True, check=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() or None


def _input(path):
    path = Path(path).resolve()
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as error:
        return {"path": str(path), "sha256": None, "status": type(error).__name__}
    return {"path": str(path), "sha256": digest.hexdigest(), "status": "hashed"}


def _versions(packages):
    versions = {}
    for name in sorted(set(packages)):
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return versions


def build_manifest(*, project_root=ROOT, run_id=None, configuration=None,
                   inputs=None, sources=None, dependencies=None, random_seed=None,
                   outputs=None, warnings=None, limitations=None):
    """Collect run metadata. Pass only credential-free configuration and sources."""
    return {
        "schema_version": 1,
        "run_id": str(uuid4()) if run_id is None else run_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "code_revision": _revision(project_root),
        "configuration": configuration,
        "inputs": None if inputs is None else [_input(path) for path in inputs],
        "sources": sources,
        "python_version": platform.python_version(),
        "dependency_versions": None if dependencies is None else _versions(dependencies),
        "random_seed": random_seed,
        "outputs": None if outputs is None else [str(Path(path).resolve()) for path in outputs],
        "warnings": warnings,
        "limitations": limitations,
    }


def write_manifest(path, manifest):
    """Write a new manifest without overwriting an existing run."""
    payload = json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n"
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
