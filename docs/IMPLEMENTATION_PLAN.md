# Implementation plan

This is a proposal for work starting from scratch. The repository currently provides path utilities, one path test, an example configuration and an environment notebook. The [scientific protocol](SCIENTIFIC_PROTOCOL.md) defines the comparisons. The [decision log](DECISIONS.md) records dependencies.

## Lightweight architecture

Keep one Python package, `src/sgp4_hybrid/`. Add the modules below only as each phase needs them. Use `tests/` for offline tests with synthetic fixtures and documented library verification cases. Keep study settings in `configs/` and record decisions in `docs/`. Use GitHub for English source, tests, configuration templates and lightweight notebooks with cleared outputs.

Develop and test locally on Windows. In Colab, use notebook 00 for setup and three proposed notebooks for data audit, development and final evaluation. Call the same package functions from tests and notebooks. Pass the storage root explicitly via `paths.py`. Under Google Drive's `SGP4_Thesis/`, store permitted source snapshots in `data/raw/`, normalized records in `data/interim/`, partitions and paired datasets in `data/processed/`, fitted artifacts in `models/` and run reports in `outputs/`. Keep credentials outside Git, notebooks and logs.

For each run, save a manifest with source and retrieval date, sanitized query, rights, file hashes, exclusion counts, code revision, dependency versions, configuration, seed, split identifiers and output paths. Use separate run directories. Checkpoint expensive stages on Drive because Colab sessions are temporary. Start with CPU workloads and pin dependencies after compatibility checks.

## Phases and completion criteria

### 1. Establish the inventory and source feasibility

**Objective and flow.** Turn mission documentation and provider terms into a traceable inventory schema and source matrix. Start with synthetic fixtures in `inventory.py` and `01_data_audit.ipynb`. Update [GP data notes](GP_DATA.md). Keep unverified fields explicitly unknown.

- **Scientific checks.** Define Brazilian CubeSat and LEO eligibility, international comparison criteria and exclusions. Require evidence for mission identity, NORAD ID, coverage and source rights. Check historical access, query limits, redistribution, Drive storage and timestamp meaning.
- **Software tests.** Exercise aliases, duplicate IDs, identifiers longer than five digits, missing provenance, contradictory dates and deterministic export.
- **Complete when** the offline inventory passes tests and the matrix distinguishes verified, unavailable and pending evidence. Record whether acquisition can proceed for each source.
- **Risks and dependencies.** Access may require an account. Current GP availability cannot establish historical coverage. Stop acquisition for sources with unresolved permissions.

### 2. Acquire and validate GP data

**Objective and flow.** After access is confirmed, use `gp.py` and notebook 01 to turn authorized GP CSV snapshots into normalized records, a provenance manifest and a rejection log. Start with OMM-compatible fields and an established SGP4/OMM reader. Defer JSON and OMM XML/KVN. Avoid mandatory TLE conversion.

- **Scientific checks.** Verify units, precision, epoch, time system, frame, center, mean-element theory and source-specific omissions. Preserve revisions, publication evidence and retrieval times. Audit cadence, gaps and possible matching coverage without looking at errors.
- **Software tests.** Check malformed and missing fields, duplicates, incompatible defaults, high catalog IDs, timestamp precision, stable hashes and direct library initialization.
- **Complete when** every source row is traceable to a normalized record or exclusion and coverage supports a documented choice of timing scenario.
- **Risks and dependencies.** Missing availability evidence limits operational claims. A parser or library that truncates IDs blocks affected records.

### 3. Freeze partitions and construct the SGP4 baseline

**Objective and flow.** Use `splits.py`, `baseline.py` and notebook 01 to turn normalized records and approved timing rules into split manifests, forecast inputs, baseline states and separately stored proxy labels.

- **Scientific checks.** Freeze cohorts before pairing. Audit object, period, revision, history, label and shared-record overlap. Verify availability at issue and label maturity at each cutoff. Confirm common epoch, TEME, units, residual sign and baseline RTN orientation.
- **Software tests.** Reject a boundary-crossing pair, a late publication and reuse through aliases. Check deterministic matching, missing targets, propagation error codes, library verification vectors, RTN orthonormality, round trips and zero residual for identical states.
- **Complete when** partition audits pass, requested and realized horizons are distinguishable, exclusions reconcile and held-out labels are isolated from development.
- **Risks and dependencies.** Embargoes and sparse records may leave too few independent objects or windows. Revise feasibility using coverage alone before test evaluation.

### 4. Learn the unrestricted residual correction

**Objective and flow.** Use `features.py`, `models.py` and `02_development.ipynb` to fit a simple predictor and a random forest on training examples. Save preprocessing, the selected model and paired validation predictions.

- **Scientific checks.** Begin with lead time, input age and validated orbital fields available at issue. Exclude object identifiers as predictors. Compare against the SGP4 baseline. Select configurations on validation data and keep calibration and test labels sealed.
- **Software tests.** Changing a future record cannot change features or predictions at a fixed issue time. Assert training-only fitting, correct output shape, reproducibility with a fixed seed and prediction consistency after reload.
- **Complete when** the selection rule and validation comparison are recorded and the chosen pipeline can reproduce predictions. A lack of improvement is a valid outcome.
- **Risks and dependencies.** Catalog noise and limited transfer may dominate the signal. Avoid expanding the model search in response to test performance.

### 5. Calibrate the adaptive guardrail

**Objective and flow.** Use `guardrails.py` and notebook 02 with the frozen predictor to produce an action policy, thresholds and decision logs. Choose the score and policy family on validation data, then set thresholds on a separate calibration set using a prespecified gain and harm criterion.

- **Scientific checks.** Compare the adaptive rule with full correction, a fixed cap and exact fallback. Check whether the score separates harmful cases and report risk versus coverage. Keep proxy labels outside the forecast API.
- **Software tests.** Cover acceptance, limiting, attenuation, rejection, threshold equality, zero norm, nonfinite proposals and invalid baselines. Assert exact baseline equality on rejection and unchanged actions when future labels change.
- **Complete when** the policy and comparison rules are frozen, fallback tests pass and the calibration record documents any failure to meet the criterion.
- **Risks and dependencies.** Small calibration sets and shifts in orbital conditions can undermine reliability. A policy that rejects everything cannot demonstrate predictive gain.

### 6. Evaluate and report

**Objective and flow.** Use `evaluation.py` and `03_evaluation.ipynb` to join frozen forecasts to held-out labels by forecast ID and produce paired tables, figures, uncertainty estimates and a reproducibility manifest.

- **Scientific checks.** Evaluate the locked hypotheses on identical samples. Separate international transfer, Brazilian zero-shot transfer, temporal tests and any Brazilian calibration scenario. Account for rejected cases, missing references, extreme harm and small groups. Report any external reference independently.
- **Software tests.** Use hand-checkable synthetic cases for ties, harmful corrections, near-zero denominators, empty groups and all-reject behavior. Reject mismatched joins. Check paired resampling and report regeneration from saved predictions.
- **Complete when** counts reconcile, each hypothesis has an evidence-based assessment or an explicit reason it cannot be assessed, and a clean run can regenerate the report from authorized artifacts.
- **Risks and dependencies.** Limited satellite counts may preclude population claims. Document deviations and preserve the original test report. Further tuning requires a new independent evaluation.
