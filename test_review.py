import csv
import io
import tempfile
import unittest
from pathlib import Path

from audit_csv import audit, findings, pairs
from persianbridge import check_translation, normalize, numbers
from search_glossary import search


class Review(unittest.TestCase):
    def test_compose(self):
        self.assertEqual(normalize("ا\u0654"), "أ")

    def test_nonbreaking_space(self):
        self.assertEqual(normalize("الف\u00a0  ب"), "الف ب")

    def test_mixed_line_endings(self):
        self.assertEqual(normalize("a\rb\r\nc"), "a\nb\nc")

    def test_empty_line(self):
        self.assertEqual(normalize(" a\n \n b "), "a\n\nb")

    def test_idempotent(self):
        x = normalize("  يك\t  می‌روم\n ")
        self.assertEqual(normalize(x), x)

    def test_preserve_tashdid(self):
        self.assertIn("ّ", normalize("شدّت"))

    def test_preserve_hamza(self):
        self.assertEqual(normalize("ئ"), "ئ")

    def test_mixed_digits(self):
        self.assertEqual(numbers("١۲3"), {"123": 1})

    def test_repeated_amount(self):
        self.assertEqual(numbers("۴ 4"), {"4": 2})

    def test_reordered(self):
        self.assertFalse(check_translation("3 and 12", "۱۲ و ۳"))

    def test_sign(self):
        self.assertNotEqual(numbers("−۴"), numbers("4"))

    def test_decimal_swap(self):
        self.assertIn("number_mismatch", check_translation("1.5", "5.1"))

    def test_grouping(self):
        self.assertEqual(numbers("۱٬۲۰۰٫۵"), numbers("1,200.50"))

    def test_fraction(self):
        self.assertEqual(numbers(".75"), numbers("۰٫۷۵"))

    def test_zero_fraction(self):
        self.assertEqual(numbers(".0"), numbers("0"))

    def test_postal_id(self):
        self.assertNotEqual(numbers("012"), numbers("12"))

    def test_precision(self):
        self.assertNotEqual(numbers("9.0000000000000001"), numbers("9"))

    def test_positive(self):
        self.assertEqual(numbers("+۳"), numbers("3"))

    def test_large(self):
        self.assertEqual(numbers("۸" * 5000), {"8" * 5000: 1})

    def test_rtl_only(self):
        self.assertIn("empty_target", check_translation("please", "\u200f\u200c"))

    def test_only_diacritics(self):
        self.assertIn("empty_target", check_translation("yes", "َ"))

    def test_blank_pair(self):
        self.assertFalse(check_translation(" ", "\t"))

    def test_source_missing(self):
        self.assertIn("empty_source", check_translation("", "سلام"))

    def test_date_reorder(self):
        self.assertIn("date_mismatch", check_translation("12/03/2026", "03/12/2026"))

    def test_date_digits(self):
        self.assertFalse(check_translation("2026-12-25", "۲۰۲۶-۱۲-۲۵"))

    def test_date_loss(self):
        self.assertIn("date_mismatch", check_translation("01/02/03", "01 02 03"))

    def test_currency_change(self):
        self.assertEqual(check_translation("£20", "€۲۰"), ["currency_mismatch"])

    def test_rial(self):
        self.assertFalse(check_translation("30﷼", "۳۰ ریال"))

    def test_currency_code(self):
        self.assertFalse(check_translation("GBP150", "۱۵۰ پوند"))

    def test_currency_word(self):
        self.assertFalse(check_translation("material", "ماده"))

    def test_currency_count(self):
        self.assertIn("currency_mismatch", check_translation("€1 €2", "۱ و ۲ یورو"))

    def test_dollar_ambiguity(self):
        self.assertIn("currency_mismatch", check_translation("$4", "USD 4"))

    def test_percent(self):
        self.assertFalse(check_translation("50%", "۵۰٪"))

    def test_percent_loss(self):
        self.assertEqual(check_translation("5%", "۵"), ["percent_mismatch"])

    def test_term_missing(self):
        self.assertIn(
            "term_review",
            check_translation("Invoice", "برگه", terms=[("invoice", "صورتحساب")]),
        )

    def test_term_variant(self):
        self.assertFalse(check_translation("Book", "كتاب", terms=[("book", "کتاب")]))

    def test_term_substring(self):
        self.assertFalse(check_translation("booking", "رزرو", terms=[("book", "کتاب")]))

    def test_term_reverse(self):
        self.assertTrue(check_translation("كتاب", "paper", terms=[("کتاب", "book")]))

    def test_synonyms_off(self):
        self.assertFalse(check_translation("invoice", "فاکتور"))

    def test_duplicate(self):
        self.assertEqual(
            list(findings([("a", "يك"), ("b", "یک")]))[-1], (2, "duplicate_target")
        )

    def test_repeat(self):
        self.assertEqual(list(findings([("A", "X"), ("a", "x")]))[-1], (2, ""))

    def test_alternative(self):
        self.assertEqual(
            list(findings([("A", "X"), ("a", "y")]))[-1], (2, "inconsistent_target")
        )

    def test_no_duplicate_missing(self):
        self.assertEqual(
            list(findings([("a", ""), ("b", "")]))[-1], (2, "empty_target")
        )

    def test_header_order(self):
        self.assertEqual(
            list(pairs(io.StringIO("target,id,source\nb,1,a"))), [("a", "b")]
        )

    def test_quoted(self):
        self.assertEqual(
            list(pairs(io.StringIO('source,target\n"a,\nb",c'))), [("a,\nb", "c")]
        )

    def test_extra_field(self):
        with self.assertRaises(ValueError):
            list(pairs(io.StringIO("source,target\n1,2,3")))

    def test_missing_field(self):
        with self.assertRaises(ValueError):
            list(pairs(io.StringIO("source,target\n1")))

    def test_duplicate_header(self):
        with self.assertRaises(ValueError):
            list(pairs(io.StringIO("source,target,target")))

    def test_unclosed_quote(self):
        with self.assertRaises(csv.Error):
            list(pairs(io.StringIO('source,target\n"bad,2')))

    def test_glossary_sync(self):
        self.assertEqual(
            Path("glossary.csv").read_bytes(),
            Path("bridge_data/glossary.csv").read_bytes(),
        )

    def test_glossary_metadata(self):
        with open("glossary.csv", encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(
            all(all(r.values()) and r["review"] == "unreviewed" for r in rows)
        )
        self.assertEqual(len({(r["english"], r["domain"]) for r in rows}), len(rows))

    def test_lookup_domain(self):
        self.assertTrue(search("PANIC", "Mental Health"))

    def test_custom_terms(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "custom.csv"
            p.write_text("english,persian,domain\nx,ي,test", encoding="utf8")
            self.assertEqual(search("ی", path=p)[0]["english"], "x")


class Files(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.src = Path(d.name) / "in.csv"
        self.out = self.src.with_name("out.csv")
        self.src.write_text("source,target\n=SECRET,۳\n", encoding="utf-8-sig")

    def test_bom_and_redaction(self):
        self.assertEqual(audit(self.src, self.out), 1)
        self.assertNotIn("SECRET", self.out.read_text())

    def test_existing(self):
        self.out.write_text("keep")
        with self.assertRaises(FileExistsError):
            audit(self.src, self.out)
        self.assertEqual(self.out.read_text(), "keep")

    def test_invalid_utf(self):
        self.src.write_bytes(b"\xff")
        with self.assertRaises(UnicodeError):
            audit(self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_no_partial_parse(self):
        self.src.write_text("source,target\n1,1\n2")
        with self.assertRaises(ValueError):
            audit(self.src, self.out)
        self.assertFalse(self.out.exists())


class AmountContext(unittest.TestCase):
    def test_changed_fraction(self):
        self.assertIn("number_mismatch", check_translation("½", "⅓"))

    def test_fraction_lost(self):
        self.assertIn("number_mismatch", check_translation("1½", "۱"))

    def test_fraction_repeated(self):
        self.assertFalse(check_translation("½ + ½", "½ و ½"))

    def test_swapped_currency(self):
        self.assertEqual(
            check_translation("Fee £10 and deposit €20", "هزینه ۱۰ € و پیش‌پرداخت ۲۰ £"),
            ["currency_mismatch"],
        )

    def test_reordered_currency(self):
        self.assertFalse(check_translation("£10.50 and €20", "۲۰ یورو و ۱۰٫۵ پوند"))

    def test_ambiguous_price(self):
        self.assertFalse(check_translation("£10 €20", "۱۰ پوند و ۲۰ یورو"))

    def test_multiple_prices(self):
        self.assertIn(
            "currency_mismatch", check_translation("£1, £2 and €3", "£1, €2 and £3")
        )
