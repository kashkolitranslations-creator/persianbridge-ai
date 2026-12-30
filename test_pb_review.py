import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from pb_review import LANGS, read, review


@unittest.skipUnless(
    all(find_spec(x) for x in ("docx", "openpyxl", "defusedxml")),
    "Install review extra",
)
class Review(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def check_file(self, f):
        self.assertEqual(
            review(read(f, "fa"))["alerts"],
            [{"row": 1, "warnings": ["number_mismatch"]}],
        )

    def test_docx(self):
        import docx

        d = docx.Document()
        t = d.add_table(rows=2, cols=2)
        for i, v in enumerate(["source", "target", "Fee 1", "مبلغ ۲"]):
            t.cell(i // 2, i % 2).text = v
        f = self.root / "a.docx"
        d.save(f)
        self.check_file(f)

    def test_excel(self):
        import openpyxl

        d = openpyxl.Workbook()
        d.active.append(["source", "target"])
        d.active.append(["Fee 1", "مبلغ ۲"])
        f = self.root / "a.xlsx"
        d.save(f)
        self.check_file(f)
        d.active["A2"] = "=1+1"
        d.save(f)
        with self.assertRaises(ValueError):
            list(read(f, "fa"))

    def test_csv(self):
        f = self.root / "a.csv"
        f.write_text("source,target\nFee 1,مبلغ ۲\n", encoding="utf8")
        self.check_file(f)

    def test_xliff(self):
        f = self.root / "a.xlf"
        f.write_text(
            '<xliff xmlns="urn:oasis:names:tc:xliff:document:2.0" version="2.0"><file><unit><segment><source>Fee 1</source><target>مبلغ ۲</target></segment></unit></file></xliff>',
            encoding="utf8",
        )
        self.check_file(f)

    def test_tmx(self):
        from defusedxml.common import DTDForbidden

        f = self.root / "a.tmx"
        for lang in LANGS:
            f.write_text(
                f'<tmx><body><tu><tuv xml:lang="en-GB"><seg>Fee 1</seg></tuv><tuv xml:lang="{lang}"><seg>مبلغ ۲</seg></tuv></tu></body></tmx>',
                encoding="utf8",
            )
            self.assertEqual(review(read(f, lang))["flagged"], 1)
            self.assertEqual(next(iter(read(f, lang)))[1], "مبلغ ۲")
        f.write_text("<!DOCTYPE tmx><tmx/>")
        with self.assertRaises(DTDForbidden):
            list(read(f, "fa"))

    def test_names(self):
        self.assertIn(
            "name_review",
            review([("Sara", "سارا")], names=[("Sara", "ساره")])["alerts"][0][
                "warnings"
            ],
        )

    def test_term(self):
        self.assertIn(
            "term_review",
            review([("claimant", "خوانده")], [("claimant", "خواهان")])["alerts"][0][
                "warnings"
            ],
        )

    def test_unchanged(self):
        self.assertIn(
            "unchanged_text", review([("Copy", "Copy")])["alerts"][0]["warnings"]
        )

    def test_empty(self):
        with self.assertRaises(ValueError):
            review([])
