"""Opt-in GNU digit handling must keep other field differences visible."""

import io
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

import catalog


@unittest.skipUnless(find_spec("polib"), "Requires PO extra")
class GnuDigitsTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)

    def write(self, a, b, flag="c-format", name="fa.po"):
        path = self.root / name
        path.write_text(
            (f"#, {flag}\n" if flag else "") + f'msgid "{a}"\nmsgstr "{b}"\n',
            encoding="utf8",
        )
        return path

    def status(self, path, enabled=True, previous=None):
        out = io.StringIO()
        with redirect_stdout(out):
            result = catalog.run(path, gnu_digits=enabled, baseline=previous)
        self.assertNotIn("خصوصی", out.getvalue())
        return result

    def test_default_retains_warning(self):
        file = self.write("private %d", "خصوصی %Id")
        self.assertEqual(self.status(file, False), 1)
        self.assertEqual(self.status(file), 0)

    def test_only_marked_c(self):
        for tag in (
            "",
            "javascript-format",
            "possible-c-format",
            "c-format, python-format",
            "no-c-format",
        ):
            self.assertEqual(self.status(self.write("%d", "%Id", tag)), 1)

    def test_supported(self):
        for a, b in [
            ("%d", "%'Id"),
            ("%'d", "%'Id"),
            ("%'d", "%I'd"),
            ("%02i", "%I02i"),
            ("%1$d %2$i", "%2$Ii %1$Id"),
            ("%%%d", "%%%Id"),
        ]:
            self.assertEqual(self.status(self.write(a, b)), 0)

    def test_preserve_incompatibilities(self):
        for b in ["%%Id", "%2$Id", "%I02d", "%Ii", "%Id %Id", "%Id {user}", "%I.2f"]:
            self.assertEqual(self.status(self.write("%d", b)), 1, b)
        for a, b in [
            ("%d %s", "%s %Id"),
            ("%.2f", "%I.2f"),
            ("%Id", "%s"),
            ("%%Id", "%Id"),
        ]:
            self.assertEqual(self.status(self.write(a, b)), 1)

    def test_missing_localised_field(self):
        self.assertEqual(self.status(self.write("Total %Id", "مجموع")), 1)

    def test_both_snapshots(self):
        old = self.write("One %d", "%Id", name="base.po")
        self.assertEqual(self.status(self.write("One %d", "%Ii"), previous=old), 1)
        self.assertEqual(self.status(self.write("One %d", "%Id"), previous=old), 0)

    def test_non_po_rejected(self):
        with self.assertRaises(ValueError):
            catalog.run(Path("examples/precision.csv"), gnu_digits=True)
