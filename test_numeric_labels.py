import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from importlib.util import find_spec

import catalog


class NumericLabels(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def invoke(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = catalog.main(list(map(str, args)))
        return result, out.getvalue()

    def test_csv_default_and_opt_in(self):
        p = self.root / "rows.csv"
        p.write_text("source,target\n4 years,۲ سال\nBox6,جعبه۶\n", encoding="utf8")
        self.assertEqual(self.invoke(p)[0], 0)
        code, log = self.invoke(p, "--check-numbers")
        self.assertEqual(code, 1)
        self.assertIn("row 1: number_mismatch", log)
        self.assertNotIn("row 2:", log)
        self.assertNotIn("years", log)

    def test_baseline_changed_number(self):
        old, new = self.root / "old.csv", self.root / "new.csv"
        old.write_text("source,target\nRoom 6,Room 7\n")
        new.write_text(old.read_text())
        args = [new, "--baseline", old, "--check-numbers"]
        self.assertEqual(self.invoke(*args)[0], 0)
        new.write_text("source,target\nRoom 6,Room 8\n")
        self.assertEqual(self.invoke(*args)[0], 1)

    def test_json_and_priority(self):
        a, b = self.root / "a.json", self.root / "b.json"
        a.write_text(json.dumps({"x": "Box 8", "y": "Box 9 {item}"}))
        b.write_text(json.dumps({"x": "Box 7", "y": "Box 8 {other}"}))
        code, log = self.invoke(b, "--source", a, "--check-numbers", "--python-brace")
        self.assertEqual(code, 1)
        self.assertIn("number_mismatch", log)
        self.assertIn("python_field_mismatch", log)

    @unittest.skipUnless(find_spec("polib"), "requires PO extra")
    def test_po_digit_equivalence(self):
        p = self.root / "fa.po"
        for n, expected in [("۶", 0), ("۸", 1)]:
            p.write_text('msgid "Box6"\nmsgstr "جعبه' + n + '"\n', encoding="utf8")
            self.assertEqual(self.invoke(p, "--check-numbers")[0], expected)
