import hashlib
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.manifest import build_manifest, write_manifest


class ManifestTest(unittest.TestCase):
    def test_hashes_and_unavailable_metadata(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "input.txt"
            data.write_bytes(b"synthetic input")
            missing = root / "unknown.txt"
            with patch("sgp4_hybrid.manifest.subprocess.run", side_effect=FileNotFoundError):
                manifest = build_manifest(
                    project_root=root, inputs=[data, missing],
                    dependencies=["sgp4-hybrid-nonexistent-package"],
                )
            self.assertIsNone(manifest["code_revision"])
            self.assertIsNone(manifest["sources"])
            self.assertIsNone(manifest["random_seed"])
            self.assertEqual(manifest["inputs"][0]["sha256"], hashlib.sha256(b"synthetic input").hexdigest())
            self.assertIsNone(manifest["inputs"][1]["sha256"])
            self.assertEqual(manifest["inputs"][1]["status"], "FileNotFoundError")
            self.assertIsNone(manifest["dependency_versions"]["sgp4-hybrid-nonexistent-package"])
            self.assertEqual(datetime.fromisoformat(manifest["timestamp_utc"]).tzinfo, timezone.utc)
            output = root / "manifest.json"
            write_manifest(output, manifest)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), manifest)
            with self.assertRaises(FileExistsError):
                write_manifest(output, manifest)
