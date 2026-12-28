"""Build paired English–Persian development examples, without using checker output."""

import csv
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "data" / "persian-challenges.csv"
DIGITS = ["۰۱۲۳۴۵۶۷۸۹٫٬", "٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,"]


def digits(text, i):
    return str(text).translate(str.maketrans("0123456789.,", DIGITS[i % 3]))


def labels(s):
    return [part.split("/") for part in s.split("|")]


def example(kind, i):
    # 50 base cases per family, each paired with a single deliberate change.
    j = i % 10
    n = 13 + i * 7

    def d(v):
        return digits(v, i)

    if kind in ("number", "currency"):
        name, term = labels(
            "Registration fee/هزینه ثبت|Refund/بازپرداخت|Rent/اجاره|Outstanding balance/مانده بدهی|Travel allowance/کمک‌هزینه سفر|Deposit/بیعانه|Shipping cost/هزینه ارسال|Total/مجموع|Discount/تخفیف|Tax/مالیات"
        )[j]
        if kind == "number":
            amount = f"{(i + 1) * 127.35:,.2f}"
            return (
                f"{name}: £{amount}",
                f"{term}: £{d(amount)}",
                f"{term}: £{d(f'{(i + 1) * 127.35 + 10:,.2f}')}",
            )
        en, fa, bad = labels(
            "euros/یورو/پوند|pounds/پوند/یورو|tomans/تومان/ریال|Iranian rials/ریال/تومان|US dollars/دلار آمریکا/پوند"
        )[i % 5]
        return f"{name}: {n} {en}", f"{term}: {d(n)} {fa}", f"{term}: {d(n)} {bad}"
    if kind == "date":
        en, fa = labels(
            "Start date/تاریخ آغاز|Expiry date/تاریخ انقضا|Hearing/جلسه رسیدگی|Collection/تحویل گرفتن|Interview/مصاحبه|Deadline/مهلت|Publication/انتشار|Arrival/ورود|Inspection/بازرسی|Payment/پرداخت"
        )[j]
        date = f"{2027 + i % 3}-{i % 12 + 1:02d}-{i % 26 + 1:02d}"
        sep = "/" if i % 2 else "-"
        root = date[:-2].replace("-", sep)
        return (
            f"{en}: {date}",
            f"{fa}: {d(root + date[-2:])}",
            f"{fa}: {d(root + str(i % 26 + 2).zfill(2))}",
        )
    if kind == "reference":
        en, fa = labels(
            "Invoice/فاکتور|Case/پرونده|Reference/شماره مرجع|Claim/شماره درخواست|Identifier/شناسه"
        )[i % 5]
        code = chr(65 + i % 20) + chr(65 + i // 5)
        return f"{en} {code}-{n}", f"{fa} {code}-{d(n)}", f"{fa} {code[0]}Z-{d(n)}"
    if kind == "unit":
        en, fa, unit, good, bad = labels(
            "Height/ارتفاع/metres/متر/سانتی‌متر|Length/طول/cm/سانتی‌متر/میلی‌متر|Distance/مسافت/km/کیلومتر/متر|Mass/جرم/grams/گرم/کیلوگرم|Width/عرض/mm/میلی‌متر/متر|Weight/وزن/kg/کیلوگرم/گرم|Thickness/ضخامت/mm/میلی‌متر/سانتی‌متر|Depth/عمق/metres/متر/کیلومتر|Radius/شعاع/cm/سانتی‌متر/متر|Net weight/وزن خالص/grams/گرم/میلی‌گرم"
        )[j]
        return f"{en}: {n} {unit}", f"{fa}: {d(n)} {good}", f"{fa}: {d(n)} {bad}"
    if kind == "field":
        en, fa, key = labels(
            "Balance/مانده/balance|Interest/سود/interest|Total/جمع/total|Shipping/هزینه ارسال/shipping|Price/قیمت/price|Length/طول/length|Rate/نرخ/rate|Credit/اعتبار/credit|Mass/جرم/mass|Fee/هزینه/fee"
        )[j]
        suffix = [".2f", "08.2f", ".3f", "+.1f", "04d"][i // 10]
        token = f"%({key}){suffix}"
        return f"{en}: {token}", f"{fa}: {token}", f"{fa}: %(other){suffix}"
    if kind == "weekday":
        en, fa = labels(
            "Meeting/جلسه|Departure/حرکت|Class/کلاس|Delivery/تحویل|Registration/ثبت نام|Return/بازگشت|Rehearsal/تمرین|Appointment/قرار ملاقات|Visit/بازدید|Exam/آزمون"
        )[j]
        days = labels(
            "Monday/دوشنبه|Tuesday/سه‌شنبه|Wednesday/چهارشنبه|Thursday/پنج‌شنبه|Friday/جمعه|Saturday/شنبه|Sunday/یکشنبه"
        )
        day, good = days[i % 7]
        return f"{en}: {day}", f"{fa}: {good}", f"{fa}: {days[(i + 2) % 7][1]}"
    if kind == "timing":
        en, fa = labels(
            "Call/تماس بگیرید|Register/ثبت نام کنید|Pay/پرداخت کنید|Arrive/حاضر شوید|Sign/امضا کنید"
        )[i % 5]
        event, term = labels(
            "meeting/جلسه|class/کلاس|interview/مصاحبه|visit/بازدید|test/آزمون|session/نشست|trip/سفر|workshop/کارگاه|rehearsal/تمرین|inspection/بازرسی"
        )[i // 5]
        when, good, bad = (
            ("before", "قبل از", "بعد از") if i % 2 else ("after", "پس از", "پیش از")
        )
        return (
            f"{en} {when} the {event}.",
            f"{good} {term} {fa}.",
            f"{bad} {term} {fa}.",
        )
    if kind == "negation":
        en, fa = labels(
            "receipt/رسید|invoice/فاکتور|request/درخواست|report/گزارش|message/پیام|file/پرونده|form/فرم|letter/نامه|notice/اطلاعیه|order/سفارش"
        )[j]
        verb, term = labels(
            "sent/ارسال|received/دریافت|recorded/ثبت|checked/بررسی|deleted/حذف"
        )[i // 10]
        positive, negative = f"{fa} {term} شد.", f"{fa} {term} نشد."
        return (
            (f"The {en} was {verb}.", positive, negative)
            if i % 2
            else (f"The {en} was not {verb}.", negative, positive)
        )
    if kind == "destination":
        en, fa = labels(
            "Go/بروید|Return/برگردید|Walk/پیاده بروید|Drive/با خودرو بروید|Take a taxi/با تاکسی بروید"
        )[i % 5]
        place, good, bad = labels(
            "library/کتابخانه/آزمایشگاه|bank/بانک/اداره پست|airport/فرودگاه/ایستگاه|school/مدرسه/دانشگاه|stadium/ورزشگاه/پارک|market/بازار/بانک|theatre/تئاتر/سینما|hotel/هتل/موزه|office/دفتر/خانه|station/ایستگاه/فرودگاه"
        )[i // 5]
        return f"{en} to the {place}.", f"به {good} {fa}.", f"به {bad} {fa}."
    raise ValueError(kind)


def cases():
    kinds = [
        "number",
        "currency",
        "date",
        "reference",
        "unit",
        "field",
        "weekday",
        "timing",
        "negation",
        "destination",
    ]
    for kind in kinds:
        for i in range(50):
            a, b, c = example(kind, i)
            for label, target in [("valid", b), ("error", c)]:
                yield [f"{kind}-{i + 1:02}-{label}", label, kind, a, target]


if __name__ == "__main__":
    rows = list(cases())
    if len(rows) != 1000 or len({tuple(r[-2:]) for r in rows}) != 1000:
        raise ValueError("Duplicate or missing cases")
    with DEST.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["id", "expectation", "category", "source", "target"])
        writer.writerows(rows)
