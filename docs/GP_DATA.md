# GP orbital data — initial strategy

GP (General Perturbations) is a family of orbital data. CSV and JSON with OMM fields and OMM XML/KVN are representations. SGP4 remains appropriate for records whose mean-element theory is SGP4. The initial acquisition choice is GP data in CSV with OMM fields; other formats may be added after testing. Do not require a TLE conversion step.

CelesTrak documents that its CSV/JSON uses OMM names and definitions and may omit redundant metadata. This does not make every CSV file a complete OMM document. Apply defaults such as EARTH/TEME/UTC/SGP4 only when justified and documented for the specific source and product. Validate fields required by the chosen library and reject incompatible conditions. Handle epochs, precision, units, missing numeric fields, and catalog IDs with six or more digits correctly. Test direct parsing and SGP4 initialization with an established library; do not implement the propagator.

## Acquisition

- CelesTrak GP: useful for current GP data and confirming the format. Do not assume the current endpoint supplies complete history.
- Space-Track GP_History: a candidate for historical GP series. Verify account requirements, access, format, coverage, query policy, and redistribution terms before obtaining data. Preserve source files, queries without credentials, hashes, dates, and periods.
- Consecutive GP records may provide an indirect reference, not independent orbital truth. For external validation, investigate independent ephemerides and availability by object.
- An orbital epoch does not prove that the record was operationally available at that time. Preserve publication timestamps when present and limit conclusions when they are unavailable.

## Source feasibility from public documentation

See the [Space-Track pilot plan](GP_HISTORY_PILOT.md) for per-record timing checks, preservation and hashing, and how to avoid repeated history downloads.

This review used provider documentation. Account access, orbital samples, per-object date ranges, record counts and timestamp completeness remain pending.

| Topic | Space-Track GP_History | CelesTrak current GP |
|---|---|---|
| Role and access | Historical element sets for registered Space-Track users. Verify the project's account access to the exact product. | Public current GP query interface. The published query procedure has no login step. A separate archive request process does not establish GP CSV history for the study objects. |
| Formats | Documentation lists CSV, JSON, OMM XML and KVN, and HTML. Legacy element formats have identifier constraints. Verify actual CSV headers and precision from a permitted sample. | CSV and JSON use OMM keywords with documented omissions. OMM XML and KVN are offered alongside legacy formats. |
| Request limits | Published API guidance sets fewer than 30 requests per minute and 300 per hour. GP_History is listed as one retrieval per object's history, with local retention and no repeated downloads. | Retrieve needed data once per update. The published GP update interval is two hours. Prefer CSV and stop on HTTP errors per the policy. This cadence does not describe individual GP publication times. |
| Storage and redistribution | The Basic SSA section describes permission to redistribute covered data with appropriate citation and requires citation in analyses. Check the applicable account agreement, exact export and intended Google Drive access before storage or sharing. | Usage documentation governs requests. Permission for the intended persistent Drive storage and redistribution was not established from the pages reviewed. Confirm before storing or sharing provider data. |
| Timing | Documentation identifies `CREATION_DATE` as publication to Space-Track. Validate availability and semantics for the exact product and retain it separately from `EPOCH` and local retrieval time. | Treat `EPOCH` as orbital epoch. Per-record publication time was not established by the current GP format documentation. Record first observed availability for any future snapshot and keep it distinct from epoch. |

Sources: [Space-Track API and sharing guidance](https://www.space-track.org/documentation), [CelesTrak GP formats](https://celestrak.org/NORAD/documentation/gp-data-formats.php), [CelesTrak usage policy](https://celestrak.org/usage-policy.php) and [CelesTrak archive requests](https://celestrak.org/NORAD/archives/request.php).

The project does not yet have a parser, GP data, historical ingestion, or results.
