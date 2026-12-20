# Decision log

Use this log with the [scientific protocol](SCIENTIFIC_PROTOCOL.md) and [implementation plan](IMPLEMENTATION_PLAN.md). The entries below distinguish project requirements from proposed methods. No satellite list, data access or performance result is confirmed.

## Ready to implement

| Decision | Status and scope |
|---|---|
| Start from scratch | Required. The proposal and reviews provide background only. Exclude previous experimental artifacts and results. |
| GP data and SGP4 | Prioritize CSV with OMM-compatible fields, preserve source files and use an established library with direct initialization. Support catalog IDs longer than five digits. |
| Forecast boundary | Keep issue time, record epoch, availability, retrieval and target time distinct. Separate prediction inputs from labels. Return the exact valid SGP4 baseline position on rejection. |
| Engineering | Build the inventory schema, provenance fields, split checks and synthetic tests incrementally. Keep project artifacts in English. Store permitted data, weights and outputs outside Git. |

## Decisions awaiting evidence

FloripaSat-1 is the proposed GP_History pilot. The [pilot plan](GP_HISTORY_PILOT.md) records UFSC's mapping to 44885 and 2019-093G and the secondary catalog's `OBJECT G` label for the same identifiers. Confirm the provider mapping, account access, storage and scope before acquisition. The offline CSV validator has synthetic fixtures and an optional direct OMM initialization check. Treat source-specific omissions, returned timestamp semantics, coverage and eligibility as pending.

The [inventory contract](INVENTORY.md) now includes a dated public candidate seed alongside the separate synthetic fixture. NanosatC-BR2 has a disputed catalog identity. [Provider documentation](GP_DATA.md) and the [pilot plan](GP_HISTORY_PILOT.md) describe the published retrieval guidance. Account access, coverage, per-record publication evidence and storage permissions remain pending.

| Dependency | Decision and evidence needed | Resolve before |
|---|---|---|
| Source access | Investigate Space-Track GP_History for history and CelesTrak GP for format and current coverage. Record product terms, account access, storage permissions, query limits and publication semantics in [GP data notes](GP_DATA.md). | Acquisition |
| Mission documentation | Verify Brazilian mission eligibility, object IDs, aliases and comparable international objects from traceable sources. | Cohort assignment |
| Source samples and library checks | Confirm omitted metadata, units, precision, UTC handling, TEME output, gravity constants and supported ID range. | Baseline generation |
| Real coverage | Inspect cadence, missing publication times, gaps and support per object and horizon. Set dates, minimum counts, lookback, matching tolerance, revision rules, embargo and split membership without using test errors. | Pair construction |
| Development data | Fit candidate models on training data, select model and policy families on validation data, and set thresholds on calibration data. | Opening test outcomes |

## Supervisor review

| Decision | Recommendation for discussion |
|---|---|
| Scope and reference | Prioritize position discrepancy against a later GP record as a proxy. Keep independent ephemerides as a separate study if available. Defer anomaly detection. |
| Timing and transfer | Prefer fixed lead times if availability can be reconstructed. Otherwise label the study retrospective. Reserve Brazilian objects for zero-shot transfer. Treat local calibration as a separate optional analysis. |
| Primary endpoint | Select one supported horizon before scoring. Weight satellites equally. Require predictive gain over SGP4 and reductions in both harm frequency and mean positive excess over unrestricted correction. Agree on meaningful effect sizes, a near-zero rule, uncertainty intervals and how to handle multiple comparisons. |
| Guardrail trade-off | Specify the calibration objective, minimum useful correction coverage and how to report a policy that fails these criteria. Decide before calibration. |

Record the date, rationale, supporting evidence and affected configuration when a decision is settled. Until then, example horizons and the example seed remain proposals.
