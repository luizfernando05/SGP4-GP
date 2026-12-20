# Space-Track GP_History pilot plan

Status as of 20 December 2026. The public [Space-Track API documentation](https://www.space-track.org/documentation) describes GP_History for historical element sets and GP for current sets. It lists CSV and JSON as well as OMM XML and KVN. The API guidance lists fewer than 30 requests per minute and 300 per hour. GP_History is listed as a one-time historical retrieval per object with reuse of the saved copy. The documentation points broad requests to annual TLE archives. The study requires a suitable GP CSV route. Ask the provider about that route if the eventual scope exceeds GP_History guidance.

## Keep three timestamps

| Field | Meaning and handling |
|---|---|
| `EPOCH` | Reference time of the GP elements used by the propagator. Store it independently of availability. |
| `CREATION_DATE` | Space-Track describes it as the publication time of the element set on its service. Check whether the CSV includes the column and whether each row has a populated, valid value. It may be absent. Record missing, blank or invalid values as unknown and retain original text. Confirm time scale and revision behavior for the export. |
| `retrieved_at_utc` | UTC time the research copy was obtained. Record in the acquisition manifest. This time cannot recover historical availability. |

Calculate publication field completeness only from observed records. Do not fill missing publication times from epoch, adjacent rows or retrieval time. Use the protocol's separately labeled retrospective design if operational availability cannot be established.

## One proposed pilot

1. Confirm the signed-in account can access the product and review the applicable agreement, attribution and storage conditions. Check whether controlled Drive storage is permitted or whether another approved persistent location is required. No credentials are needed in the research files.
2. Propose a single approved catalog ID for the format and timestamp check. FloripaSat-1 (44885) is a candidate because the mission team provides a direct catalog cross-reference. Choose one bounded UTC date interval, for example 30 consecutive days inside a supervisor-approved study window. Record the exact bounds, whether the filter uses epoch or publication, product, CSV format, intended checks and destination before retrieval. Skip the disputed NanosatC-BR2 mapping.
3. Check the acquisition log and existing files first. If an approved broader export already exists, derive the pilot subset locally from it. Before any bounded pilot download, agree how to reuse it without repeating history requests. If the provider does not authorize a later non-overlapping extension, arrange one approved export covering the planned historical window and select the pilot subset offline.
4. After access and scope are agreed, retrieve manually once. Preserve the exact original bytes in a new directory such as `<approved-storage-root>/data/raw/space_track/gp_history/<catalog-id>/<acquisition-id>/`. Retain the provider filename or a deterministic name with a mapping in the manifest. Compute SHA-256 before editing, and record byte size, UTC retrieval time, exact filters and bounds, format, agreement or permission reference and required attribution. Keep authenticated URLs, headers and session details out of the log. Store normalized or filtered copies under `data/interim/`.
5. Inspect the saved copy offline. Check CSV fields, identifiers, units and precision, time scale, epoch range, missing or invalid publication values, duplicate records and apparent revisions. Record counts and observed dates for this scope only. Log exclusion reasons and unresolved fields. This check does not propagate orbits.

On Windows, hash the unmodified response using PowerShell:

```powershell
Get-FileHash -LiteralPath '<approved-storage-root>/data/raw/space_track/gp_history/<catalog-id>/<acquisition-id>/<file>.csv' -Algorithm SHA256
```

## Eventual collection

Freeze candidate identities, date windows, required formats and storage permissions before collecting. Keep a ledger keyed by provider, product, object, filter field and interval with hashes and file locations. Reuse the pilot or broader approved export for overlapping analysis. Seek provider guidance before additional or non-overlapping requests for the same object or before increasing scope. Record coverage and counts from accepted files. Reserve cohort assignment for protocol review and coverage assessment.
