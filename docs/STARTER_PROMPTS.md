# Starter prompts for Codex

Run one stage at a time using the [implementation plan](IMPLEMENTATION_PLAN.md) and [decision log](DECISIONS.md). Start from scratch. Do not request or reuse previous notebooks, models, processed datasets, metrics or results. The proposal and literature-review PDFs provide background only.

## 0 — Planning

```
Read AGENTS.md, README.md, docs/SCIENTIFIC_PROTOCOL.md, docs/GP_DATA.md, and the provided PDFs. Assess the scaffold, identify pending scientific decisions, and propose an incremental plan for research starting from scratch. Use GP data in CSV with OMM fields as the initial format and SGP4 as the propagator. Do not request or use previous results or notebooks; do not implement experiments at this stage.
```

## 1 — Inventory and sources

```
Implement a configurable inventory structure for Brazilian CubeSats and international objects: name, NORAD ID, verifiable source, coverage, period, cohort, provenance, date, rights, and exclusions. Do not invent objects, IDs, or data. Verify current source documentation for historical GP data: Space-Track GP_History as a candidate and CelesTrak for current data. Do not assume a current endpoint provides history. Document permissions, access, and limits without including credentials. Test locally with synthetic data and document Colab execution.
```

## 2 — GP ingestion and splits

```
Implement ingestion of GP data in CSV with OMM fields, without mandatory TLE conversion. Preserve original files and provenance. Validate types, catalog IDs longer than five digits, fields, units, dates and source-specific metadata assumptions. Record and test missing fields, duplicates and errors. Use synthetic fixtures until access and permissions are confirmed. Assess timing evidence and coverage before proposing splits. Keep Brazilian zero-shot transfer separate from Brazilian calibration.
```

## 3 — GP record pairs and SGP4 baseline

```
Freeze training, validation, calibration and test partitions before pairing. Audit objects, time, shared records, windows, embargoes and label availability. Implement GP record pairing and propagation with an established library that directly supports OMM/GP input. Define configurable horizon and tolerance, residual sign (reference minus prediction), units, frame, epoch and RTN basis. Treat the later GP record as a proxy reference. Handle failures and track exclusions. Check consistency using synthetic data and public library cases. Keep model fitting for the next stage.
```

## 4 — Residual correction

```
Build a simple residual predictor and a random forest. Fit preprocessing and models on the training set. Compare with the SGP4 baseline on validation data and freeze the selected predictor. Keep calibration and test outcomes sealed. Without real data, use only clearly labeled synthetic tests.
```

## 5 — Adaptive guardrail

```
Choose a guardrail policy family on validation data and set thresholds on the calibration set using the agreed objective. Use only information available at prediction time. Test acceptance, limiting, attenuation and rejection with exact fallback to the valid SGP4 baseline position. Freeze the policy before testing.
```

## 6 — Final evaluation

```
Compare the SGP4 baseline, unrestricted residual correction and adaptive guardrail on identical held-out forecasts. Report predictive gain, harm frequency and magnitude, extreme errors, action rates, conditional risk and uncertainty by object and horizon. Keep reference types and transfer scenarios separate. Record deviations and limitations.
```

## Colab and reproducibility throughout

```
Prepare notebooks to run in Colab from GitHub and save data and results to Google Drive. Explain the temporary runtime and manual synchronization; do not put secrets in code, URLs, outputs, or commits. Document installation, run metadata, and checks. Run only feasible tests and identify what could not be run in Colab.
```
