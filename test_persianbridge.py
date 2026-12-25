import unittest

from persianbridge import check_translation, normalize


class Tests(unittest.TestCase):
    def test_variants(self):
        self.assertEqual(normalize("يك  كتاب"), "یک کتاب")

    def test_zwnj(self):
        self.assertEqual(normalize("می‌روم"), "می‌روم")

    def test_numbers(self):
        self.assertEqual(check_translation("12", "۱۲"), [])

    def test_mismatch(self):
        self.assertIn("number_mismatch", check_translation("12", "۱۳"))

    def test_empty(self):
        self.assertIn("empty_target", check_translation("hello", ""))

    def test_lines(self):
        self.assertEqual(normalize(" a  b\n c "), "a b\nc")


if __name__ == "__main__":
    unittest.main()
