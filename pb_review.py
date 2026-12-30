"""Offline review of English source pairs. Findings are prompts for a human."""

import argparse
import csv
import json
import re
import sys
from importlib.resources import files
from pathlib import Path
from zipfile import BadZipFile

from audit_csv import findings, pairs
from documents import table, xliff_pairs
from pb_integrity import brace_issue, persian_hints, rtl_issues
from persianbridge import _has, blank, key, placeholders_match

LANGS = ("fa", "ar", "ur", "prs", "ps", "ckb")
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
REF = re.compile(r"(?<!\w)[A-Z]{2,8}[-/]\d+(?:[-/]\d+)*(?!\w)")
END = re.compile(r"(?<!\d)\.|\.(?!\d)|[!?؟۔]+")


def tmx(path, lang):
    from defusedxml.ElementTree import parse

    root = parse(path, forbid_dtd=True).getroot()
    if root.tag != "tmx" or len(root.findall("body")) != 1:
        raise ValueError("Expected plain TMX")
    for unit in root.find("body"):
        if unit.tag != "tu":
            raise ValueError("Unexpected TMX entry")
        data = {}
        for variant in unit.findall("tuv"):
            full = variant.get(LANG, "").lower()
            code = full.split("-")[0]
            if full == "fa-af":
                code = "prs"
            if code not in ("en", lang):
                continue
            seg = variant.findall("seg")
            if code in data or len(seg) != 1 or len(seg[0]):
                raise ValueError("Ambiguous language or inline TMX markup")
            data[code] = seg[0].text or ""
        if "en" not in data:
            raise ValueError("Missing English source")
        yield data["en"], data.get(lang, "")


def read(path, lang):
    if not path.is_file() or path.stat().st_size > 5_000_000:
        raise ValueError("Expected a file up to 5 MB")
    ext = path.suffix.lower()
    if ext == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            yield from pairs(f)
    elif ext == ".tmx":
        yield from tmx(path, lang)
    elif ext in (".xlf", ".xliff"):
        yield from xliff_pairs(path)
    elif ext in (".docx", ".xlsx"):
        rows = iter(table(path))
        if next(rows, None) != ("source", "target"):
            raise ValueError("Expected source,target")
        yield from rows
    else:
        raise ValueError("Unsupported file")


def refs(text):
    return sorted(
        "".join(str(int(c)) if c.isdecimal() else c for c in m)
        for m in REF.findall(text)
    )


def extra(a, b, names):
    if not placeholders_match(a, b):
        yield "placeholder_review"
    if refs(a) != refs(b):
        yield "reference_review"
    if blank(a) or blank(b):
        return
    if key(a) == key(b) and re.search("[a-zA-Z]{3}", a):
        yield "unchanged_text"
    if re.search("[a-zA-Z]{3}", a) and not re.search(
        r"[\u0620-\u063f\u0641-\u064a\u066e-\u06d3\u06d5\u06fa-\u06fc]", b
    ):
        yield "script_review"

    def count(s):
        return sum(bool(x.strip()) for x in END.split(s))

    if count(a) > count(b):
        yield "possible_omission"
    if any(_has(key(a), key(x)) and not _has(key(b), key(y)) for x, y in names):
        yield "name_review"


def review(rows, terms=(), names=(), *, lang="fa", python_brace=False):
    def checked():
        for i, (a, b) in enumerate(rows, 1):
            if i > 50000 or max(len(a), len(b)) > 20000:
                raise ValueError("Review limit exceeded")
            yield a, b

    data = list(checked())
    if not data:
        raise ValueError("No rows")
    alerts = []
    for i, codes in findings(data, terms):
        flags = list(filter(None, codes.split(";"))) + list(extra(*data[i - 1], names))
        a, b = data[i - 1]
        flags.extend(rtl_issues(b))
        if lang == "fa":
            flags.extend(persian_hints(a, b))
        if python_brace:
            flags = [
                f
                for f in flags
                if f not in ("placeholder_review", "placeholder_mismatch")
            ]
            issue = brace_issue(a, b)
            if issue:
                flags.append(issue)
        if flags:
            alerts.append({"row": i, "warnings": flags})
    return {"rows": len(data), "flagged": len(alerts), "alerts": alerts}


def mapping(path):
    if not path:
        return []
    if path.suffix.lower() != ".csv":
        raise ValueError("Use CSV")
    items = list(read(path, "fa"))
    if not items or any(blank(x) or blank(y) for x, y in items):
        raise ValueError("Invalid mapping")
    return items


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--lang", choices=LANGS, default="fa")
    p.add_argument("--terms", type=Path)
    p.add_argument("--names", type=Path)
    p.add_argument("--domain", choices=["healthcare", "legal"], action="append")
    p.add_argument("--python-brace", action="store_true")
    args = p.parse_args()
    try:
        terms = mapping(args.terms)
        if args.domain:
            if args.lang != "fa":
                p.error("Use custom --terms outside Persian")
            with (
                files("bridge_data").joinpath("glossary.csv").open(encoding="utf8") as f
            ):
                terms.extend(
                    (r["english"], r["persian"])
                    for r in csv.DictReader(f)
                    if r["domain"] in args.domain
                )
        result = review(
            read(args.file, args.lang),
            terms,
            mapping(args.names),
            lang=args.lang,
            python_brace=args.python_brace,
        )
    except (
        BadZipFile,
        OSError,
        ValueError,
        ImportError,
        csv.Error,
        SyntaxError,
    ) as exc:
        print(
            "Review failed ("
            + type(exc).__name__
            + "). Check format and review dependencies.",
            file=sys.stderr,
        )
        return 2
    print(json.dumps(result))
    return int(bool(result["flagged"]))


if __name__ == "__main__":
    sys.exit(main())
