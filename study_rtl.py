"""Scan local plain PO snapshots. Do not execute catalogue content."""

import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import catalog
from pb_integrity import brace_issue, integer_signature, rtl_issues


def scan(p):
    modes = []
    c = Counter()
    for key, a, b in catalog._records(p, counts=c, gnu_digits=True, modes=modes):
        c["pairs"] += 1
        if rtl_issues(b):
            c["rtl"] += 1
        if [f for f in modes if f.endswith("-format")] == ["c-format"]:
            c["c_checked"] += 1
            if integer_signature(a) != integer_signature(b):
                c["int_plural_review" if key[-1] is not None else "int_review"] += 1
        if "python-brace-format" in modes:
            c["brace_checked"] += 1
            if brace_issue(a, b):
                c["brace_plural_review" if key[-1] is not None else "brace_review"] += 1
        if not catalog.placeholders_match(a, b):
            c["generic"] += 1
    return c


def main():
    root = Path(sys.argv[1])
    keys = [
        "pairs",
        "c_checked",
        "int_review",
        "int_plural_review",
        "brace_checked",
        "brace_review",
        "brace_plural_review",
        "rtl",
        "generic",
        "fuzzy",
        "untranslated",
        "obsolete",
    ]
    seen = set()
    counts = Counter()
    with open(sys.argv[2], "x", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["repository", "locale", "url", "sha256", *keys])
        for path in sorted(root.glob("*.po")):
            raw = path.read_bytes()
            url = path.with_suffix(".url").read_text().strip()
            parsed = urlparse(url)
            if (
                parsed.scheme != "https"
                or parsed.netloc != "raw.githubusercontent.com"
                or not re.fullmatch(
                    r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+", parsed.path
                )
            ):
                raise ValueError("Invalid source URL")
            repo = "/".join(parsed.path.split("/")[1:3])
            if not re.match(r"[a-zA-Z0-9]", repo):
                raise ValueError("Invalid repository")
            header = re.search(
                r'^"Language: ([^\\]+)', raw.decode("utf8"), re.MULTILINE
            )
            if not header:
                continue
            lang = {"fa_IR": "fa", "Farsi/Persian": "fa"}.get(header[1], header[1])
            if lang not in ("fa", "ar", "ur"):
                continue
            h = hashlib.sha256(raw).hexdigest()
            if h in seen:
                continue
            try:
                c = scan(path)
            except (ValueError, RuntimeError, OSError) as ex:
                print(path.stem, type(ex).__name__, "skipped")
                continue
            seen.add(h)
            counts.update(c)
            w.writerow([repo, lang, url, h, *[c[k] for k in keys]])
    print(len(seen), counts)


if __name__ == "__main__":
    main()
