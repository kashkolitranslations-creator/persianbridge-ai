"""Offline regression benchmark for the pinned public Tarahi catalogues."""

import argparse
import hashlib
import platform
import statistics
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

from pb_fluent import read_catalog, scan

EXPECTED = [
    ("autoconnect-needs-a-2d-shape", "number_review"),
    ("open-2-prong", "number_review"),
    ("ss-section-1d-endpoints", "number_review"),
]
CASES = [
    ("rotate-left-90", "۹۰", "۸۰", "number_review"),
    ("rotate-left-90", "۹۰", "90", None),
    ("action-deferred", "$what", "$other", "variable_set_review"),
    ("rotate-right-90", "۹۰", "\u202e۹۰\u202c", "direction_override"),
]


def benchmark(source, target):
    for path in (source, target):
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    timings = []
    for _ in range(5):
        start = time.perf_counter()
        counts, issues = scan(read_catalog(source), read_catalog(target))
        timings.append(round((time.perf_counter() - start) * 1000, 2))
        if issues != EXPECTED or counts != {
            "paired": 1252,
            "literal_pairs": 1076,
            "complex_skipped": 176,
        }:
            raise ValueError(
                "Unexpected baseline. Check pinned revisions and inspect prompts."
            )
    print(dict(counts), issues)
    print("Read, parse and compare (ms)", timings, "median", statistics.median(timings))
    original = target.read_text(encoding="utf-8").splitlines(keepends=True)
    english = read_catalog(source)
    with tempfile.TemporaryDirectory() as directory:
        copy = Path(directory) / "case.ftl"
        for key, old, new, code in CASES:
            lines = original.copy()
            (index,) = [
                i for i, line in enumerate(lines) if line.startswith(key + " = ")
            ]
            if lines[index].count(old) != 1:
                raise ValueError("Unexpected mutation input")
            lines[index] = lines[index].replace(old, new)
            copy.write_text("".join(lines), encoding="utf-8")
            actual_counts, actual = scan(english, read_catalog(copy))
            expected = EXPECTED + ([(key, code)] if code else [])
            if actual_counts != counts or actual != sorted(expected):
                raise ValueError(f"Unexpected result for {key} ({code})")
            print("PASS", key, code or "equivalent digits")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("english", type=Path)
    parser.add_argument("persian", type=Path, nargs="+")
    args = parser.parse_args()
    print(
        platform.platform(),
        platform.python_version(),
        "fluent.syntax",
        version("fluent.syntax"),
    )
    for catalogue in args.persian:
        benchmark(args.english, catalogue)
