"""Report segment classification on synthetic data. No text in output."""

import csv
from collections import Counter
from pathlib import Path

from persianbridge import check_translation

TERMS = (("book", "کتاب"), ("I go", "می‌روم"))


def run():
    counts = Counter()
    seen = set()
    with (
        Path(__file__)
        .with_name("examples")
        .joinpath("benchmark.csv")
        .open(encoding="utf8", newline="") as f
    ):
        for row in csv.DictReader(f, strict=True):
            name = row["case"]
            if name in seen or row["error"] not in ("0", "1"):
                raise ValueError("Bad label or duplicate ID")
            seen.add(name)
            expected = row["error"] == "1"
            flags = check_translation(row["source"], row["target"], terms=TERMS)
            outcome = ("T" if bool(flags) == expected else "F") + (
                "P" if flags else "N"
            )
            counts[outcome] += 1
            print(name, outcome, *flags)
    tp, fp, tn, fn = (counts[k] for k in ("TP", "FP", "TN", "FN"))
    print(f"{tp=} {fp=} {tn=} {fn=}")
    for label, n, d in [
        ("precision", tp, tp + fp),
        ("recall", tp, tp + fn),
        ("false positive rate", fp, fp + tn),
    ]:
        print(label, f"{n / d:.1%}" if d else "undefined")


if __name__ == "__main__":
    run()
