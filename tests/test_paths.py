import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.paths import project_paths

class PathsTest(unittest.TestCase):
    def test_paths_are_anchored_to_supplied_root(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(project_paths(root)["outputs"], root / "outputs")

    def test_external_storage_keeps_configuration_in_checkout(self):
        root = Path(__file__).resolve().parents[1]
        storage = root / "example_external_storage"
        paths = project_paths(root, storage_root=storage)
        for stage in ("raw", "interim", "processed"):
            self.assertEqual(paths[stage], storage / "data" / stage)
        for artifact in ("models", "outputs"):
            self.assertEqual(paths[artifact], storage / artifact)
        self.assertEqual(paths["configs"], root / "configs")

if __name__ == "__main__":
    unittest.main()
