"""Local message-level reproductions for three observations. Uses no network."""

import argparse
import gettext
import io
import json
import locale
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import polib
from audit_catalogues import SOURCES, snapshot

import catalog


def translated(po, key):
    return gettext.GNUTranslations(io.BytesIO(po.to_binary())).gettext(key)


def require(test):
    if not test:
        raise ValueError("Unexpected message result or status")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument(
        "--persian-date",
        action="store_true",
        help="Also exercise strftime with the installed fa_IR locale on Linux",
    )
    args = p.parse_args()
    items = {s["name"]: s for s in json.loads(SOURCES.read_text())}

    def read(name):
        return polib.pofile(
            str(snapshot(items[name], args.directory, False)), encoding="utf-8"
        )

    po = read("django-oscar")
    key = "Shipping absolute discount benefit"
    require(translated(po, key) == " ")
    po.find(key).msgstr = "تخفیف مبلغ ثابت برای هزینهٔ ارسال"
    require(translated(po, key) == po.find(key).msgstr)
    print("django-oscar: a single space became a non-blank label in memory.")

    if args.persian_date:
        locale.setlocale(locale.LC_TIME, "fa_IR")
        po = read("eog")
        key = "%a, %d %B %Y  %X"
        pattern = translated(po, key)
        require(pattern == "%a, Od% %B OY%  %X")
        date = (2026, 12, 29, 10, 11, 12, 1, 363, 0)
        result = time.strftime(pattern, date)
        alternative = "%a، %Od %B %Y  %X"
        fixed = time.strftime(alternative, date)
        require(not catalog.placeholders_match(key, alternative))
        require(
            "Od%" in result and "OY%" in result and "۲۹" in fixed and "2026" in fixed
        )
        print(
            "eog: literal day and year fragments reproduced in fa_IR. Local alternative rendered both fields and still triggered a warning."
        )

    po = read("django-allauth")
    key = "You cannot remove your primary email address."
    require("%(email)s" in translated(po, key))
    with TemporaryDirectory() as td:
        old = Path(td) / "old.po"
        new = Path(td) / "new.po"
        po.save(str(old))
        change = po.find("This account is currently inactive.")
        change.msgstr = "این حساب در حال حاضر غیرفعال است."
        po.save(str(new))
        require(catalog.run(new) == 1)
        require(catalog.run(new, baseline=old) == 0)
        po.find(key).msgstr = "نمی‌توانید نشانی ایمیل اصلی خود را حذف کنید."
        po.save(str(new))
        require(catalog.run(new, baseline=old) == 0 and catalog.run(new) == 0)
        change.msgstr += " %(unused)s"
        po.save(str(new))
        require(catalog.run(new, baseline=old) == 1)
        print(
            "django-allauth: unchanged, corrected and replacement warnings behaved as expected."
        )


if __name__ == "__main__":
    main()
