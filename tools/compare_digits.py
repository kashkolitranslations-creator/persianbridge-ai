"""Check the optional GNU integer mode against the same pinned PO snapshots."""

import argparse
import json
from collections import Counter
from pathlib import Path

from audit_catalogues import RESULTS, SOURCES, snapshot

import catalog


def compare(path):
    old, _, count = catalog._scan(path, None)
    current, counts, checked = catalog._scan(path, None, gnu_digits=True)
    if count != checked:
        raise ValueError("Pair counts changed")
    before = {i for i, _ in old}
    after = {i for i, _ in current}
    return Counter(
        pairs=count,
        default=len(before),
        evaluated=counts["gnu_digit_pairs"],
        cleared=len(before - after),
        added=len(after - before),
        remaining=len(after),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    totals = Counter()
    baseline = {r["name"]: r for r in json.loads(RESULTS.read_text(encoding="utf8"))}
    for s in json.loads(SOURCES.read_text(encoding="utf8")):
        name = s["name"]
        row = compare(snapshot(s, args.directory, False))
        if (row["pairs"], row["default"]) != (
            baseline[name]["checked"],
            baseline[name]["warnings"],
        ):
            raise ValueError("Default scan changed")
        totals.update(row)
        if row["evaluated"]:
            print(name, dict(row))
    print("Combined", dict(totals))
    if totals != Counter(
        pairs=12161, default=185, evaluated=260, cleared=161, added=4, remaining=28
    ):
        raise SystemExit("Inspect the new results before updating the audit.")


if __name__ == "__main__":
    main()
