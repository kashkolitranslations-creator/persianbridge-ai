"""Static review hints. Never evaluate a translation or dereference its fields."""

import re
from collections import Counter
from string import Formatter

from persianbridge import key, numbers


def brace_signature(text):
    fields = Counter()
    auto = 0
    explicit = False

    def walk(s, depth):
        nonlocal auto, explicit
        for _, field, spec, conversion in Formatter().parse(s):
            if field is None:
                continue
            if depth > 1 or conversion not in (None, "a", "r", "s"):
                raise ValueError("Unsupported field")
            base = re.split(r"[.\[]", field, 1)[0]
            if not base:
                field = str(auto) + field
                auto += 1
            elif base.isdecimal():
                explicit = True
            fields[field, conversion, spec] += 1
            if spec:
                walk(spec, depth + 1)

    walk(text, 0)
    if explicit and auto:
        raise ValueError("Mixed numbering")
    return frozenset(fields.items())


def brace_issue(a, b):
    try:
        left = brace_signature(a)
    except ValueError:
        return "source_format_review"
    try:
        right = brace_signature(b)
    except ValueError:
        return "target_format_review"
    return "python_field_mismatch" if left != right else None


# GNU decimal integer subset. Keep length, argument order and signedness.
INT = re.compile(
    r"%%|%(?:[1-9][0-9]*\$)?[-+ #0'I]*[0-9]*(?:\.[0-9]+)?(?:hh|ll|[hljzt])?[diu]"
)


def integer_signature(s):
    tokens = [t for t in INT.findall(s) if t != "%%"]
    normal = [re.sub("['I]", "", t) for t in tokens]
    if all(re.match(r"%[1-9][0-9]*\$", t) for t in normal):
        return tuple(sorted(normal))
    return tuple(normal)


def rtl_issues(text):
    stack = []
    issues = set()
    for ch in text:
        if ch in "\u202d\u202e":
            issues.add("direction_override")
        if ch in "\u2066\u2067\u2068":
            stack.append("\u2069")
        elif ch in "\u202a\u202b\u202d\u202e":
            stack.append("\u202c")
        elif ch in "\u2069\u202c":
            if not stack or stack.pop() != ch:
                issues.add("direction_pair_review")
        elif ch in "\n\r\u2029" and stack:
            issues.add("direction_pair_review")
            stack.clear()
    if stack:
        issues.add("direction_pair_review")
    return sorted(issues)


def persian_hints(a, b):
    if re.search(r"\b(?:not|never|cannot)\b", a, re.IGNORECASE) and not re.search(
        r"(?<!\w)(?:نیست|نباید|ندارد|ممنوع|غیرمجاز|نمی|نه|نخواهد|نشده)", b
    ):
        yield "negation_review"
    for en, fa in [("fee", "هزینه"), ("deposit", "ودیعه")]:

        def amount(label, s):
            m = re.search(
                r"(?<!\w)" + label + r"\s*[:：]?\s*£\s*([0-9۰-۹٠-٩]+)(?![\d.,٫٬])",
                s,
                re.IGNORECASE,
            )
            return numbers(m[1]) if m else None

        x, y = amount(en, a), amount(fa, b)
        if x and y and x != y:
            yield "amount_role_review"
            break


_STATUS_SUBJECTS = {
    "payment": r"پرداخت",
    "upload": r"(?:بارگذاری|آپلود)",
    "download": r"(?:بارگیری|دانلود)",
    "registration": r"ثبت[ ]?نام",
}
_STATUS_OPPOSITES = {
    "failed": r"(?:موفق (?:بود|شد)|با موفقیت انجام شد)",
    "succeeded": r"(?:ناموفق (?:بود|شد)|با شکست مواجه شد)",
}
_ACTIONS = {
    "submit": "ارسال",
    "send": "ارسال",
    "save": "ذخیره",
    "delete": "حذف",
}


def polarity_issue(source, target):
    """Prompt only for explicit opposite status/imperative templates.

    Full-string matching intentionally abstains on other wordings, conditions,
    and languages. This is not a semantic similarity or translation score.
    """
    a = key(source).rstrip(".!?")
    b = key(target).replace("\u200c", " ").rstrip(".!?؟")
    status = re.fullmatch(
        r"(payment|upload|download|registration) (failed|succeeded)", a
    )
    if status:
        subject, state = status.groups()
        if re.fullmatch(_STATUS_SUBJECTS[subject] + " " + _STATUS_OPPOSITES[state], b):
            return "semantic_polarity_review"
    action = re.fullmatch(
        r"(?:do not|don't) (submit|send|save|delete)( before approval)?", a
    )
    if action:
        verb, condition = action.groups()
        prefix = r"(?:پیش|قبل) از (?:تأیید|تایید) " if condition else ""
        if re.fullmatch(prefix + _ACTIONS[verb] + " کنید", b):
            return "semantic_polarity_review"
    return None
