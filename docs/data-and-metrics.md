# Data and metric definitions

## Inputs and provenance

- Public source: [NYC 311 Service Requests from 2020 to Present](https://catalog.data.gov/dataset/311-service-requests-from-2010-to-present), published by the City of New York; [dataset page](https://data.cityofnewyork.us/d/erm2-nwe9).
- Access is subject to [NYC Open Data terms](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje), [NYC.gov DataPortal terms](https://www.nyc.gov/html/datamine/html/data/terms.html), and any additional dataset-specific terms. Review them before reuse. The city may revise data and disclaims warranties about accuracy and completeness. The README contains the required attribution/disclaimer; reproduce it where applicable when sharing modified data or reports.
- The download uses the public SODA CSV endpoint `https://data.cityofnewyork.us/resource/erm2-nwe9.csv`. It requests `unique_key,created_date,closed_date,agency,complaint_type,status,borough`; filters `created_date >= '2024-01-01T00:00:00' AND created_date < '2024-01-02T00:00:00'`; orders by `unique_key`; and limits to 5,000 rows. IDs are sorted as returned by the source. It excludes addresses, coordinates and free-text descriptions.
- The dataset changes, including historical records. The query provides a repeatable *method*, not an immutable result. Keep the exact CSV and its companion metadata (including SHA-256 and retrieval time) to reproduce public-data results. The ignored `data/raw/` directory prevents accidental commits.
- `data/fixtures/nyc311_synthetic.csv` is invented for this exercise, is versioned with the project, and is not NYC data. Its fixed rows provide an exact, small replayable input.
- The 5,000-row cap and ordering are not a random sample. Do not generalize its charts to the city or compare them with official performance figures. Review small groups before sharing.

## Transformations

Bronze stores all selected fields as strings and adds the source path. Silver trims values, converts empty strings to nulls, uppercases categorical fields, and maps missing categories to `UNKNOWN`. Timestamps use the source's `yyyy-MM-dd'T'HH:mm:ss.SSS` format. A record is quarantined if its ID or creation timestamp is missing/invalid, its nonempty closure timestamp cannot be parsed, or closure precedes creation. Quarantine keeps the first applicable reason.

Valid duplicate IDs are reduced deterministically: prefer the latest closure timestamp, then latest creation timestamp, followed by the other fields as tie-breakers. This is a learning rule, not an assertion about the source's update history. The pipeline replaces the learning tables for each run, so an identical retained input yields the same data output.

The source timestamps have no explicit offset. For consistency the notebook uses UTC to interpret them **as naive wall-clock values**, not as a verified conversion from New York local time. Calculated duration is an approximation, particularly across daylight-saving transitions; it is not an authoritative elapsed-time SLA.

## Report metrics

The cohort consists of valid, deduplicated requests in the uploaded snapshot, grouped by the request's creation date, borough, complaint type and agency.

- **Requests:** number of silver rows. Quarantined rows and duplicate copies are excluded.
- **With/without a closure timestamp:** counts based solely on whether `closed_at` exists after validation. A missing timestamp does not necessarily mean the source status is open, and the source status may change later.
- **Average closure hours:** arithmetic mean of nonnegative creation-to-closure durations among records with a valid closure timestamp. Missing closure timestamps do not enter the denominator. The roll-up SQL weights group means by their closure counts and returns null when there are no eligible closures.
- **Daily/hourly volumes:** counts by creation time in this cohort. The default one-day window is suitable for an hourly teaching chart but not a multi-day trend.

The report is descriptive, not a citywide performance assessment, causal analysis, or service-level commitment.
