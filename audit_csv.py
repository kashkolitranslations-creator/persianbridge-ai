"""Audit UTF-8 CSV with source,target headers, writing a new report."""

import argparse
import csv
from pathlib import Path

from persianbridge import blank, check_translation, key


def pairs(stream):
    reader = csv.reader(stream, strict=True)
    header = next(reader, [])
    if len(set(header)) != len(header) or not {"source", "target"} <= set(header):
        raise ValueError("Expected unique headers including source,target")
    i, j = header.index("source"), header.index("target")
    for index, row in enumerate(reader, 1):
        if len(row) != len(header):
            raise ValueError(f"Malformed record {index}")
        yield row[i], row[j]


def findings(records, terms=()):
    by_target = {}
    by_source = {}
    terms = tuple(terms)
    for index, (source, target) in enumerate(records, 1):
        codes = check_translation(source, target, terms=terms)
        if not blank(source) and not blank(target):
            a, b = key(source), key(target)
            if by_target.setdefault(b, a) != a:
                codes.append("duplicate_target")
            if by_source.setdefault(a, b) != b:
                codes.append("inconsistent_target")
        yield index, ";".join(codes)


def report(records, output_path, terms=()):
    rows = list(findings(records, terms))
    with open(output_path, "x", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["row", "warnings"])
        writer.writerows(rows)
    return sum(bool(w) for _, w in rows)


def audit(input_path, output_path, terms=()):
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError("Input and output must differ")
    with open(input_path, encoding="utf-8-sig", newline="") as stream:
        return report(pairs(stream), output_path, terms)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--terms", help="UTF-8 source,target preferred terms CSV")
    args = parser.parse_args()
    try:
        terms = []
        if args.terms:
            with open(args.terms, encoding="utf-8-sig", newline="") as stream:
                terms = list(pairs(stream))
        print(f"Flagged rows: {audit(args.input, args.output, terms)}")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
