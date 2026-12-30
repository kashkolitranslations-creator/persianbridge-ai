"""Deterministic synthetic checks. Optional CSV export for inspection."""

import csv
import sys

from pb_review import LANGS, review

digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def cases():
    for i in range(1000, 11000):
        j = (i // 10) % 6
        w = ["مبلغ", "مبلغ", "رقم", "مبلغ", "اندازه", "بڕ"][j]
        n = str(i).translate(digits)
        a = f"Amount {i}"
        b = f"{w} {n}"
        x, y, c = [
            (a, b, ""),
            (a, "", "empty_target"),
            (a, b + "۱", "number_mismatch"),
            (a, a, "unchanged_text"),
            (a + ". Pay now.", b, "possible_omission"),
            (a + " {id}", b + " {key}", "placeholder_review"),
            ("AB-" + str(i), "CD-" + n, "reference_review"),
            ("£" + str(i), "$" + n, "currency_mismatch"),
            (str(i) + "%", n, "percent_mismatch"),
            (f"2026/10/01 {a}", f"2026/01/10 {b}", "date_mismatch"),
        ][i % 10]
        yield LANGS[j], x, y, c


if __name__ == "__main__":
    rows = list(cases())
    if len(sys.argv) > 1:
        with open(sys.argv[1], "x", newline="", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow(["profile", "source", "target", "expected_code"])
            writer.writerows(rows)
    errors = 0
    for lang, a, b, c in rows:
        flags = review([(a, b)], lang=lang)["alerts"]
        if (not c and flags) or (c and (not flags or c not in flags[0]["warnings"])):
            errors += 1
            if errors < 4:
                print(a, b, c, flags)
    print(len(rows), "cases;", errors, "failed expectations")
    sys.exit(int(errors > 0))
