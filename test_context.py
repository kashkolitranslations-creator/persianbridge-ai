import unittest

from persianbridge import check_translation as check
from persianbridge import normalize


class Context(unittest.TestCase):
    def test_percent_attached_to_wrong_value(self):
        self.assertEqual(check("5% of 12", "۱۲٪ از ۵"), ["percent_mismatch"])

    def test_percentage_reordered(self):
        self.assertFalse(check("5% of 12", "از ۱۲ به میزان ۵ ٪"))

    def test_single_currency_attached_to_wrong_value(self):
        self.assertEqual(
            check("£10 and 20 units", "۱۰ عدد و ۲۰ پوند"), ["currency_mismatch"]
        )

    def test_tight_currency_bindings(self):
        self.assertEqual(check("£5 €6", "£6 €5"), ["currency_mismatch"])
        self.assertFalse(check("£5 €6", "۶€ ۵£"))

    def test_ambiguous_spacing(self):
        self.assertFalse(check("5 £ 6", "£6 and 5"))

    def test_date_status(self):
        from persianbridge import date_status

        self.assertEqual(date_status("۲۰۲۴-۰۲-۲۹", "gregorian"), "valid")
        self.assertEqual(date_status("1900/02/29", "gregorian"), "invalid")
        self.assertEqual(date_status("۱۴۰۵/۰۷/۳۱", "solar_hijri"), "invalid")
        self.assertEqual(date_status("۱۴۰۵/۰۶/۳۱", "solar_hijri"), "valid")
        self.assertEqual(date_status("۱۴۰۳/۱۲/۳۰", "solar_hijri"), "review")
        for s in ["1400-01/05", "01/02/2026", "0000/01/01", "1400/12/31", "1402/00/00"]:
            self.assertEqual(date_status(s, "solar_hijri"), "invalid")
        with self.assertRaises(ValueError):
            date_status("2023/12/31", "automatic")

    def test_digit_variants(self):
        for n in range(101):
            for start in (0x660, 0x6F0):
                digits = "".join(chr(start + int(c)) for c in str(n))
                self.assertFalse(check(f"£{n}.50", f"{digits}٫۵ پوند"))
                self.assertIn("number_mismatch", check(str(n + 1), digits))

    def test_normalize_idempotent(self):
        for sep in ("\u200c", "\t", "\r\n", "\u00a0", " "):
            text = normalize("  مي" + sep + "كنم ")
            self.assertEqual(text, normalize(text))
            self.assertEqual(text.count("\u200c"), sep.count("\u200c"))
