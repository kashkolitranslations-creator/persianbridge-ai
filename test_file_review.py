"""Fictional file-review examples. No network or display required."""

import csv
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from documents import process

SAMPLE = Path(__file__).parent / "examples" / "pilot.xlf"
V2 = """<xliff xmlns="urn:oasis:names:tc:xliff:document:2.0"
  version="2.0" srcLang="en" trgLang="fa">
  <file id="a"><group id="g"><unit id="u">
  <segment><source>78</source><target>۷۸</target></segment>
  <segment><source>Missing</source></segment>
  </unit></group></file></xliff>"""


class FileReview(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "out.csv"
        self.path = self.root / "demo.XLIFF"

    def run_text(self, text):
        self.path.write_text(text, encoding="utf-8")
        return process(self.path, self.out)

    def rows(self):
        with self.out.open(encoding="utf-8", newline="") as stream:
            return list(csv.reader(stream))

    @unittest.skipUnless(find_spec("defusedxml"), "install requirements-docs.txt")
    def test_v1_example(self):
        self.assertEqual(process(SAMPLE, self.out), "Flagged rows: 1")
        self.assertEqual(
            self.rows(),
            [["row", "warnings"], ["1", ""], ["2", "number_mismatch"], ["3", ""]],
        )
        with self.assertRaises(FileExistsError):
            process(SAMPLE, self.out)

    @unittest.skipUnless(find_spec("defusedxml"), "install requirements-docs.txt")
    def test_v2(self):
        self.assertEqual(self.run_text(V2), "Flagged rows: 1")
        self.assertEqual(self.rows()[1:], [["1", ""], ["2", "empty_target"]])

    @unittest.skipUnless(find_spec("defusedxml"), "install requirements-docs.txt")
    def test_reject_unsupported_without_partial_report(self):
        for text in (
            V2.replace('version="2.0"', 'version="2.1"'),
            V2.replace("urn:oasis", "wrong"),
            V2.replace("Missing", "<ph id='1'/>"),
            V2.replace("<source>Missing</source>", ""),
            V2.replace("Missing</source>", "Missing</source><target/><target/>"),
            V2.replace('id="g"', 'id="g" translate="no"'),
            V2.replace("</unit>", "<ignorable><source>12</source></ignorable></unit>"),
            V2.replace("</file>", "<group/></file>")[:-16],
            V2.replace("</group>", "<segment><source>A</source></segment></group>"),
            "<!DOCTYPE xliff>" + V2,
            "<xliff/>",
            SAMPLE.read_text(encoding="utf-8").replace(
                "<source>12", "<seg-source/> <source>12"
            ),
        ):
            with self.subTest(example=text[:36]), self.assertRaises(ValueError):
                self.run_text(text)
            self.assertFalse(self.out.exists())

    @unittest.skipUnless(
        all(find_spec(m) for m in ("tkinter", "defusedxml", "docx", "openpyxl")),
        "install Tk and requirements-docs.txt",
    )
    def test_file_dialog_to_real_reports(self):
        from unittest.mock import Mock

        from docx import Document
        from openpyxl import Workbook

        import desktop_app

        data = [
            ("source", "target"),
            ("Fee: £75", "هزینه: £۷۵"),
            ("12 items", "۲۱ مورد"),
            ("Not refundable", "قابل استرداد"),
        ]
        book = Workbook()
        doc = Document()
        table = doc.add_table(rows=0, cols=2)
        for pair in data:
            book.active.append(pair)
            for cell, value in zip(table.add_row().cells, pair):
                cell.text = value
        sheet = self.root / "trial.xlsx"
        word = self.root / "trial.docx"
        book.save(sheet)
        doc.save(word)
        for item in [sheet, word, SAMPLE]:
            with (
                self.subTest(path=item),
                patch.object(desktop_app, "filedialog") as dialogs,
            ):
                self.out = self.root / (item.suffix + ".csv")
                dialogs.askopenfilename.return_value = str(item)
                dialogs.asksaveasfilename.return_value = str(self.out)
                desktop_app.review_file(Mock())
                self.assertEqual(
                    self.rows()[1:], [["1", ""], ["2", "number_mismatch"], ["3", ""]]
                )

    @unittest.skipUnless(find_spec("tkinter"), "Tk not available")
    def test_dialog(self):
        from unittest.mock import Mock

        import desktop_app

        value = Mock()
        with (
            patch.object(desktop_app, "filedialog") as dialogs,
            patch.object(desktop_app, "process") as audit,
        ):
            dialogs.askopenfilename.return_value = ""
            desktop_app.review_file(value)
            dialogs.asksaveasfilename.assert_not_called()
            for ext in ("xlsx", "docx", "xlf", "xliff"):
                dialogs.askopenfilename.return_value = "a." + ext
                dialogs.asksaveasfilename.return_value = ""
                desktop_app.review_file(value)
                audit.assert_not_called()
                dialogs.asksaveasfilename.return_value = "new.csv"
                audit.return_value = "Flagged rows: 1"
                desktop_app.review_file(value)
                audit.assert_called_once_with("a." + ext, "new.csv")
                self.assertIn("Flagged rows: 1", value.set.call_args.args[0])
                audit.reset_mock()
            audit.side_effect = FileExistsError()
            desktop_app.review_file(value)
            self.assertIn("exists", value.set.call_args.args[0])
            audit.side_effect = ImportError()
            desktop_app.review_file(value)
            self.assertIn("requirements-docs", value.set.call_args.args[0])
            audit.side_effect = ValueError("sensitive text")
            desktop_app.review_file(value)
            self.assertNotIn("sensitive", value.set.call_args.args[0])
