"""Audit UTF-8 CSV files containing source and target columns."""
import argparse
import csv
from pathlib import Path
from persianbridge import check_translation

def audit(input_path, output_path):
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError("Input and output must differ")
    with open(input_path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not {"source", "target"}.issubset(reader.fieldnames or []):
            raise ValueError("Required columns: source,target")
        rows = []
        for index, row in enumerate(reader, 1):
            if row["source"] is None or row["target"] is None:
                raise ValueError(f"Malformed row {index}")
            warnings = check_translation(row["source"], row["target"])
            rows.append({"row": index, "warnings": ";".join(warnings)})
    with open(output_path, "w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=["row", "warnings"])
        writer.writeheader()
        writer.writerows(rows)
    return sum(bool(row["warnings"]) for row in rows)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()
    print(f"Flagged rows: {audit(args.input, args.output)}")
