import csv
import json
import unittest
from collections import Counter
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Observatory(unittest.TestCase):
    def test_snapshot(self):
        data = (ROOT / "docs/rtl-review.csv").read_text(encoding="utf8")
        html = (ROOT / "observatory.html").read_text(encoding="utf8")
        self.assertEqual(
            json.loads(html.split("const raw=", 1)[1].split(";", 1)[0]), data
        )
        rows = list(csv.DictReader(data.splitlines()))
        self.assertEqual(len(rows), 825)
        self.assertEqual(
            len({(r["repo"], r["locale"], r["pair"], r["check"]) for r in rows}), 825
        )
        self.assertEqual(
            Counter(r["assessment"] for r in rows),
            {
                "plural": 629,
                "pairing": 95,
                "alternate": 38,
                "interval": 30,
                "battery": 15,
                "override": 9,
                "notation": 6,
                "multi": 3,
            },
        )
        with (ROOT / "docs/rtl-results.csv").open(encoding="utf8") as f:
            manifest = list(csv.DictReader(f))
        self.assertEqual(sum(int(x["pairs"]) for x in manifest), 103833)
        self.assertEqual(len({x["repository"] for x in manifest}), 157)
        counts = Counter((x["repo"], x["locale"], x["check"]) for x in rows)
        for row in manifest:
            for key in [
                "rtl",
                "int_review",
                "int_plural_review",
                "brace_review",
                "brace_plural_review",
            ]:
                self.assertEqual(
                    counts[row["repository"], row["locale"], key], int(row[key])
                )

    @unittest.skipUnless(find_spec("polib"), "requires PO extra")
    def test_field_preservation(self):
        from rtl_candidates import BATTERY, CALENDAR, proposal

        self.assertEqual(proposal("%d hour (%d%%) remaining", BATTERY).count("%Id"), 2)
        self.assertIn(
            "%3$u", proposal("%1$u day, %2$u hour, and %3$u minute before", CALENDAR)
        )
        self.assertIsNone(proposal("Plain text", CALENDAR))

    @unittest.skipUnless(find_spec("polib"), "requires PO extra")
    def test_battery_warning(self):
        from tempfile import TemporaryDirectory

        import catalog

        with TemporaryDirectory() as d:
            p = Path(d) / "demo.po"
            for value, expected in [
                ("charge %Id%%", ["percentage_argument_review"]),
                ("time %Id charge %Id%%", []),
            ]:
                p.write_text(
                    f'#, c-format\nmsgid "time %d charge %d%%"\nmsgstr "{value}"\n',
                    encoding="utf8",
                )
                issues, _, _ = catalog._scan(p, None, gnu_digits=True)
                self.assertEqual([issue[1] for _, issue in issues], expected)
