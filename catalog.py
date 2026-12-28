"""Local structural checks for bilingual CSV, translated PO and paired JSON."""

import argparse
import json
import re
import sys
from collections import Counter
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


def _po(text, counts, singular_only):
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
    expected = re.search(
        r"(?:^|;)\s*nplurals\s*=\s*([1-9]|10)\s*(?:;|$)",
        entries.metadata.get("Plural-Forms", ""),
    )
    for entry in entries:
        if entry.obsolete:
            counts["obsolete"] += 1
            continue
        if "fuzzy" in entry.flags:
            counts["fuzzy"] += 1
            continue
        if not entry.msgid_plural:
            if entry.translated():
                yield entry.msgid, entry.msgstr
            else:
                counts["untranslated"] += 1
            continue
        if singular_only:
            continue
        forms = entry.msgstr_plural
        if not any(v.strip() for v in forms.values()):
            counts["untranslated"] += 1
            continue
        if not expected:
            raise ValueError("Missing or unsupported plural count")
        indices = range(int(expected.group(1)))
        if any(i not in indices for i in forms):
            raise ValueError("Unexpected plural index")
        counts["plural_entries"] += 1
        for i in indices:
            # Compare common English source conventions without executing PO formulas.
            yield entry.msgid if i == 0 else entry.msgid_plural, forms.get(i, "")


def catalog_pairs(target, source=None, *, singular_only=False, counts=None):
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
        records = _po(
            content, counts if counts is not None else Counter(), singular_only
        )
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
    counts = Counter()
    findings = []
    for index, (a, b) in enumerate(catalog_pairs(target, source, counts=counts), 1):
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
    if target.suffix.lower() == ".po":
        print(
            f"Plural entries checked: {counts['plural_entries']}. "
            f"Skipped entries: {counts['fuzzy']} fuzzy, {counts['untranslated']} untranslated, {counts['obsolete']} obsolete."
        )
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
