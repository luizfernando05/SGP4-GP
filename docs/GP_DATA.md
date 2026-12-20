# GP orbital data — initial strategy

GP (General Perturbations) is a family of orbital data. CSV and JSON with OMM fields and OMM XML/KVN are representations. SGP4 remains appropriate for records whose mean-element theory is SGP4. The initial acquisition choice is GP data in CSV with OMM fields; other formats may be added after testing. Do not require a TLE conversion step.

CelesTrak documents that its CSV/JSON uses OMM names and definitions and may omit redundant metadata. This does not make every CSV file a complete OMM document. Apply defaults such as EARTH/TEME/UTC/SGP4 only when justified and documented for the specific source and product. Validate fields required by the chosen library and reject incompatible conditions. Handle epochs, precision, units, missing numeric fields, and catalog IDs with six or more digits correctly. Test direct parsing and SGP4 initialization with an established library; do not implement the propagator.

## Acquisition

- CelesTrak GP: useful for current GP data and confirming the format. Do not assume the current endpoint supplies complete history.
- Space-Track GP_History: a candidate for historical GP series. Verify account requirements, access, format, coverage, query policy, and redistribution terms before obtaining data. Preserve source files, queries without credentials, hashes, dates, and periods.
- Consecutive GP records may provide an indirect reference, not independent orbital truth. For external validation, investigate independent ephemerides and availability by object.
- An orbital epoch does not prove that the record was operationally available at that time. Preserve publication timestamps when present and limit conclusions when they are unavailable.

Source documentation to verify before automating access: https://celestrak.org/NORAD/documentation/gp-data-formats.php ; https://www.space-track.org/documentation ; https://celestrak.org/usage-policy.php .

The project does not yet have a parser, GP data, historical ingestion, or results.
