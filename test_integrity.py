"""Regression checks using only invented local examples."""

import contextlib
import csv
import io
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

import catalog
from pb_integrity import brace_issue, rtl_issues
from pb_review import review
from review_cases import cases


class IntegrityTests(unittest.TestCase):
    def test_runtime(self):
        examples = [
            ("Total {amount:.2f}", "مبلغ {fee:.2f}"),
            ("User {user!s}", "کاربر {name!s}"),
            ("Invoice {order[id]}", "فاکتور {order[code]}"),
            ("Code {0:04d}", "کد {1:04d}"),
            ("Total {amount:{width}.2f}", "مبلغ {fee:{width}.2f}"),
            ("Amount {amount:.2f}", "مبلغ {amount:.2f"),
            ("Hello {user}", "سلام {name}"),
        ]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pairs.csv"
            with p.open("w", encoding="utf8", newline="") as f:
                csv.writer(f).writerows([("source", "target"), *examples])
            self.assertEqual(len(catalog._scan(p, None, python_brace=True)[0]), 7)

        def render(text):
            return text.format(12, amount=14.5, user="Ali", order={"id": 1}, width=8)

        for a, b in examples:
            with self.subTest(a=a):
                render(a)
                with self.assertRaises((ValueError, IndexError, KeyError)):
                    render(b)
                self.assertIsNotNone(brace_issue(a, b))
                self.assertEqual(review([(a, b)], python_brace=True)["flagged"], 1)

    def test_valid(self):
        for a, b in [
            ("{{fee}}", "{{amount}}"),
            ("{a} {b}", "{b} {a}"),
            ("{x:.2f}", "{x:.2f}"),
            ("{} {}", "{1} {0}"),
        ]:
            self.assertIsNone(brace_issue(a, b))

    def test_invalid(self):
        for s in ["{0} {}", "{x!z}", "{x:{a:{b}}}", "{a"]:
            self.assertEqual(brace_issue("ok", s), "target_format_review")

    def test_rtl(self):
        self.assertFalse(rtl_issues("می‌روم \u2067test\u2069"))
        self.assertFalse(rtl_issues("\u2068\u202aAB\u202c\u2069"))
        self.assertIn("direction_override", rtl_issues("\u202e1\u202c"))
        for s in ["\u2069", "\u2066x", "\u202a\n\u202c", "\u202a\u2069"]:
            self.assertIn("direction_pair_review", rtl_issues(s))

    def test_review(self):
        for a, b, code in [
            ("Refunds are not allowed.", "بازپرداخت مجاز است.", "negation_review"),
            ("Fee £30, deposit £200", "هزینه £۲۰۰، ودیعه £۳۰", "amount_role_review"),
        ]:
            self.assertIn(code, review([(a, b)])["alerts"][0]["warnings"])
        self.assertEqual(
            review([("Refunds are not allowed.", "بازپرداخت مجاز نیست.")])["flagged"], 0
        )
        self.assertEqual(
            review([("Fee £30, deposit £200", "ودیعه £۲۰۰، هزینه £۳۰")])["flagged"], 0
        )

    def test_profiles(self):
        self.assertEqual(len({(lang, code) for lang, _, _, code in cases()}), 60)

    @unittest.skipUnless(find_spec("polib"), "install po extra")
    def test_c_formats(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.po"
            for field in ["d", "u", "ld", "lld"]:
                for target, want in [("مورد", 1), ("%I" + field + " مورد", 0)]:
                    p.write_text(
                        f'#, c-format\nmsgid "%{field} items"\nmsgstr "{target}"\n',
                        encoding="utf8",
                    )
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(catalog.run(p, gnu_digits=True), want)

    def test_baseline_new_direction_issue(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.csv"
            base = Path(d) / "old.csv"
            base.write_text("source,target\nCode,کد\n", encoding="utf8")
            p.write_text("source,target\nCode,کد\u2066\n", encoding="utf8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(catalog.run(p, baseline=base, rtl=True), 1)
                self.assertEqual(catalog.run(p, baseline=p, rtl=True), 0)
                self.assertEqual(catalog.run(p, baseline=base), 0)

    @unittest.skipUnless(find_spec("polib"), "install po extra")
    def test_plural(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ar.po"
            p.write_text(
                'msgid ""\nmsgstr ""\n"Plural-Forms: nplurals=2; plural=(n!=1);\\n"\n\n#, python-brace-format\nmsgid "{0} file"\nmsgid_plural "{0} files"\nmsgstr[0] "ملف"\nmsgstr[1] "{0} ملفات"\n',
                encoding="utf8",
            )
            issues, _, _ = catalog._scan(p, None)
            self.assertEqual([x[1] for _, x in issues], ["plural_field_review"])
