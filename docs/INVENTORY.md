# Satellite inventory

The inventory records candidate evidence and eligibility before GP acquisition. The [public candidate seed](../configs/inventory.brazilian_candidates.json) records dated mission and catalog evidence for FloripaSat-1, ITASAT-1, NanosatC-BR1, NanosatC-BR2 and SPORT. It contains public metadata only. Every candidate has pending eligibility and unknown historical coverage, counts, publication timestamp completeness and source permissions.

## Reproduce or extend the curation

1. Copy the seed to permitted working storage such as `data/interim/inventory.json`, or start from `{"schema_version": 1, "dataset_kind": "real", "candidates": []}`. Use the [synthetic fixture](../tests/fixtures/inventory.synthetic.json) for software checks in a separate file.
2. For each real row, set `record_kind` to `real`. Cross-check mission ownership, institutions, CubeSat classification and launch details against mission or agency sources. Match the object against a catalog source. Add a dated citation with a specific claim and link the citation keys to the fields they support. Keep conflicting sources and record what would resolve them.
3. Use null for unresolved identifiers and coverage. Keep eligibility pending until coverage and the protocol criteria have been reviewed. NanosatC-BR2 retains conflicting catalog references and has no selected identifier. SPORT's record distinguishes the launch to the ISS from later deployment and leaves its ISS-associated designator unset in the current schema.
4. Run the inventory notebook with `INVENTORY_KIND = "real"` and the explicit working file. Review missing fields and unresolved entries. Save an audit and manifest only when desired. To update the versioned seed, review the proposed changes for public evidence and remove private notes or source data before committing.

## Record fields

| Fields | Meaning |
|---|---|
| `record_kind` | Explicitly `real` for real rows. Must match the document's `dataset_kind`. Legacy fixture rows without a marker are treated as synthetic. |
| `mission_name`, `aliases`, `norad_catalog_id`, `international_designator`, `launch_date` | Identity and launch date. Catalog IDs are positive JSON integers with no five-digit limit. Dates use YYYY-MM-DD. When both are present, the designator and launch date must agree on the year. |
| `countries`, `institutions`, `classification` | Documented mission affiliations. Classification values are `brazilian_mission`, `brazilian_participation`, `international`, `unresolved` and `disputed`. |
| `sources` | A map from local citation keys to records containing a `reference` (URL or retrievable citation), a `claim`, a `status` and `checked_on`. Use `pending`, `verified` or `disputed`. Use a dated check for verified evidence. |
| `identity_evidence`, `cubesat_evidence`, `brazilian_role_evidence`, `leo_evidence`, `comparison_evidence` | Lists of citation keys. Cite the catalog mapping for each populated ID and document the role of Brazilian institutions, or the evidence supporting an international classification. |
| `planned_gp_source`, `coverage`, `verification_status` | Intended provider, observed coverage and review state. Coverage carries `product`, `start_date`, `end_date`, `source_id` and optional `record_count`. Cite a verified coverage reference whose claim describes query scope and count method. Use null for unknown coverage or count. Verification states are `pending`, `partial`, `verified` and `disputed`. |
| `candidate_cohort`, `eligibility_status`, `eligibility_reasons`, `notes`, `unresolved_questions` | Provisional cohort, review outcome and its rationale. Cohorts are `brazilian`, `international` or `unassigned`. Outcomes are `pending`, `eligible` or `excluded`. Record reasons for each outcome. |

All top-level candidate keys are required. Use null for unknown scalar fields and empty lists for missing evidence or affiliations. Use an empty source map when no references have been collected. For a verified query with zero records, record the scope in the coverage citation and use null for both observed dates. The validator checks schema and consistency. A reviewer verifies that citations support their claims and decides whether coverage is sufficient. Import and export use JSON. Export orders candidates by normalized mission name and sorts object keys while retaining list order. Duplicate checks include case, Unicode compatibility and whitespace variants of names and aliases.

## Provisional eligibility criteria

- **Brazilian mission.** Require evidence that a Brazilian institution leads or owns the mission, plus evidence for CubeSat classification, LEO, catalog identity, and usable GP coverage and counts for the study window.
- **Brazilian participation.** Document the role of a Brazilian partner separately from a Brazilian-led mission. Keep eligibility pending until the supervisor agrees on whether and under what conditions these missions enter the Brazilian cohort.
- **International comparison.** Require a verified catalog identity, documented mission affiliation, evidence of LEO and comparable regime and operating conditions, plus usable GP coverage and counts. Record the comparison rationale. Exact matching variables and thresholds remain pending.
- **Unresolved or disputed.** Leave the cohort unassigned and document the missing or conflicting evidence. Mark a candidate excluded when a documented criterion fails. Review identity, affiliations and any object ambiguity before making split assignments.

Use mission or institution documentation alongside catalog references. Verify access rights and minimum coverage separately before assigning eligible candidates to the study. A candidate cohort does not assign an object to training, validation, calibration or test.
