"""Reproduce the 29 December Persian catalogue audit from pinned public files."""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import catalog

SOURCES = ROOT / "data/audit-sources.json"
RESULTS = ROOT / "data/audit-results.json"

# Classify a possible dialect difference. Never change the input to the checker.
NUMBER = re.compile(r"(%(?:[1-9][0-9]*\$)?)'?I(?=[0-9.+#-]*[dif])")


def snapshot(item, directory, download):
    name = item["name"]
    if not re.fullmatch(r"[a-z0-9_.-]+", name):
        raise ValueError("Invalid local filename")
    path = directory / (name + ".po")
    if not path.exists() and download:
        url = "https://raw.githubusercontent.com/{repo}/{ref}/{path}".format(**item)
        with urlopen(url, timeout=40) as response:
            data = response.read(5_000_001)
        if len(data) > 5_000_000 or hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"Download verification failed for {name}")
        with path.open("xb") as f:
            f.write(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Snapshot mismatch for {name}")
    return path


def inspect(path):
    findings, counts, checked = catalog._scan(path, None)
    alerts = {i: issue[1] for i, issue in findings}
    groups = Counter()
    for i, (a, b) in enumerate(catalog.catalog_pairs(path), 1):
        if i not in alerts:
            continue
        if alerts[i] != "placeholder_mismatch":
            groups[alerts[i]] += 1
        elif NUMBER.search(b) and catalog.placeholders_match(a, NUMBER.sub(r"\1", b)):
            groups["numeric_format"] += 1
        elif "%B" in a and "%d" in a and ("%a" in a or "%A" in a):
            groups["date_format"] += 1
        else:
            groups["other_field"] += 1
    assert sum(groups.values()) == len(findings)
    return {
        "name": path.stem,
        "checked": checked,
        "warnings": len(findings),
        "categories": dict(sorted(groups.items())),
        "po_counts": dict(sorted(counts.items())),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, help="Directory of files named <name>.po")
    p.add_argument(
        "--download",
        action="store_true",
        help="Fetch missing pinned snapshots from GitHub",
    )
    p.add_argument(
        "--verify", action="store_true", help="Compare with published results"
    )
    args = p.parse_args()
    if args.download:
        args.directory.mkdir(exist_ok=True, parents=True)
    items = json.loads(SOURCES.read_text())
    rows = [inspect(snapshot(item, args.directory, args.download)) for item in items]
    if args.verify:
        if rows != json.loads(RESULTS.read_text()):
            raise SystemExit(
                "Results changed. Inspect the differences before publishing."
            )
        print(
            f"Verified {len(rows)} catalogues and {sum(r['checked'] for r in rows)} pairs."
        )
    else:
        print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
