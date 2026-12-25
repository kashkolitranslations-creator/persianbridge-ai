"""Offline Persian/English checks. Flags require human review."""

import argparse
import re
import unicodedata as ud
from collections import Counter

_VARIANTS = str.maketrans("يك", "یک")
_SEPARATORS = str.maketrans("٫٬−", ".,-")
_AMOUNT = re.compile(r"(?<!\d)[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)")
_DATE = re.compile(r"(?<!\d)(\d{1,4})[./-](\d{1,2})[./-](\d{1,4})(?!\d)")
_MONEY = {
    "﷼": "irr",
    "£": "gbp",
    "پوند": "gbp",
    "€": "eur",
    "یورو": "eur",
    "$": "dollar",
    "دلار": "dollar",
    "ریال": "irr",
    "تومان": "toman",
    "gbp": "gbp",
    "eur": "eur",
    "usd": "usd",
    "irr": "irr",
    "toman": "toman",
    "rial": "irr",
}
_CURRENCY = re.compile(
    r"[﷼£€$]|(?<![^\W\d_])(?:"
    + "|".join(_MONEY.keys() - set("﷼£€$"))
    + r")(?![^\W\d_])"
)


def normalize(text):
    """Preserve half spaces and line boundaries, including lone CR."""
    value = (
        ud.normalize("NFC", text)
        .translate(_VARIANTS)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
    )
    return "\n".join(
        re.sub(r"[^\S\n]+", " ", line).strip() for line in value.split("\n")
    )


def _ascii(text):
    return "".join(
        str(ud.decimal(c)) if c.isdecimal() else c for c in text.translate(_SEPARATORS)
    )


def numbers(text):
    """Compare signed numeric tokens without floating point rounding."""

    def canonical(value):
        value = value.replace(",", "").lstrip("+")
        value = re.sub(r"^(-?)\.", r"\g<1>0.", value)
        if "." in value:
            value = value.rstrip("0").rstrip(".")
        return value

    return Counter(
        canonical(m[0]) for m in _AMOUNT.finditer(_DATE.sub(r"\1 \2 \3", _ascii(text)))
    )


def key(text):
    return normalize(text).casefold()


def blank(text):
    return not any(ud.category(c)[0] in "LNPS" for c in text)


def _has(text, term):
    return bool(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text))


def check_translation(source, target, *, terms=()):
    """terms contains explicitly chosen source → target pairs."""
    a, b = key(source), key(target)
    warnings = []
    if blank(b) and not blank(a):
        warnings.append("empty_target")
    if blank(a) and not blank(b):
        warnings.append("empty_source")
    if numbers(a) != numbers(b):
        warnings.append("number_mismatch")
    if Counter(_DATE.findall(_ascii(a))) != Counter(_DATE.findall(_ascii(b))):
        warnings.append("date_mismatch")

    def money(s):
        return Counter(_MONEY[m] for m in _CURRENCY.findall(s))

    if money(a) != money(b):
        warnings.append("currency_mismatch")
    if a.count("%") + a.count("٪") != b.count("%") + b.count("٪"):
        warnings.append("percent_mismatch")
    if any(
        key(x) and key(y) and _has(a, key(x)) and not _has(b, key(y)) for x, y in terms
    ):
        warnings.append("term_review")
    return warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    print(normalize(parser.parse_args().text))


if __name__ == "__main__":
    main()
