import csv
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import download_nyc311 as downloader


def csv_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=downloader.COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.destination = Path(self.directory.name) / "raw" / "snapshot.csv"
        self.destination_patch = patch.object(downloader, "DESTINATION", self.destination)
        self.destination_patch.start()
        self.addCleanup(self.destination_patch.stop)

    def test_saves_snapshot_and_matching_metadata(self):
        content = csv_bytes([{
            "unique_key": "1",
            "created_date": "2024-01-01T10:00:00.000",
            "closed_date": "",
            "agency": "DOT",
            "complaint_type": "Street Condition",
            "status": "Open",
            "borough": "MANHATTAN",
        }])
        with patch.object(downloader, "urlopen", return_value=io.BytesIO(content)):
            downloader.main()
        metadata = json.loads(self.destination.with_suffix(".metadata.json").read_text())
        self.assertEqual(self.destination.read_bytes(), content)
        self.assertEqual(metadata["sha256"], hashlib.sha256(content).hexdigest())
        self.assertEqual(metadata["rows"], 1)

    def test_rejects_bad_response_without_writing(self):
        with patch.object(downloader, "urlopen", return_value=io.BytesIO(b"wrong,header\n1,2\n")):
            with self.assertRaisesRegex(ValueError, "Unexpected CSV columns"):
                downloader.main()
        self.assertFalse(self.destination.exists())

    def test_refuses_to_replace_snapshot(self):
        self.destination.parent.mkdir(parents=True)
        self.destination.write_bytes(b"existing")
        with patch.object(downloader, "urlopen") as request:
            with self.assertRaises(FileExistsError):
                downloader.main()
            request.assert_not_called()
        self.assertEqual(self.destination.read_bytes(), b"existing")


if __name__ == "__main__":
    unittest.main()
