# Getting started on Windows and Colab

## Local verification

Open the checkout in Codex and run from the repository root with Python 3.10 or later. The verification uses the standard library. The packages in `requirements.txt` are for later orbital and ML stages.

```powershell
python -m unittest discover -s tests -v
$env:PYTHONPATH = (Resolve-Path src).Path
python -c "from sgp4_hybrid.verification import run_verification; p,r=run_verification(); print(p); print(r['status']); raise SystemExit(r['status'] != 'passed')"
```

## One notebook for Colab verification

1. Put the current project revision on GitHub, or prepare an authorized source-only checkout archive. Open `notebooks/00_environment_check.ipynb` via Colab's GitHub picker or upload it.
2. For a public repository, set `PUBLIC_REPO_URL = "https://github.com/OWNER/REPO.git"` in the configuration cell. Colab reuses a matching checkout in the current directory or `/content/sgp4-thesis`, or clones into the default checkout path. If an existing checkout is stale, update it yourself or set `PROJECT_ROOT` to a new clone destination. For a private repository, use your approved GitHub checkout flow or upload and extract an authorized source-only archive to the runtime. Set `PROJECT_ROOT` to that checkout and leave `PUBLIC_REPO_URL` unset. Keep authentication outside the notebook.
3. Create `My Drive/SGP4_Thesis` or select an existing permitted folder and set `STORAGE_ROOT` to its mounted path. Leave `USE_DRIVE = None` for automatic mounting on Colab. Select **Runtime → Run all** and authorize Drive when Google prompts. For the optional real audit, explicitly set `REAL_INVENTORY = "configs/inventory.brazilian_candidates.json"` before running.
4. Read the printed run ID, final status and report location. Notebook 01 is available for additional interactive inventory review. It has its own settings and works independently of notebook 00.

Git tracks code, tests, configs, reviewed public candidate metadata and notebooks with cleared outputs. A public GitHub clone uses an unauthenticated URL. A private checkout needs user-authorized access. The checkout under `/content` is temporary and may disappear with the runtime. Store allowed outputs, data and models in persistent Drive storage. GitHub and Drive have separate lifecycles. [Colab FAQ](https://research.google.com/colaboratory/faq.html)

## Reports and completion

The notebook creates a unique directory under `<storage-root>/outputs/verification_runs/<UTC-start-and-UUID>/`. Its files are plain text containing JSON so they can be read through Drive without a notebook runtime.

| File | Contents |
|---|---|
| `execution_report.txt` | Terminal status, UTC times, runtime, Git revision, input names and hashes, tests, audits, errors, warnings and relative output paths. Written last. |
| `test_log.txt` | Test counts and outcome. Raw stdout, stderr, tracebacks and exception messages are omitted from persistent logs. |
| `run_manifest.txt` | Revision, input SHA-256 hashes, environment and output names. Only selected inventory basenames are recorded. |
| `synthetic/inventory_audit.txt` | Synthetic audit. |
| `real/inventory_audit.txt` | Real candidate audit, present when explicitly requested and completed. |

A terminal report can be `passed` or `failed`. Failed or incomplete tests and failed requested audits make the run fail. If the runtime stops or storage fails before the report is published, treat the folder as incomplete. Setup or authorization failures before a writable run directory exists are shown in Colab.

## Read the latest completed run with Codex

1. In Drive, open `SGP4_Thesis/outputs/verification_runs` and copy its folder link. Keep the folder accessible to the Google account connected in Codex. A Colab mount authorizes the runtime and gives it no control over connector permissions.
2. Send Codex the folder link and ask it to use Google Drive to list all pages of child folders. For each relevant run, list the child files and fetch the metadata and readable text for `execution_report.txt`. Treat a missing or unreadable report as an incomplete or unconfirmed run. Choose the report with the greatest `completed_at_utc`. Include failed reports in that comparison unless you specifically want the latest passing run.
3. Ask Codex to read the selected run's `run_manifest.txt`, `test_log.txt` and audit files named in the report. Resolve relative paths through Drive folder listings. Compare run IDs, Git revision and input hashes, then summarize tests, errors and inventory findings separately for synthetic and real. If the connector cannot see the folder, supply its Drive link from the connected account or upload the report files to the chat.

The Drive connector lists and reads files. The Colab browser interface provides Run all in an authenticated session. The user can run from that interface and approve account or Drive prompts when needed.

## Inspect an existing GP CSV

Open `notebooks/02_gp_csv_pilot.ipynb` in Colab with the current checkout available in that runtime. Set `PROJECT_ROOT = Path("/content/sgp4-thesis")` or the actual path. Set `MOUNT_DRIVE = True` and `STORAGE_ROOT = Path("/content/drive/MyDrive/SGP4_Thesis")` for authorized Drive storage. Run with the default fictional fixture first. After a permitted download, set `DATASET_KIND = "provider"`, `INPUT_CSV` to the existing raw file, and `ACQUISITION_RECORD` to its sanitized sidecar if available. Output is under `<storage-root>/outputs/gp_csv_pilot/<kind>/<run-id>/`. See the [pilot plan](GP_HISTORY_PILOT.md) before acquisition and the [CSV contract](GP_DATA.md) before changing metadata defaults.
