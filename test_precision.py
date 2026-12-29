"""Named fields, argument order, precision and literal percent regression tests."""

import unittest

from persianbridge import placeholders_match


class Precision(unittest.TestCase):
    def test_changed_fields(self):
        for a, b in [
            ("%(amount).2f", "%(fee).2f"),
            ("%(amount).2f", "%(amount).3f"),
            ("%(amount)08.2f", "%(price)08.2f"),
            ("%(amount)+.2f", "%(amount).2f"),
            ("%(x).2f %(x).2f", "%(x).2f"),
            ("%2$.2f", "%1$.2f"),
            ("%.2f %s", "%s %.2f"),
            ("%.3f %.2f", "%.2f %.3f"),
            ("%04d", "%06d"),
            ("%%%(name).1f", "%%%(value).1f"),
        ]:
            with self.subTest(a=a, b=b):
                self.assertFalse(placeholders_match(a, b))

    def test_equivalent(self):
        for a, b in [
            ("Report %(amount).2f", "گزارش %(amount).2f"),
            ("%(x).2f %(y).3f", "%(y).3f %(x).2f"),
            ("%1$.2f %2$s", "%2$s %1$.2f"),
            ("%%(x).2f", "%%(y).2f"),
            ("25% discount", "۲۵٪ تخفیف"),
            ("%.2f", "%.2f"),
        ]:
            with self.subTest(a=a, b=b):
                self.assertTrue(placeholders_match(a, b))

    def test_anonymous_brace_count(self):
        for a, b in [
            ("Files {}", "فایل‌ها"),
            ("{} / {}", "{}"),
            ("{name} {}", "{name}"),
            ("{} {}", "{}{}{}"),
            ("{}", "{{}}"),
            ("{}", "{user}"),
        ]:
            self.assertFalse(placeholders_match(a, b))
        for a, b in [
            ("{{}}", ""),
            ("{} {}", "{}{}"),
            ("{name} {}", "{} {name}"),
            ("{}%s", "{}%s"),
        ]:
            self.assertTrue(placeholders_match(a, b))
