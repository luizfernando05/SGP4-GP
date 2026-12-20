# Hybrid SGP4 residual correction

Research scaffold for Luiz Fernando da Cunha Silva's master's dissertation. This repository is a starting point: it contains no real GP data, experimental results, or validated scientific implementation.

## Getting started

1. Extract the folder on Windows and open it in Codex. Read `docs/GETTING_STARTED.md`.
2. Run `python -m unittest discover -s tests -v` to check the scaffold.
3. Work through the prompts in `docs/STARTER_PROMPTS.md` in order, reviewing each deliverable.
4. Follow the [local and Colab workflow](docs/GETTING_STARTED.md). Notebook 00 runs the tests and saves a verification bundle with the synthetic audit and an optional real audit. Notebook 01 supports interactive [inventory review](docs/INVENTORY.md).

## Repository layout

- `src/sgp4_hybrid/`: reusable code; `tests/`: tests; `notebooks/`: execution and analysis.
- `configs/`: proposed parameters; `docs/`: protocol, decisions, and prompts.
- `data/`, `models/`, `outputs/`: local data and artifacts, excluded from version control.

## Scientific principles

A reference derived from a later GP record measures consistency between GP records, not absolute error against orbital truth. Model and threshold selection must use training, validation, or calibration data, never the test set. Inputs and adaptive guardrail decisions must be available at prediction time. Results will be reported only after implementation and verification.

## GP data and a fresh start

The research starts from scratch. Do not request or reuse the researcher's previous notebooks, processed datasets, models, metrics, or results. The attached PDFs provide background on the proposed scope and literature; preserve them as provided. The proposed initial input is GP data in CSV with OMM field names. JSON/OMM support may be added later. GP describes orbital elements; CSV, JSON, and OMM are interchange formats, while SGP4 remains the propagator. Do not require conversion to TLE.

Read the [GP data contract](docs/GP_DATA.md) and [acquisition pilot plan](docs/GP_HISTORY_PILOT.md). Notebook 02 inspects existing GP CSV files offline. Historical acquisition remains a separate manual step.
