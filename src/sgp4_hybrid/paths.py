"""Resolve project paths independently of the current working directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def project_paths(root=ROOT, *, storage_root=None):
    """Resolve source and artifact paths without creating directories."""
    root = Path(root).expanduser().resolve()
    storage = Path(storage_root).expanduser().resolve() if storage_root is not None else root
    data = storage / "data"
    return {
        "project_root": root,
        "storage_root": storage,
        "data": data,
        "raw": data / "raw",
        "interim": data / "interim",
        "processed": data / "processed",
        "models": storage / "models",
        "outputs": storage / "outputs",
        "configs": root / "configs",
        "notebooks": root / "notebooks",
    }
