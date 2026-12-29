"""Tests for selective failure on newly introduced catalogue findings."""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import catalog


class BaselineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bad = "Invoice {owner},فاکتور {wrong}\n"
        self.ok = "Hi,سلام\n"
        self.previous = self.csv("old", self.bad + self.ok)

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf8")
        return path

    def csv(self, name, rows):
        return self.write(name + ".csv", "source,target\n" + rows)

    def cli(self, expected, *args):
        out = io.StringIO()
        with (
            patch.object(sys, "argv", ["pb-check", *map(str, args)]),
            redirect_stdout(out),
            redirect_stderr(out),
        ):
            status = catalog.main()
        value = out.getvalue()
        self.assertEqual(status, expected, value)
        for hidden in ("Invoice", "owner", "wrong", "فاکتور", "private-key", "سلام"):
            self.assertNotIn(hidden, value)
        return value

    def compare(self, rows, expected):
        return self.cli(expected, self.csv("new", rows), "--baseline", self.previous)

    def test_full_default(self):
        self.assertIn("row 1: placeholder_mismatch", self.cli(1, self.previous))

    def test_inherited_after_reorder(self):
        output = self.compare(self.ok + self.bad, 0)
        self.assertIn("existing row 2:", output)
        self.assertIn("New: 0. Existing: 1. No longer flagged: 0.", output)

    def test_gate_when_totals_equal(self):
        self.assertIn(
            "New: 1. Existing: 0. No longer flagged: 1.",
            self.compare(self.ok + "Bye {a},bye {b}\n", 1),
        )

    def test_new_argument_at_same_row(self):
        self.assertIn("new row 1:", self.compare(self.bad.replace("wrong", "fee"), 1))

    def test_same_tokens_reworded(self):
        self.compare(self.bad.replace("فاکتور", "صورت حساب"), 0)

    def test_duplicate_counts(self):
        self.assertIn("New: 1. Existing: 1.", self.compare(self.bad * 2, 1))

    def test_no_longer_flagged(self):
        self.assertIn("No longer flagged: 1.", self.compare(self.ok, 0))

    def test_new_not_buried_by_cap(self):
        prev = self.csv("many", self.bad * 105)
        now = self.csv("more", self.bad * 106)
        out = self.cli(1, now, "--baseline", prev)
        self.assertIn("new row 106:", out)
        self.assertEqual(out.count("placeholder_mismatch"), 100)

    def test_json_key_identity_and_source_changes(self):
        left = self.write("en.json", '{"a":"X","private-key":"Hello"}')
        right = self.write("fa.json", '{"a":"سلام"}')
        old = self.write("base.json", '{"private-key":"سلام"}')
        self.assertIn(
            "new row 2: missing_key",
            self.cli(
                1, right, "--source", left, "--baseline", old, "--baseline-source", left
            ),
        )
        oldsrc = self.write("before.json", '{"a":"X"}')
        self.cli(
            1, right, "--source", left, "--baseline", right, "--baseline-source", oldsrc
        )
        self.cli(
            0, right, "--source", left, "--baseline", right, "--baseline-source", left
        )
        self.cli(2, right, "--source", left, "--baseline", right)

    def test_invalid_inputs_fail_closed(self):
        for args in [
            ["--baseline", self.write("blank.csv", "source,target\n")],
            ["--baseline", self.write("invalid.csv", "x,y\na,b\n")],
            ["--baseline", self.write("old.po", "x")],
            ["--baseline-source", self.previous],
            ["--baseline", self.previous, "--baseline-source", self.previous],
            ["--baseline", self.root / "missing.csv"],
        ]:
            with self.subTest(args=args):
                self.cli(2, self.previous, *args)

    def test_no_external_baseline(self):
        sub = self.root / "sub"
        sub.mkdir()
        now = self.csv("sub/new", self.ok)
        self.cli(2, now, "--workspace", sub, "--baseline", self.previous)
        left = self.write("sub/en.json", '{"x":"x"}')
        other = self.write("other.json", '{"x":"x"}')
        self.cli(
            2,
            left,
            "--workspace",
            sub,
            "--source",
            left,
            "--baseline",
            left,
            "--baseline-source",
            other,
        )

    @unittest.skipUnless(find_spec("polib"), "optional PO reader")
    def test_po_context(self):
        po = 'msgctxt "invoice"\nmsgid "Invoice {owner}"\nmsgstr "{wrong}"\n'
        old = self.write("base.po", po)
        self.cli(0, self.write("now.po", "#: new:40\n" + po), "--baseline", old)
        self.cli(
            1, self.write("now.po", po.replace("invoice", "other")), "--baseline", old
        )

    @unittest.skipUnless(find_spec("polib"), "optional PO reader")
    def test_plural_slots(self):
        header = (
            'msgid ""\nmsgstr ""\n"Plural-Forms: nplurals=2; plural=(n > 1);\\n"\n\n'
        )
        po = (
            header
            + 'msgid "{a}"\nmsgid_plural "{a}"\nmsgstr[0] "{wrong}"\nmsgstr[1] "{a}"\n'
        )
        old = self.write("before.po", po)
        changed = self.write(
            "after.po",
            po.replace("[0]", "[2]").replace("[1]", "[0]").replace("[2]", "[1]"),
        )
        self.assertIn("new row 2:", self.cli(1, changed, "--baseline", old))
