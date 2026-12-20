import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sgp4_hybrid.paths import project_paths

class PathsTest(unittest.TestCase):
    def test_paths_are_anchored_to_supplied_root(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(project_paths(root)["outputs"], root / "outputs")

if __name__ == "__main__":
    unittest.main()
