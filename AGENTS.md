# Instructions for Codex

Master's research project: SGP4 residual correction with machine learning and adaptive guardrails for Brazilian CubeSats. Read `README.md` and `docs/SCIENTIFIC_PROTOCOL.md` before changing the project.

## Project language

Write all project-authored artifacts in English, including source identifiers, comments, docstrings, configuration keys and example values, tests, notebook text and output labels, documentation, new file and directory names, proposed commit messages, and generated experiment reports and metadata. The researcher may communicate in Portuguese. Preserve the original proposal and literature-review PDFs without renaming, editing, or translating them.

Use these terms consistently: GP data, GP record, SGP4 baseline, residual correction, adaptive guardrail, fallback, training, validation, calibration, and test sets, and radial, transverse, and normal (RTN) components.

## Research and implementation

- Preserve scientific integrity. Do not invent data, results, citations, or validation. Record assumptions and uncertainty.
- A later GP record is a proxy reference, not orbital truth. Define frames, units, residual sign, epochs, and propagation explicitly. Never combine frames without a justified transformation.
- Prevent temporal, cross-object, pair, and preprocessing leakage. Define what data is available at inference time, including GP record publication time. Separate training, validation/calibration, and test sets before fitting any transformation, model, or guardrail.
- An adaptive guardrail may use only information available at prediction time, never future GP records or residuals. Rejection must fall back to the exact SGP4 baseline position. Do not claim a guarantee of no degradation.
- Prefer reusable functions, configurations, relevant tests, reproducible execution, and lightweight notebooks. Use an established SGP4 library; do not implement SGP4. Handle propagator failures explicitly.
- Keep raw data, model weights, outputs, credentials, and private information out of Git. Respect source licenses and terms. Never put tokens in notebooks, logs, or commits.
- Run proportionate checks and document limitations, commands, and changed files. Ask when an essential scientific choice is unspecified. Do not present placeholders as results.
- Start the research from scratch. Do not request or reuse earlier experimental notebooks, processed datasets, trained models, metrics, or results. Proposal and literature-review documents remain background references.
- Prioritize GP data in CSV with OMM fields; do not require TLE conversion. Support catalog IDs longer than five digits. Validate fields, units, precision, conventions, and omitted metadata by source, and use an established SGP4/OMM reader. Verify historical sources and permissions; document them in `docs/GP_DATA.md`.
