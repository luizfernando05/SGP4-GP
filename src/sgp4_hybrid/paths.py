"""Resolve project paths independently of the current working directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def project_paths(root=ROOT):
    root = Path(root).resolve()
    return {name: root / name for name in ("data", "models", "outputs", "configs", "notebooks")}
