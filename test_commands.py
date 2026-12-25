import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from persianbridge import check_translation
from search_glossary import search


class Commands(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name)
        self.source = self.folder / "input.csv"
        self.out = self.folder / "out.csv"
        self.source.write_text("source,target\nFee,مبلغ\n", encoding="utf8")

    def cli(self, script, *args):
        return subprocess.run(
            [sys.executable, str(Path(script + ".py").resolve()), *args],
            cwd=self.folder,
            check=False,
            env={**os.environ, "PYTHONUTF8": "1"},
            capture_output=True,
            text=True,
            encoding="utf8",
            timeout=15,
        )

    def test_normalize_pipe(self):
        self.assertEqual(self.cli("persianbridge", "  كی  ").stdout, "کی\n")

    def test_demo(self):
        result = self.cli(
            "audit_csv", str(Path("examples/sample.csv").resolve()), self.out
        )
        self.assertEqual(result.stdout, "Flagged rows: 2\n")

    def test_terms(self):
        p = self.folder / "terms.csv"
        p.write_text("source,target\nfee,هزینه\n", encoding="utf8")
        self.cli("audit_csv", self.source, self.out, "--terms", p)
        self.assertIn("term_review", self.out.read_text())

    def test_bad_terms(self):
        self.assertEqual(
            self.cli(
                "audit_csv", self.source, self.out, "--terms", "absent.csv"
            ).returncode,
            2,
        )
        self.assertFalse(self.out.exists())

    def test_cli_no_overwrite(self):
        self.out.touch()
        r = self.cli("audit_csv", self.source, self.out)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_review_status(self):
        self.assertIn("unreviewed", self.cli("search_glossary", "dialysis").stdout)

    def test_domain_cli(self):
        self.assertIn(
            "healthcare",
            self.cli("search_glossary", "referral", "--domain", " Healthcare ").stdout,
        )

    def test_custom_glossary_cli(self):
        self.source.write_text(
            "english,persian,domain\nSample,نمونه,test", encoding="utf8"
        )
        self.assertIn(
            "unknown",
            self.cli("search_glossary", "sample", "--path", self.source).stdout,
        )

    def test_missing_glossary_headers(self):
        with self.assertRaises(ValueError):
            search("fee", path=self.source)

    def test_empty_term(self):
        self.source.write_text("english,persian,domain\nfee,,legal")
        with self.assertRaises(ValueError):
            search("fee", path=self.source)

    def test_ragged_glossary(self):
        self.source.write_text("english,persian,domain\nfee,x,legal,z")
        with self.assertRaises(ValueError):
            search("fee", path=self.source)

    def test_date_separators(self):
        self.assertFalse(check_translation("03.02.2026", "۰۳/۰۲/۲۰۲۶"))

    def test_date_with_negative_balance(self):
        self.assertEqual(
            check_translation("03/02/2026 −10", "۰۳-۰۲-۲۰۲۶ ۱۰"), ["number_mismatch"]
        )

    def test_multiple_flags(self):
        self.assertEqual(
            set(check_translation("£30 5%", "€۳۱ ۵")),
            {"number_mismatch", "currency_mismatch", "percent_mismatch"},
        )
