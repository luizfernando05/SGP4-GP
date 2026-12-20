# Getting started on Windows and Colab

## Local verification

Open the existing checkout in Codex. From the repository root, use Python 3.10 or later. This phase uses the standard library. The packages in `requirements.txt` are for later orbital and ML stages.

```powershell
python --version
python -m unittest discover -s tests -v
```

## GitHub and Drive

Version source, tests, clearly labeled synthetic fixtures, configuration templates, Markdown and notebooks with cleared outputs in Git. Review `git status --short` and `git diff --cached` before committing.

Store permitted GP snapshots, interim and processed data, fitted models and generated reports in Drive. The default logical folders are `data/raw`, `data/interim`, `data/processed`, `models` and `outputs`. Keep credentials in the approved authentication mechanism. Check the terms for each source before using Drive or sharing exports. GitHub and Drive do not synchronize automatically.

## Colab verification and inventory audit

1. Open `notebooks/00_environment_check.ipynb` in Colab. Provide the checkout separately. For a public GitHub repository, run `!git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git /content/sgp4-thesis` in a Colab cell. For a private repository, upload the authorized checkout or use an approved authentication flow outside the notebook.
2. In notebook 00 set `PROJECT_ROOT = Path("/content/sgp4-thesis")` or use the actual checkout path. For a Drive run set `MOUNT_DRIVE = True` and `STORAGE_ROOT = Path("/content/drive/MyDrive/SGP4_Thesis")` or use your permitted location. Run all cells and complete the Drive authorization prompt if enabled.
3. Open `notebooks/01_data_audit.ipynb`. Variables are independent in each notebook session. Set its roots and mount flag explicitly, and repeat checkout setup if the runtime cannot see the checkout. Run with `INVENTORY_KIND = "synthetic"` and `INVENTORY_FILE = None` for the synthetic audit. To review the real seed, set `INVENTORY_KIND = "real"` and `INVENTORY_FILE = PROJECT_ROOT / "configs/inventory.brazilian_candidates.json"` in the selection cell. For an edited copy, use its explicit path. See the [inventory contract](INVENTORY.md).
4. Copy permitted artifacts to Drive and code changes to the Git checkout before the runtime ends. Files directly under `/content` are temporary.

## Record the environment

The last cell of notebook 01 previews the audit destination. Set `SAVE_AUDIT = True` and rerun that cell to write `audit.json` and `manifest.json` to a new run directory under `<storage-root>/outputs/inventory_audits/<kind>/`.

Use a fresh output directory for each run. Pass actual package names to `build_manifest` so it records installed versions. Use `dependencies=[]` for this standard-library audit. Supply code revision through a Git checkout where possible, record the configuration actually used, and include the files actually read. Use sanitized source and retrieval metadata. Record local modifications or an archive revision in the limitations field if relevant. A missing revision or package version is stored as JSON null.

For an optional synthetic audit manifest, run this from the repository root in PowerShell.

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
@'
from uuid import uuid4
from sgp4_hybrid.manifest import build_manifest, write_manifest
from sgp4_hybrid.paths import project_paths

paths = project_paths()
source = paths["project_root"] / "tests" / "fixtures" / "inventory.synthetic.json"
run_id = str(uuid4())
output = paths["outputs"] / run_id / "manifest.json"
output.parent.mkdir(parents=True)
manifest = build_manifest(
    run_id=run_id, configuration={"dataset_kind": "synthetic"}, inputs=[source],
    dependencies=[], outputs=[output], warnings=[],
    limitations=["Synthetic inventory fixture for software verification."],
)
write_manifest(output, manifest)
print(output)
'@ | python -
```
