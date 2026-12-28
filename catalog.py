"""Local structural checks for bilingual CSV, translated PO and paired JSON."""

import argparse
import json
import sys
from pathlib import Path

from audit_csv import pairs
from persianbridge import blank, placeholders_match


def _text(path):
    if not path.is_file() or path.stat().st_size > 5_000_000:
        raise ValueError("Expected a regular file up to 5 MB")
    return path.read_text(encoding="utf-8-sig")


def _unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate JSON key")
    return result


def _leaves(node, keys=()):
    if keys and isinstance(node, str):
        yield keys, node
    elif isinstance(node, dict) and node and len(keys) < 32:
        for name, child in node.items():
            yield from _leaves(child, (*keys, name))
    else:
        raise ValueError("Expected non-empty JSON objects with string leaves")


def _po(text):
    import polib

    if "msgid " not in text or "\n" not in text or "\x00" in text:
        raise ValueError("Expected a UTF-8 PO catalogue")
    # Give the parser a known path, never an input-controlled filename.
    import tempfile

    try:
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "input.po"
            file.write_bytes(text.encode("utf8"))
            entries = polib.pofile(str(file), encoding="utf-8")
    except (OSError, ValueError, IndexError, KeyError, AttributeError) as exc:
        raise ValueError("Cannot read PO") from exc
    for entry in entries:
        if entry.translated() and not entry.obsolete and not entry.msgid_plural:
            yield entry.msgid, entry.msgstr


def catalog_pairs(target, source=None):
    import io

    ext = target.suffix.lower()
    content = _text(target)
    if ext == ".json" and source is not None and source.suffix.lower() == ".json":
        left, right = [
            dict(_leaves(json.loads(t, object_pairs_hook=_unique)))
            for t in (_text(source), content)
        ]
        records = (
            (left.get(k), right.get(k)) for k in sorted(left.keys() | right.keys())
        )
    elif ext == ".csv" and source is None:
        records = pairs(io.StringIO(content, newline=""))
    elif ext == ".po" and source is None:
        records = _po(content)
    else:
        raise ValueError("Use one PO or CSV, or two JSON files")
    count = 0
    for count, (a, b) in enumerate(records, 1):
        if count > 50000 or max(len(a or ""), len(b or "")) > 20000:
            raise ValueError("Catalogue limits exceeded")
        yield a, b
    if not count:
        raise ValueError("No supported rows")


def run(target, source=None):
    findings = []
    for index, (a, b) in enumerate(catalog_pairs(target, source), 1):
        if a is None:
            code = "extra_key"
        elif b is None:
            code = "missing_key"
        elif blank(b) and not blank(a):
            code = "empty_target"
        elif blank(a) and not blank(b):
            code = "empty_source"
        elif not placeholders_match(a, b):
            code = "placeholder_mismatch"
        else:
            continue
        findings.append((index, code))
    for row, code in findings[:100]:
        print(f"row {row}: {code}")
    print(f"Checked {index} pairs. Flagged {len(findings)}. Showing up to 100.")
    return int(bool(findings))


def main():
    import csv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--source", type=Path, help="Reference JSON file")
    parser.add_argument("--workspace", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.workspace:
            root = args.workspace.resolve(strict=True)
            for file in (args.source, args.target):
                if file is not None and not file.resolve(strict=True).is_relative_to(
                    root
                ):
                    raise ValueError("Outside workspace")
        return run(args.target, args.source)
    except ImportError:
        print("Install the po extra to check PO files.", file=sys.stderr)
    except (ValueError, OSError, RuntimeError, csv.Error):
        print(
            "Invalid, empty or unsupported input. Check file format and limits.",
            file=sys.stderr,
        )
    return 2


if __name__ == "__main__":
    sys.exit(main())
