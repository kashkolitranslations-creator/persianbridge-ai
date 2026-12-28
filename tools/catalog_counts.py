"""Emit the exact snapshot counts used by the dashboard."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from catalog import catalog_pairs
from persianbridge import placeholders_match


def main():
    total = Counter()
    for item in json.loads((ROOT / "tools/catalogues.json").read_text()):
        path = Path(sys.argv[1]) / (item["name"] + ".po")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Snapshot mismatch")
        counts = Counter()
        rows = list(catalog_pairs(path, counts=counts))
        counts["pairs"] = len(rows)
        counts["findings"] = sum(not placeholders_match(a, b) or not b for a, b in rows)
        print(item["name"], dict(counts))
        total.update(counts)
    print("Total", dict(total))


if __name__ == "__main__":
    main()
