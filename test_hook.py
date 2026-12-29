"""Run the same entry point that receives filenames from pre-commit."""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import catalog


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.good = b"source,target\nPrice {a},Cost {a}\n"
        self.bad = b"source,target\nPrice {a},Secret {b}\n"
        Path("clear file.csv").write_bytes(self.good)
        Path("-private.csv").write_bytes(self.bad)

    def check(self, status, *args):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            self.assertEqual(catalog.hook(list(args)), status)
        for secret in ("Secret", "Price", "-private.csv", "clear file.csv"):
            self.assertNotIn(secret, out.getvalue())
        return out.getvalue()

    def test_rejects_no_files(self):
        self.check(2)

    def test_space_and_non_ascii(self):
        Path("قیمت.csv").write_bytes(self.good)
        self.check(0, "clear file.csv", "قیمت.csv")

    def test_no_edits_and_option_like_name(self):
        self.check(1, "-private.csv")
        self.assertEqual(Path("-private.csv").read_bytes(), self.bad)

    def test_multiple_and_error_priority(self):
        log = self.check(2, "missing.csv", "-private.csv", "clear file.csv")
        self.assertIn("placeholder_mismatch", log)
        self.assertIn("File 3 of 3", log)
        self.check(1, "clear file.csv", "-private.csv")

    def test_workspace_boundary(self):
        with TemporaryDirectory() as other:
            file = Path(other) / "outside.csv"
            file.write_bytes(self.good)
            self.check(2, str(file))
