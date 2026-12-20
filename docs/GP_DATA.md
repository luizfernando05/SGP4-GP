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

## Offline CSV inspection contract

The inspection code reads an already available UTF-8 CSV, including files with a UTF-8 BOM. It preserves the raw file and records SHA-256 of the exact bytes inspected. Notebook 02 uses the fictional fixture by default. Real provider fields, conventions and permissions still need confirmation against an authorized export.

| Group | Pilot rules |
|---|---|
| Object | Require a positive decimal `NORAD_CAT_ID` and an international designator in `OBJECT_ID`. Compare both against the selected candidate when the designator is configured. Use full integer IDs. Prefer catalog identifiers over a provider display name. |
| Epoch and conventions | Require `EPOCH` with seconds and up to six fractional digits, and require Earth, TEME, UTC and SGP4 metadata. Allow only explicitly reviewed omissions by named field for the specific product. An explicit incompatible value is always rejected. Keep numeric source precision in the normalized representation and retain the original bytes. |
| Direct SGP4 initialization | Require `CLASSIFICATION_TYPE`, `EPHEMERIS_TYPE`, `ELEMENT_SET_NO`, `REV_AT_EPOCH`, `MEAN_MOTION`, `ECCENTRICITY`, `INCLINATION`, `RA_OF_ASC_NODE`, `ARG_OF_PERICENTER`, `MEAN_ANOMALY`, `BSTAR`, `MEAN_MOTION_DOT` and `MEAN_MOTION_DDOT`. This pilot accepts unclassified type-0 records. Validate finite numeric inputs, positive mean motion, eccentricity in [0, 1), inclination in [0, 180] and the other angles in [0, 360) degrees. |
| Optional audit fields | Read `CREATION_DATE` when present and `GP_ID` as a positive integer when populated. Count missing, malformed and timezone-unconfirmed publication timestamps separately from explicit UTC. Other columns remain in the raw file. |
| Revisions | Reject exact repeated source rows and list the original row number. Quarantine conflicting rows with a shared `GP_ID`. Preserve other same-epoch records and report their group sizes. This inspection does not choose a revision or establish which revision was available at issue time. |

Use `python-sgp4==2.25` from `requirements-gp-pilot.txt` for the optional initialization check. The [library's OMM initializer](https://github.com/brandon-rhodes/python-sgp4/blob/2.25/sgp4/omm.py) specifies the required input fields and uses WGS72 by default. Its timestamp input uses a UTC calendar value without a suffix and with fractional seconds. The adapter formats that value, passes WGS72 explicitly, and checks initialization status and the returned catalog number. Normalized elements retain the OMM numeric conventions, including mean motion in revolutions per day and angular fields in degrees. Confirm actual provider precision and units before treating an export as compatible. Keep the normalized CSV-derived fields distinct from a complete OMM message. See [python-sgp4 usage](https://pypi.org/project/sgp4/#using-omm-elements-instead-of-tle).

Each inspection writes `normalized_records.jsonl`, `rejections.txt`, `manifest.txt` and a terminal `validation_report.txt` to a new run directory. Records and rejections include one-based data row numbers and physical line spans. A fatal decode or CSV syntax error can prevent subsequent rows from being read. Treat any output from that run as diagnostic. A `partial` result indicates usable rows plus rejections, including duplicates. `passed` means all rows inspected passed this contract. Verified historical coverage and scientific eligibility require separate evidence.
