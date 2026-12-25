"""Trusted local documents only. Audit one simple table or extract PDF text."""

import argparse
from pathlib import Path
from zipfile import ZipFile

from audit_csv import report


def table(path):
    with ZipFile(path) as archive:
        if sum(e.file_size for e in archive.infolist()) > 25_000_000:
            raise ValueError("Office archive exceeds size limit")
        if path.suffix.lower() == ".xlsx":
            from defusedxml.ElementTree import iterparse

            for name in archive.namelist():
                if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                    with archive.open(name) as stream:
                        for _, element in iterparse(stream):
                            if element.tag.endswith("}mergeCell"):
                                raise ValueError("Remove merged cells before review")
                            element.clear()
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook

        book = load_workbook(path, read_only=True, keep_links=False)
        try:
            if len(book.sheetnames) != 1:
                raise ValueError("Use one worksheet")
            sheet = book.active
            sheet.reset_dimensions()
            for row in sheet.rows:
                if (
                    len(row) > 2
                    or not row
                    or any(
                        c.data_type in ("f", "e")
                        or (c.value is not None and not isinstance(c.value, str))
                        for c in row
                    )
                ):
                    raise ValueError("Use two plain text columns without formulas")
                yield row[0].value or "", (row[1].value or "") if len(row) == 2 else ""
        finally:
            book.close()
    elif path.suffix.lower() == ".docx":
        from docx import Document

        doc = Document(path)
        if doc.element.xpath(".//w:ins | .//w:del | .//w:moveFrom | .//w:moveTo"):
            raise ValueError("Resolve tracked edits before review")
        if doc.element.xpath(".//w:gridSpan | .//w:vMerge | .//w:hMerge"):
            raise ValueError("Remove merged cells before review")
        if len(doc.tables) != 1:
            raise ValueError("Expected one table")
        for row in doc.tables:
            for line in row.rows:
                if len(line.cells) != 2 or any(c.tables for c in line.cells):
                    raise ValueError("Use a simple two-column table")
                yield tuple(c.text for c in line.cells)
    else:
        raise ValueError("Expected DOCX or XLSX")


def process(path, out):
    path = Path(path)
    if path.stat().st_size > 5_000_000:
        raise ValueError("File exceeds 5 MB")
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(path, strict=True)
        if reader.is_encrypted or not 1 <= len(reader.pages) <= 50:
            raise ValueError("Use 1–50 unencrypted pages")
        pages = [page.extract_text() for page in reader.pages]
        if any(not p.strip() for p in pages):
            raise ValueError("Missing text layer on one or more pages")
        with open(out, "x", encoding="utf-8") as stream:
            stream.write("\n\f\n".join(pages))
        return f"Extracted {len(pages)} pages. Verify order and digits manually."
    rows = iter(table(path))
    if next(rows, None) != ("source", "target"):
        raise ValueError("Expected source,target header")
    return f"Flagged rows: {report(rows, out)}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()
    print(process(args.input, args.output))


if __name__ == "__main__":
    main()
