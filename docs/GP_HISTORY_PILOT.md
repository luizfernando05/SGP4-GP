# FloripaSat-1 GP_History pilot

## Identity and current status

The candidate inventory and UFSC tracking page associate FloripaSat-1 with NORAD 44885 and international designator 2019-093G. UFSC reports launch on 20 December 2019. Kayhan Satcat displays the label `OBJECT G` and an unknown object type for those same identifiers, while listing UFSC as the manufacturer. This naming difference does not supply an alternate catalog ID. Before acquisition, compare both identifiers in the signed-in Space-Track catalog. Stop and record the discrepancy if either identifier conflicts. [UFSC tracking](https://floripasat.ufsc.br/communication-info/) · [UFSC launch notice](https://noticias.ufsc.br/2019/12/ufsc-no-espaco-lancado-primeiro-satelite-da-universidade-o-floripasat-1/) · [Kayhan catalog entry](https://www.satcat.com/sats/44885)

The Colab inventory audit dated 20 December 2026 covered five real candidates at revision `6ea79c04b61edf824e87da7f5afaa9ecc651c1b3`. FloripaSat-1's identity was marked verified in the inventory. Historical GP coverage, record count and eligibility remain pending.

## Provider documentation checked on 20 December 2026

- Space-Track's public [API rules and retrieval guidance](https://www.space-track.org/documentation#api) list fewer than 30 requests per minute and 300 per hour. Use GP_History for historical element sets. Retain and reuse the result because the product has a one-time history retrieval guideline per object. The broad request guidance points to annual TLE bundles. Consult Space-Track if a larger collection needs a CSV route.
- The [GP migration FAQ](https://www.space-track.org/documentation#faq) lists CSV, JSON, OMM XML and KVN for GP and GP_History. It identifies `CREATION_DATE` as the field used to distinguish publication to Space-Track. The account's live query rules, field definitions and export behavior still need review. Public documentation does not establish coverage or timestamp completeness for 44885.
- The [Basic SSA sharing section](https://www.space-track.org/documentation#/odr) describes approval for redistribution of covered Basic SSA data with appropriate citation and calls for attribution in analyses. The [User Agreement](https://www.space-track.org/documentation#userAgreement) controls use of the account and data. Confirm applicability to the exact export, intended Drive storage and any later sharing or connector access. Keep the provider and USSPACECOM attribution with permitted artifacts.

## Timing

| Timestamp | Meaning and handling |
|---|---|
| `EPOCH` | Orbital-element reference epoch. The pilot requires UTC metadata, explicitly present or separately documented for this exact product. |
| `CREATION_DATE` | Publication-related provider timestamp. Missing, blank or malformed values are unknown. A syntactically valid value without an explicit UTC marker is reported as timezone unconfirmed. The raw file retains it for later review. Confirm time scale and revision semantics for the actual export before using timestamps to establish availability. |
| `retrieved_at_utc` | Time the project obtained the original response. Record it independently in explicit UTC. It documents acquisition provenance. |

Do not substitute epoch or retrieval time for missing publication information. Report timestamp completeness for accepted rows in the file, including a separate count of parseable values without a timezone. The scientific protocol governs whether a retrospective or availability-based analysis is feasible.

## Select one acquisition scope

1. Verify the identity in the signed-in catalog, that the account permits a GP_History CSV export, and that the planned persistent location and attribution comply with the applicable terms. Check the ledger and approved storage for a previously acquired copy. Recompute its SHA-256 before reusing it.
2. Agree on the intended date scope before retrieving. For local inspection, propose `[2020-01-01T00:00:00Z, 2020-01-31T00:00:00Z)` by `EPOCH`, 30 days in the first full month after launch. This interval is a proposal and availability is unknown. An alternative should be chosen for documented mission or study scope.
3. Prefer one authorized export for this single object's usable study history and select the pilot interval offline from the normalized epoch field. Obtain confirmation for that scope if needed. A bounded download is suitable if it will meet the full need or the provider confirms a later extension. Avoid serial pilot and full-history requests for the same object. Keep the exact product, catalog ID, filter field, timestamp bounds and inclusivity used by the signed-in tool in the acquisition notes.

## Account and Colab authentication

For this pilot, sign in yourself through the official [Space-Track site](https://www.space-track.org/) and use its supported query/export workflow after the scope and storage conditions are settled. Move the unmodified CSV to authorized storage. Colab uses a separate Google authorization prompt to mount Drive. The inspection notebook needs only local file access.

A future automated acquisition would require the exact account-approved authentication flow from the signed-in documentation. On hosted Colab, credentials could be stored in the Secrets sidebar and granted only to a reviewed acquisition notebook. [Google's Colab secrets API](https://github.com/googlecolab/colabtools/blob/main/google/colab/userdata.py) exposes the configured value to that authorized notebook during execution. A masked interactive prompt is an alternative when permitted. Keep secrets in memory for the session and disable HTTP debug logging. Send credentials only through the provider's approved HTTPS login mechanism. Never put them in URLs, output, source, config, manifests, raw error messages or persisted cookies. No authenticated client is implemented in this phase.

## Preserve and register the raw file

- Store the download in a new path such as `<approved-storage-root>/data/raw/space_track/gp_history/44885/<acquisition-id>/<provider-filename>.csv`. Stage an in-progress transfer separately and publish a completed copy only after the response finishes. Keep existing raw files immutable and retain a ledger keyed by provider, product, object and requested scope.
- Check transfer completion and response identity before registering. An error page, empty export or truncated response does not establish a successful acquisition. Where available, compare byte count or checksum with provider metadata. Confirm the CSV format, object and intended scope offline. Retain failed attempts separately and consult the provider before repeating a history request.
- Record the original filename, byte count, SHA-256, UTC completion time, requested scope, attribution and permission reference. Omit authenticated query links, cookies and headers from all persistent artifacts. Use the sanitized sidecar below to link a complete transfer to the inspection. A matching local hash checks file integrity against the recorded digest. Verify the manual metadata separately.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '<approved-storage-root>/data/raw/space_track/gp_history/44885/<acquisition-id>/<provider-filename>.csv'
```

Set `ACQUISITION_RECORD` in notebook 02 to a JSON file containing:

| Key | Value to record from the actual retrieval |
|---|---|
| `source_product`, `format`, `norad_cat_id` | `Space-Track GP_History`, `CSV`, `44885` |
| `scope` | `all_available_history` for an authorized unbounded object history or `epoch_range` for a bounded epoch request |
| `requested_epoch_start_utc`, `requested_epoch_end_utc` | Explicit UTC timestamps for `epoch_range`, or null for unbounded history |
| `transfer_status` | `completed` only after a verified complete transfer |
| `retrieved_at_utc`, `sha256` | Actual explicit UTC completion time and SHA-256 of the original response |

An inspection without a sidecar may validate file structure but reports transfer provenance as unverified. Provider access, retention terms, returned fields, usable date span and publication completeness are all still unknown. No agreement, download or cohort decision has been inferred from the mission identity.
