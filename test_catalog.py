import io
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path

from catalog import catalog_pairs, run
from persianbridge import check_translation


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf8")
        return path

    def test_keys_and_privacy(self):
        source = self.write("en.json", '{"private":{"hello":"Hi {user}","bye":"bye"}}')
        target = self.write(
            "fa.json", '{"private":{"hello":"سلام {name}","new":"پیام"}}'
        )
        with redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(run(target, source), 1)
        output = stream.getvalue()
        for keyword in ("placeholder_mismatch", "missing_key", "extra_key"):
            self.assertIn(keyword, output)
        for secret in ("سلام", "private", "{user}", "hello"):
            self.assertNotIn(secret, output)

    def test_invalid_json(self):
        for value in (
            "{}",
            '{"x":"one","x":"two"}',
            '{"x":1}',
            "[]",
            '{"nested":{}}',
            "{",
        ):
            path = self.write("t.json", value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                list(catalog_pairs(path, path))

    def test_json_key_order(self):
        a = self.write("en.json", '{"x.y":"{a}","x":{"y":"{b}"}}')
        b = self.write("fa.json", '{"x":{"y":"{b}"},"x.y":"{a}"}')
        with redirect_stdout(io.StringIO()):
            self.assertEqual(run(b, a), 0)

    def test_placeholders(self):
        for a, b in [
            ("{x}{x}", "{x}"),
            ("%(Fee)d", "%(fee)d"),
            ("%s %d", "%d %s"),
            ("{0}", "{1}"),
            ("{{key}}", "{{alt}}"),
            ("${field}", "${new}"),
        ]:
            self.assertIn("placeholder_mismatch", check_translation(a, b))
        for a, b in [("{b} {a}", "{a} {b}"), ("20% off", "۲۰٪ تخفیف"), ("%%s", "%%d")]:
            self.assertNotIn("placeholder_mismatch", check_translation(a, b))

    @unittest.skipUnless(find_spec("polib"), "optional PO reader")
    def test_po(self):
        path = self.write("demo.po", 'msgid "Dear %(user)s"\nmsgstr "سلام %(name)s"\n')
        with redirect_stdout(io.StringIO()):
            self.assertEqual(run(path), 1)
        for data in (
            "not a po",
            'msgid "empty"\nmsgstr ""\n',
            'msgid "a"\nmsgid_plural "as"\nmsgstr[0] "a"\n',
        ):
            path = self.write("demo.po", data)
            with self.assertRaises(ValueError):
                list(catalog_pairs(path))

    def test_action_example(self):
        folder = Path(__file__).parent / "examples"
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(run(folder / "fa-mismatch.json", folder / "en.json"), 1)
        self.assertIn("placeholder_mismatch", output.getvalue())

    def test_anonymous_fields_in_catalogues(self):
        folder = Path(__file__).parent / "examples"
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(run(folder / "anonymous.csv"), 0)
            self.assertEqual(run(folder / "anonymous-mismatch.csv"), 1)
        self.assertIn("placeholder_mismatch", output.getvalue())

        source = self.write("en.json", '{"files":"Found {} / {}"}')
        target = self.write("fa.json", '{"files":"یافت شد {}"}')
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(run(target, source), 1)
        self.assertIn("placeholder_mismatch", output.getvalue())

    @unittest.skipUnless(find_spec("polib"), "optional PO reader")
    def test_anonymous_fields_in_po(self):
        path = self.write("anonymous.po", 'msgid "Files {}"\nmsgstr "فایل‌ها"\n')
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(run(path), 1)
        self.assertIn("placeholder_mismatch", output.getvalue())

    def test_size_limit(self):
        with self.assertRaises(ValueError):
            list(catalog_pairs(self.write("big.csv", "a" * 5000001)))

    def test_csv(self):
        path = self.write("test.csv", "source,target\nhello {who},سلام {who}\n")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(run(path), 0)
        with self.assertRaises(ValueError):
            list(catalog_pairs(self.write("test.csv", "source,target\n")))
