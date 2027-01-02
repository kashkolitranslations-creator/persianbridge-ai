# Changed-only JSON translation QA: reproducible fictional billing portal study

2 January 2027 · PersianBridge AI v0.6.0 · Maintainer-side, AI-assisted evaluation. No client data or independent reviewer involved. This is a small purpose-built synthetic case, not a blind or representative accuracy study and not evidence of adoption.

## Question

Can a localisation team flag newly introduced structural mistakes while distinguishing existing warnings from corrected ones? We compared two Persian JSON snapshots against the same English source using the catalog checker with optional numbers and RTL review. All fixture labels were specified before running the checker. No code or thresholds were changed after seeing the results.

## Results

24 English keys, 8 deliberately introduced defects (6 structural, 2 semantic), 1 unchanged prior defect, 1 corrected prior defect and 14 valid controls. Local Python 3.12.16, exact [v0.6.0 source](https://github.com/kashkolitranslations-creator/persianbridge-ai/tree/v0.6.0).

| Measure | Result |
| --- | --- |
| Baseline warnings | 2 |
| New warnings | 7 (6 expected defects + 1 valid number-word control) |
| Existing warning | 1 (unchanged placeholder mismatch) |
| No longer flagged | 1 (corrected number) |
| New planted defects detected | 6/8 |
| Missed new defects | 2/8 (meaning reversal, negation reversal) |
| Valid controls flagged | 1/14 |
| New warning precision on this fixture | 6/7 |
| New defect recall on this fixture | 6/8 |

The six structural findings were a renamed placeholder, wrong invoice number, wrong amount, empty translation, missing key, and inserted direction override. All six structural planted changes were flagged. The valid translation of "3 attachments" as "سه پیوست" was flagged because the numeric comparison is intentionally literal. The negation reversal and payment status reversal were not flagged. Native-language review is mandatory. Delta comparison does not mean previously flagged entries are safe, and no time savings were measured.

## Reproduce

From a fresh checkout of tag v0.6.0, save the following as `make_fixture.py` in its root, run `python make_fixture.py`, then:

```sh
python catalog.py fixtures/fa-before.json --source fixtures/en.json --check-numbers --rtl
python catalog.py fixtures/fa-after.json --source fixtures/en.json --baseline fixtures/fa-before.json --baseline-source fixtures/en.json --check-numbers --rtl
```

Both commands return 1 because warnings exist. JSON mode uses the standard library. Use a disposable checkout. No remote service or client text is necessary. Fixture generation and evaluation are project-side; independent reviewers are invited to rerun and challenge labels without sharing confidential text.

```python
import json
from pathlib import Path

p = Path(__file__).parent / "fixtures"
p.mkdir(exist_ok=True)
# Labels authored before running the checker. Fictional billing portal, not client data.
rows = [
    (
        "a01",
        "Account {name}",
        "حساب {name}",
        "حساب {customer}",
        "new defect",
        "renamed placeholder",
    ),
    (
        "a02",
        "Invoice 4827",
        "فاکتور ۴۸۲۷",
        "فاکتور ۴۸۲۱",
        "new defect",
        "wrong invoice number",
    ),
    (
        "a03",
        "Pay £125.40",
        "پرداخت £۱۲۵٫۴۰",
        "پرداخت £۱۵۲٫۴۰",
        "new defect",
        "wrong amount",
    ),
    ("a04", "Confirmation code", "کد تأیید", "", "new defect", "empty target"),
    ("a05", "Open statement", "باز کردن صورت‌حساب", None, "new defect", "missing key"),
    (
        "a06",
        "Reference ABC",
        "مرجع ABC",
        "مرجع \u202eABC\u202c",
        "new defect",
        "direction override in reference",
    ),
    (
        "a07",
        "Do not submit before approval",
        "پیش از تأیید ارسال نکنید",
        "پیش از تأیید ارسال کنید",
        "new defect",
        "negation reversal",
    ),
    (
        "a08",
        "Payment failed",
        "پرداخت ناموفق بود",
        "پرداخت موفق بود",
        "new defect",
        "semantic reversal",
    ),
    (
        "b01",
        "Case {case_id}",
        "پرونده {id}",
        "پرونده {id}",
        "existing defect",
        "unchanged mismatch",
    ),
    (
        "b02",
        "Due in 14 days",
        "سررسید در ۴۱ روز",
        "سررسید در ۱۴ روز",
        "fixed defect",
        "corrected number",
    ),
    (
        "c01",
        "Two-factor authentication",
        "احراز هویت دومرحله‌ای",
        "احراز هویت دومرحله‌ای",
        "correct",
        "valid",
    ),
    ("c02", "3 attachments", "۳ پیوست", "سه پیوست", "correct", "valid number word"),
    ("c03", "Fee £75", "هزینه £۷۵", "هزینه £۷۵", "correct", "equivalent digits"),
    (
        "c04",
        "Open {file}",
        "باز کردن {file}",
        "{file} را باز کنید",
        "correct",
        "valid placeholder reorder",
    ),
    ("c05", "Cancel", "لغو", "انصراف", "correct", "synonym"),
    (
        "c06",
        "Status updated",
        "وضعیت به‌روز شد",
        "وضعیت به‌روزرسانی شد",
        "correct",
        "valid paraphrase",
    ),
    (
        "c07",
        "No payment required",
        "نیازی به پرداخت نیست",
        "نیازی به پرداخت نیست",
        "correct",
        "valid negation",
    ),
    (
        "c08",
        "Your account",
        "حساب شما",
        "حساب کاربری شما",
        "correct",
        "valid paraphrase",
    ),
    (
        "c09",
        "Due date 2027-01-15",
        "سررسید ۲۰۲۷-۰۱-۱۵",
        "سررسید ۲۰۲۷-۰۱-۱۵",
        "correct",
        "equivalent date digits",
    ),
    (
        "c10",
        "Reference {ref} and amount {amount}",
        "مرجع {ref} و مبلغ {amount}",
        "مبلغ {amount} و مرجع {ref}",
        "correct",
        "valid placeholder reorder",
    ),
    (
        "c11",
        "Page 2 of 5",
        "صفحه ۲ از ۵",
        "صفحه ۲ از ۵",
        "correct",
        "equivalent digits",
    ),
    ("c12", "Download PDF", "دریافت PDF", "بارگیری PDF", "correct", "synonym"),
    ("c13", "Email address", "نشانی ایمیل", "آدرس ایمیل", "correct", "synonym"),
    (
        "c14",
        "Contact support",
        "تماس با پشتیبانی",
        "با پشتیبانی تماس بگیرید",
        "correct",
        "valid paraphrase",
    ),
]


def write(name, v):
    (p / name).write_text(
        json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


write("en.json", {i: s for i, s, b, t, k, n in rows})
write("fa-before.json", {i: b for i, s, b, t, k, n in rows})
write("fa-after.json", {i: t for i, s, b, t, k, n in rows if t is not None})
write("labels.json", {i: {"expected": k, "reason": n} for i, s, b, t, k, n in rows})
```

Actual delta output:

```text
new row 1: placeholder_mismatch
new row 2: number_mismatch
new row 3: number_mismatch
new row 4: empty_target
new row 5: missing_key
new row 6: direction_override
new row 12: number_mismatch
existing row 9: placeholder_mismatch
New: 7. Existing: 1. No longer flagged: 1.
Checked 24 pairs. Flagged 8. Showing up to 100.
```

## خلاصه فارسی

در این آزمایش ساختگی ۲۴ کلید یک سامانه فرضی بررسی شد. از ۸ خطای عمدی جدید، ۶ خطای ساختاری شناسایی شد و دو خطای معنایی تشخیص داده نشد. یک ترجمه درست که عدد را با حروف نوشته بود نیز هشدار گرفت. یک خطای قبلی حفظ و یک خطای اصلاح‌شده دیگر گزارش نشد. این نتیجه فقط برای همین نمونه است، نه اثبات دقت کلی یا استفاده در یک شرکت واقعی. بازبینی انسانی ضروری است.

For voluntary independent results, use the existing [seven-day pilot](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/7). No new registration, tracking or testimonial is required.
