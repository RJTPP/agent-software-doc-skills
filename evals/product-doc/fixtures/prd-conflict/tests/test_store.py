from pathlib import Path
import tempfile
import unittest

from loopkeeper import store


class StoreTests(unittest.TestCase):
    def test_fr_001_add_stores_habit(self) -> None:
        path = Path(tempfile.mkdtemp()) / "data.json"
        store.add("stretch", path)
        self.assertIn("stretch", store.load(path))

    def test_fr_003_done_records_today(self) -> None:
        path = Path(tempfile.mkdtemp()) / "data.json"
        store.done("stretch", path)
        self.assertEqual(len(store.load(path)["stretch"]), 1)


if __name__ == "__main__":
    unittest.main()
