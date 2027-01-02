"""Opt-in English-to-Persian polarity prompts, not general meaning checks."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from catalog import main
from pb_integrity import polarity_issue


class SemanticReviewTests(unittest.TestCase):
    def test_explicit_opposites(self):
        for source, target in [
            ("Payment failed", "پرداخت موفق بود"),
            ("Payment succeeded.", "پرداخت ناموفق بود."),
            ("Upload succeeded", "بارگذاری ناموفق شد"),
            ("Download failed", "دانلود با موفقیت انجام شد"),
            ("Registration failed", "ثبت‌نام موفق شد"),
            ("Do not submit before approval", "پیش از تأیید ارسال کنید"),
            ("Don't delete before approval!", "قبل از تایید حذف کنید!"),
            ("Do not save", "ذخیره کنید"),
            ("Do not send", "ارسال کنید"),
        ]:
            with self.subTest(source=source, target=target):
                self.assertEqual(
                    polarity_issue(source, target), "semantic_polarity_review"
                )

    def test_correct_and_out_of_scope(self):
        for source, target in [
            ("Payment failed", "پرداخت ناموفق بود"),
            ("Payment succeeded", "پرداخت موفق بود"),
            ("Payment failed", "پرداخت موفقیت‌آمیز نبود"),
            ("Payment failed", "پرداخت موفق بود اما برگشت خورد"),
            ("Upload failed", "دانلود موفق بود"),
            ("Upload failed because of network", "بارگذاری موفق شد"),
            ("Payment may fail", "پرداخت موفق بود"),
            ("Do not submit before approval", "پس از تأیید ارسال کنید"),
            ("Do not submit before approval", "پیش از تأیید ارسال نکنید"),
            ("Do not submit before approval", "ارسال پیش از تأیید ممنوع است"),
            ("Do not send", "ارسال نکنید"),
            ("Do not save", "بهتر است ذخیره کنید"),
            ("Do not delete", "delete now"),
            ("Do not submit before approval", "ارسال کنید"),
            ("Payment failed", "پرداخت ناموفق نبود"),
            ("Error", "بدون خطا"),
        ]:
            with self.subTest(source=source, target=target):
                self.assertIsNone(polarity_issue(source, target))

    def test_cli_default_and_baseline(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "source.json"
            baseline = folder / "baseline.json"
            target = folder / "target.json"
            source.write_text(
                json.dumps({"a": "Payment failed", "b": "Do not save"}),
                encoding="utf8",
            )
            baseline.write_text(
                json.dumps({"a": "پرداخت ناموفق بود", "b": "ذخیره کنید"}),
                encoding="utf8",
            )
            target.write_text(
                json.dumps({"a": "پرداخت موفق بود", "b": "ذخیره کنید"}),
                encoding="utf8",
            )
            args = [
                str(target),
                "--source",
                str(source),
                "--baseline",
                str(baseline),
                "--baseline-source",
                str(source),
            ]
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args), 0)
            self.assertIn("Flagged 0", out.getvalue())
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([*args, "--persian-semantics"]), 1)
            result = out.getvalue()
            self.assertIn("new row 1: semantic_polarity_review", result)
            self.assertIn("existing row 2: semantic_polarity_review", result)
            self.assertNotIn("پرداخت", result)
            self.assertNotIn("Payment", result)


if __name__ == "__main__":
    unittest.main()
