#!/usr/bin/env python3
"""Download one small NYC 311 learning snapshot without third-party packages."""

import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ENDPOINT = "https://data.cityofnewyork.us/resource/erm2-nwe9.csv"
COLUMNS = [
    "unique_key", "created_date", "closed_date", "agency",
    "complaint_type", "status", "borough",
]
PARAMETERS = {
    "$select": ",".join(COLUMNS),
    "$where": "created_date >= '2024-01-01T00:00:00' AND created_date < '2024-01-02T00:00:00'",
    "$order": "unique_key",
    "$limit": "5000",
}
DESTINATION = Path("data/raw/nyc311-2024-01-01.csv")
MAX_BYTES = 10 * 1024 * 1024


def main():
    metadata_path = DESTINATION.with_suffix(".metadata.json")
    if DESTINATION.exists() or metadata_path.exists():
        raise FileExistsError(
            "Snapshot or metadata already exists; preserve or move both before downloading again."
        )
    url = f"{ENDPOINT}?{urlencode(PARAMETERS)}"
    with urlopen(url, timeout=120) as response:
        content = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("Download exceeded the 10 MiB safety limit.")

    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != COLUMNS:
        raise ValueError(f"Unexpected CSV columns: {reader.fieldnames}")
    rows = list(reader)
    if not 0 < len(rows) <= 5000:
        raise ValueError(f"Expected 1 to 5,000 rows, received {len(rows)}.")
    if any(not row["created_date"].startswith("2024-01-01T") for row in rows):
        raise ValueError("The response contains a row outside the requested date.")
    keys = [row["unique_key"] for row in rows]
    if any(not key for key in keys) or keys != sorted(keys):
        raise ValueError("The response has missing or unordered request IDs.")

    metadata = {
        "source": ENDPOINT,
        "query": PARAMETERS,
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows),
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    with DESTINATION.open("xb") as file:
        file.write(content)
    with metadata_path.open("x", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)
        file.write("\n")
    print(f"Saved {len(rows)} rows to {DESTINATION} and metadata to {metadata_path}")
    print(f"SHA-256: {metadata['sha256']}")


if __name__ == "__main__":
    main()
