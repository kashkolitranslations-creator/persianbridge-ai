"""Search the illustrative English-Persian glossary locally."""
import argparse
import csv
from pathlib import Path
from persianbridge import normalize

def search(query, domain=None, path=None):
    query = normalize(query).casefold()
    if not query:
        return []
    path = path or Path(__file__).with_name("glossary.csv")
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return [row for row in csv.DictReader(stream)
                if (not domain or row["domain"].casefold() == domain.casefold())
                and any(query in normalize(row[key]).casefold()
                        for key in ("english", "persian"))]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--domain")
    args = parser.parse_args()
    for row in search(args.query, args.domain):
        print(f'{row["english"]} | {row["persian"]} | {row["domain"]}')
