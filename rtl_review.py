"""Rebuild the aggregate-only review from local, hash-matched .po files."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import catalog
from pb_integrity import brace_issue, integer_signature, rtl_issues

ROOT = Path(__file__).resolve().parent


def classify(repo, locale, key, a, b, kind):
    left = integer_signature(a)
    right = integer_signature(b)
    if kind == "rtl":
        if "direction_override" in rtl_issues(b):
            return "override"
        return "pairing"
    if kind == "brace_plural_review":
        return "plural"
    if kind == "int_review" and tuple(x.replace("i", "d") for x in left) == tuple(
        x.replace("i", "d") for x in right
    ):
        return "notation"
    if (
        locale == "ar"
        and repo == "GNOME/gnome-applets"
        and left == ("%d", "%d")
        and right == ("%d",)
        and "%d%%" in b
    ):
        return "battery"
    if len(left) > 1 and not right:
        if repo == "GNOME/gnome-calendar" and locale == "ar":
            return "interval"
        return "multi"
    if left == ("%u",) and right == ("%1$u",):
        return "notation"
    if not left and right and key[2] and integer_signature(key[2]):
        return "alternate"
    if len(left) == 1 and not right and key[-1] in (0, 1, 2) and b.strip():
        return "plural"
    return "manual"


def review_file(path, entry):
    modes = []
    counts = Counter()
    rows = []
    for n, (key, a, b) in enumerate(
        catalog._records(path, gnu_digits=True, modes=modes), 1
    ):
        kinds = []
        if rtl_issues(b):
            kinds.append("rtl")
        if [f for f in modes if f.endswith("-format")] == [
            "c-format"
        ] and integer_signature(a) != integer_signature(b):
            kinds.append("int_plural_review" if key[-1] is not None else "int_review")
        if "python-brace-format" in modes and brace_issue(a, b):
            kinds.append(
                "brace_plural_review" if key[-1] is not None else "brace_review"
            )
        for kind in kinds:
            counts[kind] += 1
            repo, lang = entry["repository"], entry["locale"]
            rows.append(
                [repo, lang, n, kind, key[-1], classify(repo, lang, key, a, b, kind)]
            )
    if n != int(entry["pairs"]) or any(
        counts[k] != int(entry[k])
        for k in (
            "rtl",
            "int_review",
            "int_plural_review",
            "brace_review",
            "brace_plural_review",
        )
    ):
        raise ValueError("Counts changed")
    return rows


def build(folder, dest):
    paths = {
        hashlib.sha256(p.read_bytes()).hexdigest(): p
        for p in folder.glob("*.po")
        if p.stat().st_size <= 5000000
    }
    results = []
    with (ROOT / "docs/rtl-results.csv").open(encoding="utf8") as stream:
        for entry in csv.DictReader(stream):
            path = paths.get(entry["sha256"])
            if path is None:
                raise ValueError(
                    "Snapshot missing or changed: "
                    + entry["repository"]
                    + " "
                    + entry["locale"]
                )
            results.extend(review_file(path, entry))
    if len(results) != 825:
        raise ValueError("Unexpected total")
    with dest.open("x", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            ["repo", "locale", "pair", "check", "plural_index", "assessment"]
        )
        writer.writerows(results)
    print(Counter(r[-1] for r in results))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
