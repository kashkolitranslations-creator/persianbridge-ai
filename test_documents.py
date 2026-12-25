import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from documents import process


@unittest.skipUnless(
    all(find_spec(m) for m in ("docx", "pypdf", "openpyxl")),
    "install requirements-docs.txt",
)
class Documents(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.out = self.root / "report.txt"

    def excel(self, row, extra=False):
        from openpyxl import Workbook

        b = Workbook()
        b.active.append(["source", "target"])
        b.active.append(row)
        if extra:
            b.create_sheet()
        p = self.root / "in.xlsx"
        b.save(p)
        return process(p, self.out)

    def test_excel(self):
        self.assertEqual(self.excel(["1", "۱"]), "Flagged rows: 0")

    def test_empty_excel(self):
        self.excel(["yes", None])
        self.assertIn("empty_target", self.out.read_text())

    def test_formula(self):
        with self.assertRaises(ValueError):
            self.excel(["=1+2", "3"])

    def test_excel_numeric(self):
        with self.assertRaises(ValueError):
            self.excel([1, "1"])

    def test_excel_sheets(self):
        with self.assertRaises(ValueError):
            self.excel(["1", "1"], True)

    def test_excel_extra_column(self):
        with self.assertRaises(ValueError):
            self.excel(["a", "b", "c"])

    def word(self, count=1, cols=2, head="source"):
        from docx import Document

        d = Document()
        for _ in range(count):
            t = d.add_table(rows=2, cols=cols)
            t.cell(0, 0).text = head
            t.cell(0, 1).text = "target"
            t.cell(1, 0).text = "£50"
            t.cell(1, 1).text = "۵۰ یورو"
        p = self.root / "in.docx"
        d.save(p)
        return process(p, self.out)

    def test_word(self):
        self.word()
        self.assertIn("currency_mismatch", self.out.read_text())

    def test_no_table(self):
        with self.assertRaises(ValueError):
            self.word(0)

    def test_two_tables(self):
        with self.assertRaises(ValueError):
            self.word(2)

    def test_table_width(self):
        with self.assertRaises(ValueError):
            self.word(cols=3)

    def test_header(self):
        with self.assertRaises(ValueError):
            self.word(head="ID")

    def pdf(self, n=1, encrypted=False, content=False):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

        w = PdfWriter()
        for _ in range(n):
            page = w.add_blank_page(200, 200)
            if content:
                obj = DecodedStreamObject()
                obj.set_data(b"BT /F1 12 Tf 20 100 Td (Demo 23) Tj ET")
                page[NameObject("/Contents")] = w._add_object(obj)
                font = DictionaryObject(
                    {
                        NameObject("/Type"): NameObject("/Font"),
                        NameObject("/Subtype"): NameObject("/Type1"),
                        NameObject("/BaseFont"): NameObject("/Helvetica"),
                    }
                )
                page[NameObject("/Resources")] = DictionaryObject(
                    {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
                )
        if encrypted:
            w.encrypt("test")
        p = self.root / "in.pdf"
        w.write(p)
        return process(p, self.out)

    def test_pdf_pages(self):
        self.pdf(2, content=True)
        self.assertEqual(self.out.read_text().split("\f")[1].strip(), "Demo 23")

    def test_empty_layer(self):
        with self.assertRaises(ValueError):
            self.pdf()

    def test_encrypted(self):
        with self.assertRaises(ValueError):
            self.pdf(encrypted=True)

    def test_page_limit(self):
        with self.assertRaises(ValueError):
            self.pdf(51)

    def test_size_limit(self):
        p = self.root / "huge.pdf"
        p.write_bytes(b"x" * 5000001)
        with self.assertRaises(ValueError):
            process(p, self.out)

    def test_merged_excel(self):
        from openpyxl import Workbook

        book = Workbook()
        book.active.append(["source", "target"])
        book.active.append(["a", "b"])
        book.active.merge_cells("A2:B2")
        p = self.root / "merged.xlsx"
        book.save(p)
        with self.assertRaisesRegex(ValueError, "merged"):
            process(p, self.out)
        self.assertFalse(self.out.exists())

    def test_word_unsafe_structure(self):
        from docx import Document
        from docx.oxml import OxmlElement

        for change in ["merge", "ins", "del", "moveFrom", "moveTo"]:
            doc = Document()
            t = doc.add_table(rows=2, cols=2)
            t.cell(0, 0).text = "source"
            t.cell(0, 1).text = "target"
            if change == "merge":
                t.cell(1, 0).merge(t.cell(1, 1))
            else:
                t.cell(1, 0).paragraphs[0]._p.append(OxmlElement("w:" + change))
            p = self.root / "tracked.docx"
            doc.save(p)
            with self.assertRaisesRegex(ValueError, "merged|tracked"):
                process(p, self.out)
            self.assertFalse(self.out.exists())
