"""Search the illustrative English-Persian glossary locally."""

import argparse
import csv
from pathlib import Path

from persianbridge import normalize


def search(query, domain=None, path=None):
    query = normalize(query).casefold()
    if not query:
        return []
    if path is None:
        import bridge_data

        path = Path(bridge_data.__file__).with_name("glossary.csv")
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if not {"english", "persian", "domain"} <= set(reader.fieldnames or []) or len(
            reader.fieldnames
        ) != len(set(reader.fieldnames)):
            raise ValueError("Expected unique headers including english,persian,domain")
        rows = list(reader)
        if any(
            None in row
            or not all(
                (row.get(field) or "").strip()
                for field in ("english", "persian", "domain")
            )
            for row in rows
        ):
            raise ValueError("Invalid glossary record")
        return [
            row
            for row in rows
            if (not domain or row["domain"].casefold() == domain.strip().casefold())
            and any(
                query in normalize(row[key]).casefold()
                for key in ("english", "persian")
            )
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--domain")
    parser.add_argument("--path")
    args = parser.parse_args()
    for row in search(args.query, args.domain, args.path):
        print(
            f"{row['english']} | {row['persian']} | {row['domain']} | {row.get('review') or 'unknown'}"
        )


if __name__ == "__main__":
    main()
