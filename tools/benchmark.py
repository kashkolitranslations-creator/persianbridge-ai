"""Compare Git-pinned public PO snapshots locally. No automatic downloads."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from catalog import catalog_pairs
from test_matrix import cases


def main():
    folder = Path(sys.argv[1])
    baseline = Path(sys.argv[2]).resolve()
    expected = "787f4438e5e3459f9e21dd0d80431ce759178cdba3002771816d57bccac56597"
    if hashlib.sha256(baseline.read_bytes()).hexdigest() != expected:
        raise ValueError("Use the unmodified fc69d8ca browser baseline")
    datasets = {}
    for item in json.loads((ROOT / "tools/catalogues.json").read_text()):
        path = folder / (item["name"] + ".po")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Unexpected snapshot for " + item["name"])
        datasets[item["name"]] = list(catalog_pairs(path, singular_only=True))
    subprocess.run(
        ["node", str(ROOT / "tools/compare.cjs"), str(baseline)],
        input=json.dumps({"sets": datasets, "cases": list(cases())}).encode("utf8"),
        check=True,
    )


if __name__ == "__main__":
    main()
