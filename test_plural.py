import io
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path

from catalog import catalog_pairs, run


@unittest.skipUnless(find_spec("polib"), "install the po extra")
class Plurals(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "plural.po"

    def check(self, forms, *, header="2", flags="", source="{count} item"):
        self.file.write_text(
            'msgid ""\nmsgstr ""\n"Plural-Forms: nplurals='
            + header
            + '; plural=(n > 1);\\n"\n\n'
            + flags
            + f'msgid "{source}"\nmsgid_plural "{{count}} items"\n'
            + forms
            + "\n",
            encoding="utf8",
        )
        with redirect_stdout(io.StringIO()) as out:
            status = run(self.file)
        return status, out.getvalue()

    def test_ok(self):
        status, text = self.check('msgstr[0] "{count} مورد"\nmsgstr[1] "{count} مورد"')
        self.assertEqual(status, 0)
        self.assertIn("Checked 2 pairs", text)

    def test_changed_second_form(self):
        status, text = self.check('msgstr[0] "{count} مورد"\nmsgstr[1] "{other} مورد"')
        self.assertEqual(status, 1)
        self.assertIn("row 2: placeholder_mismatch", text)
        self.assertNotIn("other", text)

    def test_missing_and_blank(self):
        for form in ('msgstr[0] "{count}"', 'msgstr[0] "{count}"\nmsgstr[1] ""'):
            status, text = self.check(form)
            self.assertEqual(status, 1)
            self.assertIn("row 2: empty_target", text)

    def test_invalid(self):
        for n in ["0", "abc", "100000", "1"]:
            with self.subTest(n=n), self.assertRaises(ValueError):
                self.check('msgstr[0] "item"\nmsgstr[1] "items"', header=n)

    def test_ignored(self):
        with self.assertRaises(ValueError):
            self.check('msgstr[0] "one"\nmsgstr[1] "two"', flags="#, fuzzy\n")
        with self.assertRaises(ValueError):
            self.check('msgstr[0] ""\nmsgstr[1] ""')

    def test_three(self):
        self.assertEqual(
            self.check(
                'msgstr[0] "یک"\nmsgstr[1] "{count}"\nmsgstr[2] "{count}"',
                header="3",
                source="One item",
            )[0],
            0,
        )

    def test_mixed(self):
        self.file.write_text(
            Path("examples/plural.po").read_text(encoding="utf8"), encoding="utf8"
        )
        self.assertEqual(len(list(catalog_pairs(self.file))), 3)
        self.assertEqual(len(list(catalog_pairs(self.file, singular_only=True))), 1)
