"""A deterministic 5 × 5 × 5 × 8 placeholder regression matrix."""

import unittest

from persianbridge import check_translation


def cases():
    for pattern in ("{%s}", "{{%s}}", "${%s}", "%%(%s)s", "%%(%s)d"):
        for name in ("user", "total_due", "Name", "code2", "n"):
            a, b, c = (pattern % k for k in (name, "other", "changed"))
            for en, fa in (
                ("Invoice", "صورت‌حساب"),
                ("File", "پرونده"),
                ("Name", "نام"),
                ("Receipt", "رسید"),
                ("Dates", "تاریخ‌ها"),
            ):
                for x, y, error in [
                    (a, a, False),
                    (a + b, b + a, False),
                    (a + a, a + a, False),
                    (a, c, True),
                    (a, "", True),
                    (a, a + a, True),
                    (a + b, b + c, True),
                    (a + a, a, True),
                ]:
                    yield f"{en}: {x}", f"{fa}: {y}", error


class PlaceholderMatrix(unittest.TestCase):
    def test_matrix(self):
        entries = list(cases())
        self.assertEqual(len(set(entries)), 1000)
        for a, b, error in entries:
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    "placeholder_mismatch" in check_translation(a, b), error
                )
