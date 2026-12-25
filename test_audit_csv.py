import tempfile
import unittest
from pathlib import Path

from audit_csv import audit


class BatchTests(unittest.TestCase):
    def test_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            target = Path(directory) / "output.csv"
            source.write_text("source,target\n12,۱۲\n15,۱۶\nhello,\n", encoding="utf-8")
            self.assertEqual(audit(source, target), 2)
            self.assertIn("2,number_mismatch", target.read_text())
            self.assertIn("3,empty_target", target.read_text())

    def test_same_file(self):
        with self.assertRaises(ValueError):
            audit("same.csv", "same.csv")

    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text("wrong\nhello\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit(source, Path(directory) / "output.csv")


if __name__ == "__main__":
    unittest.main()
