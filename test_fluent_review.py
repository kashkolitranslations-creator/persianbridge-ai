import contextlib
import io
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import pb_fluent as fluent_review


class MissingParserTests(unittest.TestCase):
    def test_install_hint(self):
        output = io.StringIO()
        with (
            patch.dict("sys.modules", {"fluent.syntax": None}),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(fluent_review.main(["private.ftl", "secret.ftl"]), 2)
        self.assertIn("[fluent]", output.getvalue())
        self.assertNotIn("private", output.getvalue())


@unittest.skipUnless(
    find_spec("fluent") and find_spec("fluent.syntax"),
    "requires optional fluent.syntax",
)
class FluentPilotTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.source = Path(root.name) / "en.ftl"
        self.target = Path(root.name) / "fa.ftl"

    def run_case(self, en, fa):
        self.source.write_text(en, encoding="utf-8")
        self.target.write_text(fa, encoding="utf-8")
        return fluent_review.scan(
            fluent_review.read_catalog(self.source),
            fluent_review.read_catalog(self.target),
        )

    def test_bom(self):
        _, issues = self.run_case("\ufefflabel = 6", "\ufefflabel = ۶")
        self.assertEqual(issues, [])

    def test_duplicate_attribute(self):
        with self.assertRaises(ValueError):
            self.run_case("x = Item", "x = متن\n    .a = 1\n    .a = 2")

    def test_size_limit(self):
        with patch.object(fluent_review, "LIMIT", 8), self.assertRaises(ValueError):
            self.run_case("x = 12345", "x = 1")

    def test_invalid_utf8(self):
        self.source.write_bytes(b"x = \xff")
        with self.assertRaises(UnicodeDecodeError):
            fluent_review.read_catalog(self.source)

    def test_local_digits(self):
        counts, issues = self.run_case("label = Room 6\n", "label = اتاق ۶\n")
        self.assertEqual(counts["literal_pairs"], 1)
        self.assertEqual(issues, [])

    def test_changed_number(self):
        _, issues = self.run_case("label = Room 6\n", "label = اتاق ۸\n")
        self.assertEqual(issues, [("label", "number_review")])

    def test_missing_number(self):
        _, issues = self.run_case("label = Room 6\n", "label = اتاق\n")
        self.assertEqual(issues, [("label", "number_review")])

    def test_placeables_skipped_not_read_as_numbers(self):
        counts, issues = self.run_case(
            "label = { NUMBER($item, minimumFractionDigits: 2) }\n",
            "label = { NUMBER($item, minimumFractionDigits: 3) }\n",
        )
        self.assertEqual(counts["complex_skipped"], 1)
        self.assertEqual(issues, [])

    def test_variable_rename(self):
        _, issues = self.run_case("label = { $name }\n", "label = { $other }\n")
        self.assertEqual(issues, [("label", "variable_set_review")])

    def test_repeat_variables_not_rejected(self):
        _, issues = self.run_case(
            "label = { $name }\n", "label = { $name } و { $name }\n"
        )
        self.assertEqual(issues, [])

    def test_attributes_and_terms(self):
        _, issues = self.run_case(
            "-term = Item 5\nlabel = Name\n    .hint = 7\n",
            "-term = مورد ۶\nlabel = نام\n    .hint = ۷\n",
        )
        self.assertEqual(issues, [("-term", "number_review")])

    def test_missing_attribute(self):
        _, issues = self.run_case("label = Name\n    .hint = hello\n", "label = نام\n")
        self.assertEqual(issues, [("label.hint", "missing_pattern")])

    def test_reordered_ids(self):
        _, issues = self.run_case("a = 1\nb = 2\n", "b = ۲\na = ۱\n")
        self.assertEqual(issues, [])

    def test_direction_override(self):
        _, issues = self.run_case("label = text\n", "label = متن\u202e\n")
        self.assertIn(("label", "direction_override"), issues)

    def test_invalid_syntax(self):
        with self.assertRaises(ValueError):
            self.run_case("label = valid\n", "label = {\n")

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            self.run_case("label = valid\n", "label = یک\nlabel = دو\n")

    def test_default_output_private_and_advisory(self):
        self.run_case("secret = Room 6\n", "secret = اتاق ۸\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = fluent_review.main([str(self.source), str(self.target)])
        self.assertEqual(result, 0)
        self.assertIn("number_review: 1", out.getvalue())
        self.assertNotIn("secret", out.getvalue())
        self.assertNotIn("Room", out.getvalue())
        self.assertNotIn(str(self.source), out.getvalue())

    def test_explicit_ids_are_limited_without_truncating_counts(self):
        self.run_case("".join(f"label{i:03} = 1\n" for i in range(101)), "label000 = 2")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = fluent_review.main(
                [str(self.source), str(self.target), "--show-ids"]
            )
        self.assertEqual(result, 0)
        self.assertIn("Review prompts: 101", output.getvalue())
        self.assertIn("label099: missing_pattern", output.getvalue())
        self.assertNotIn("label100", output.getvalue())
        self.assertIn("Only first 100", output.getvalue())

    def test_invalid_file_exit(self):
        self.source.write_text("label = valid\n")
        self.target.write_text("label = {\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(
                fluent_review.main([str(self.source), str(self.target)]), 2
            )
        self.assertNotIn(str(self.target), output.getvalue())
        self.assertNotIn("label", output.getvalue())


if __name__ == "__main__":
    unittest.main()
