"""Offline Persian/English checks. Flags require human review."""

import argparse
import re
import unicodedata as ud
from collections import Counter
from datetime import date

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

    tokens = Counter(
        canonical(m[0]) for m in _AMOUNT.finditer(_DATE.sub(r"\1 \2 \3", _ascii(text)))
    )

    tokens.update(c for c in text if ud.name(c, "").startswith("VULGAR FRACTION"))
    return tokens


def date_status(value, calendar):
    """Validate one year-first date. Esfand 30 needs an external leap-year check."""
    if calendar not in ("gregorian", "solar_hijri"):
        raise ValueError("Specify gregorian or solar_hijri")
    match = re.fullmatch(r"(\d{4})([./-])(\d{1,2})\2(\d{1,2})", _ascii(value.strip()))
    if not match:
        return "invalid"
    year, month, day = map(int, match.group(1, 3, 4))
    if calendar == "gregorian":
        try:
            date(year, month, day)
        except ValueError:
            return "invalid"
    else:
        if (
            not year
            or not 1 <= month <= 12
            or not 1 <= day <= (31 if month <= 6 else 30)
        ):
            return "invalid"
        if month == 12 and day == 30:
            return "review"
    return "valid"


def _priced(text, percent=False):
    """Prefer direct attachment. Leave ambiguous or detached markers for review."""
    text = _ascii(text)
    pattern = re.compile("[%٪]") if percent else _CURRENCY
    spans = sorted(
        [
            (m.start(), m.end(), "marker", "%" if percent else _MONEY[m[0]])
            for m in pattern.finditer(text)
        ]
        + [
            (m.start(), m.end(), "number", next(iter(numbers(m[0]))))
            for m in _AMOUNT.finditer(text)
        ]
    )
    result = Counter()
    for i, (start, end, kind, value) in enumerate(spans):
        if kind != "marker":
            continue
        adjacent = []
        if i and spans[i - 1][2] == "number":
            adjacent.append((text[spans[i - 1][1] : start], spans[i - 1][3]))
        if i + 1 < len(spans) and spans[i + 1][2] == "number" and not percent:
            adjacent.append((text[end : spans[i + 1][0]], spans[i + 1][3]))
        choices = [v for gap, v in adjacent if not gap] or [
            v for gap, v in adjacent if not gap.strip()
        ]
        if len(choices) != 1:
            return None
        result[value, choices[0]] += 1
    return result


def _changed_binding(a, b, percent=False):
    left, right = _priced(a, percent), _priced(b, percent)
    return left is not None and right is not None and left != right


def key(text):
    return normalize(text).casefold()


def blank(text):
    return not any(ud.category(c)[0] in "LNPS" for c in text)


def _has(text, term):
    return bool(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text))


# Named / indexed fields may move. Unnumbered percent arguments may not.
_FIELD = re.compile(
    r"\$\{[A-Za-z_]\w*\}|\{\{[A-Za-z_]\w*\}\}|(?<!\{)\{(?:[A-Za-z_]\w*|[0-9]+)?\}(?!\})"
    r"|%%|%(?:\([A-Za-z_]\w*\)|[1-9][0-9]*\$)?[-+#]*[0-9]*(?:\.[0-9]+)?[sdif]",
    re.ASCII,
)


def placeholder_signature(text):
    """Hashable token counts plus ordered, anonymous percent arguments."""
    tokens = [x for x in _FIELD.findall(text) if x != "%%"]
    return frozenset(Counter(tokens).items()), tuple(
        x for x in tokens if x.startswith("%") and "(" not in x and "$" not in x
    )


def placeholders_match(a, b):
    return placeholder_signature(a) == placeholder_signature(b)


def check_translation(source, target, *, terms=()):
    """terms contains explicitly chosen source → target pairs."""
    a, b = key(source), key(target)
    warnings = []
    if not placeholders_match(source, target):
        warnings.append("placeholder_mismatch")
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

    if (
        money(a) != money(b)
        or money(a)
        and "number_mismatch" not in warnings
        and _changed_binding(a, b)
    ):
        warnings.append("currency_mismatch")
    if a.count("%") + a.count("٪") != b.count("%") + b.count("٪") or (
        ("%" in a or "٪" in a)
        and "number_mismatch" not in warnings
        and _changed_binding(a, b, True)
    ):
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
