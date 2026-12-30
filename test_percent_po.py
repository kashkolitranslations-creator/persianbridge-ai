"""Percent conversions in explicitly marked gettext messages."""

import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

import catalog


@unittest.skipUnless(find_spec("polib"), "Requires PO extra")
class PercentPoTests(unittest.TestCase):
    def scan(self, a, b, flag):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fa.po"
            path.write_text(f'#, {flag}\nmsgid "{a}"\nmsgstr "{b}"\n', encoding="utf8")
            return bool(catalog._scan(path, None, gnu_digits=True)[0])

    def test_dropped_conversions(self):
        for value in ("%x", "%c", "%*d", "%.2e", "%*.*f", "%#08X", "%zu", "%lc"):
            with self.subTest(value=value):
                self.assertTrue(self.scan("Value " + value, "مقدار", "c-format"))
                self.assertFalse(
                    self.scan("Value " + value, "مقدار " + value, "c-format")
                )

    def test_mapping(self):
        for conv in "ra":
            self.assertTrue(
                self.scan("%(key)" + conv, "%(other)" + conv, "python-format")
            )
        self.assertFalse(self.scan("%(a)r %(b)a", "%(b)a %(a)r", "python-format"))

    def test_position_and_multiplicity(self):
        for a, b in [
            ("%x %c", "%c %x"),
            ("%c %c", "%c"),
            ("%*.*f", "%.*f"),
            ("%%%x", "%%x"),
        ]:
            self.assertTrue(self.scan(a, b, "c-format"))
        self.assertFalse(self.scan("%1$x %2$c", "%2$c %1$x", "c-format"))

    def test_scope_and_literals(self):
        for flag in (
            "no-c-format",
            "possible-c-format",
            "c-format, python-format",
            "other",
        ):
            self.assertFalse(self.scan("Value %x", "مقدار", flag))
        self.assertFalse(self.scan("Code %%x", "کد", "c-format"))

    def test_development_pairs(self):
        from tools.compare_five import cases

        for family, name, source, control, mutation in cases:
            with self.subTest(case=name):
                self.assertFalse(self.scan(source, control, family + "-format"))
                self.assertTrue(self.scan(source, mutation, family + "-format"))

    def test_local_display_flags(self):
        for a, b in [("%o", "%Io"), ("%.f%%", "%I.f٪"), ("%g", "%Ig")]:
            self.assertFalse(self.scan(a, b, "c-format"))
            self.assertTrue(catalog._percent_changed(a, b, ["c-format"], False))
            self.assertTrue(self.scan("Value " + a, "مقدار", "c-format"))
        self.assertTrue(self.scan("%g", "%If", "c-format"))
        self.assertTrue(self.scan("%g %g", "%Ig", "c-format"))
