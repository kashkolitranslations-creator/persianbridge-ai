"""Local structural checks for bilingual CSV, translated PO and paired JSON."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from audit_csv import pairs
from pb_integrity import brace_issue, integer_signature, rtl_issues
from persianbridge import blank, placeholder_signature, placeholders_match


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


# Recognise only the integer forms exercised with the fa_IR locale.
# Consume %% as a unit so a literal %%Id cannot turn into an argument.
_GNU_INTEGER = re.compile(
    r"%%|(%(?:[1-9][0-9]*\$)?)(?:'I?|I'?)([0-9]*(?:\.[0-9]+)?[di])"
)


def _gnu_integer_fields(value):
    return _GNU_INTEGER.sub(lambda m: m[1] + m[2] if m[1] else m[0], value)


# Only apply these grammars to explicitly flagged PO entries. Keep literal
# percent pairs together and preserve anonymous argument order.
_C_PERCENT = re.compile(
    r"%%|%(?:[1-9][0-9]*\$)?[-+ #0'I]*"
    r"(?:[1-9][0-9]*|\*(?:[1-9][0-9]*\$)?)?"
    r"(?:\.(?:[0-9]*|\*(?:[1-9][0-9]*\$)?))?"
    r"(?:hh|ll|[hljztL])?[diouxXfFeEgGaAcspn]"
)
_PY_PERCENT = re.compile(
    r"%%|%(?:\([^()]+\))?[-+ #0]*(?:[1-9][0-9]*|\*)?"
    r"(?:\.(?:[0-9]*|\*))?[hlL]?[diouxXeEfFgGcrsa]"
)


def _percent_signature(text, pattern, gnu_digits):
    fields = [token for token in pattern.findall(text) if token != "%%"]
    if gnu_digits and pattern is _C_PERCENT:
        fields = [
            re.sub("['I]", "", f)
            if f[-1] in "diu"
            else f.replace("I", "")
            if f[-1] in "ogf"
            else f
            for f in fields
        ]
    if all(re.match(r"%(?:[1-9][0-9]*\$|\()", token) for token in fields):
        fields.sort()
    return fields


def _percent_changed(a, b, modes, gnu_digits):
    formats = [m for m in modes if m.endswith("-format")]
    if formats == ["c-format"]:
        pattern = _C_PERCENT
    elif formats == ["python-format"]:
        pattern = _PY_PERCENT
    else:
        return False
    return _percent_signature(a, pattern, gnu_digits) != _percent_signature(
        b, pattern, gnu_digits
    )


def _po(text, counts, singular_only, gnu_digits, modes=None):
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

        def fields(key, left, right, flags=entry.flags):
            if modes is not None:
                modes[:] = flags
            if gnu_digits and [f for f in flags if f.endswith("-format")] == [
                "c-format"
            ]:
                pair = _gnu_integer_fields(left), _gnu_integer_fields(right)
                if pair != (left, right):
                    counts["gnu_digit_pairs"] += 1
                return key, *pair
            return key, left, right

        if not entry.msgid_plural:
            if entry.translated():
                yield fields(
                    (entry.msgctxt, entry.msgid, None, None),
                    entry.msgid,
                    entry.msgstr,
                )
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
            yield fields(
                (entry.msgctxt, entry.msgid, entry.msgid_plural, i),
                entry.msgid if i == 0 else entry.msgid_plural,
                forms.get(i, ""),
            )


def _records(
    target,
    source=None,
    *,
    singular_only=False,
    counts=None,
    gnu_digits=False,
    modes=None,
):
    import io

    ext = target.suffix.lower()
    if gnu_digits and ext != ".po":
        raise ValueError("GNU digit mode requires PO")
    content = _text(target)
    if ext == ".json" and source is not None and source.suffix.lower() == ".json":
        left, right = [
            dict(_leaves(json.loads(t, object_pairs_hook=_unique)))
            for t in (_text(source), content)
        ]
        records = (
            (k, left.get(k), right.get(k)) for k in sorted(left.keys() | right.keys())
        )
    elif ext == ".csv" and source is None:
        records = ((a, a, b) for a, b in pairs(io.StringIO(content, newline="")))
    elif ext == ".po" and source is None:
        records = _po(
            content,
            counts if counts is not None else Counter(),
            singular_only,
            gnu_digits,
            modes,
        )
    else:
        raise ValueError("Use one PO or CSV, or two JSON files")
    count = 0
    for count, (key, a, b) in enumerate(records, 1):
        if count > 50000 or max(len(a or ""), len(b or "")) > 20000:
            raise ValueError("Catalogue limits exceeded")
        yield key, a, b
    if not count:
        raise ValueError("No supported rows")


def catalog_pairs(target, source=None, *, singular_only=False, counts=None):
    for _, a, b in _records(target, source, singular_only=singular_only, counts=counts):
        yield a, b


def _scan(target, source, *, gnu_digits=False, python_brace=False, rtl=False):
    counts = Counter()
    modes = []
    findings = []
    for index, (key, a, b) in enumerate(
        _records(target, source, counts=counts, gnu_digits=gnu_digits, modes=modes), 1
    ):
        if a is None:
            code = "extra_key"
        elif b is None:
            code = "missing_key"
        elif blank(b) and not blank(a):
            code = "empty_target"
        elif blank(a) and not blank(b):
            code = "empty_source"
        elif python_brace or "python-brace-format" in modes:
            code = brace_issue(a, b)
            if not code and rtl:
                code = next(iter(rtl_issues(b)), None)
            if not code:
                continue
        elif (
            gnu_digits
            and [f for f in modes if f.endswith("-format")] == ["c-format"]
            and integer_signature(a) != integer_signature(b)
        ):
            code = "integer_field_review"
            if (
                integer_signature(a) == ("%d", "%d")
                and integer_signature(b) == ("%d",)
                and "%d%%" in a
                and "%d%%" in b
                and a.find("%d") < a.find("%d%%")
            ):
                code = "percentage_argument_review"
        elif rtl and rtl_issues(b):
            code = rtl_issues(b)[0]
        elif not placeholders_match(a, b):
            code = "placeholder_mismatch"
        elif _percent_changed(a, b, modes, gnu_digits):
            code = "percent_field_review"
        else:
            continue
        if (
            target.suffix.lower() == ".po"
            and key[-1] is not None
            and code in ("integer_field_review", "python_field_mismatch")
        ):
            code = "plural_field_review"
        # Compare stable identities, never line numbers. An altered mismatch at
        # the same key must be visible even if the total count stays constant.
        issue = (
            key,
            code,
            placeholder_signature(a or ""),
            placeholder_signature(b or ""),
            (a, b)
            if code
            not in (
                "placeholder_mismatch",
                "empty_target",
                "empty_source",
                "missing_key",
                "extra_key",
            )
            else None,
        )
        findings.append((index, issue))
    return findings, counts, index


def run(
    target,
    source=None,
    *,
    baseline=None,
    baseline_source=None,
    gnu_digits=False,
    python_brace=False,
    rtl=False,
):
    if baseline is None and baseline_source is not None:
        raise ValueError("Missing baseline")
    if baseline is not None:
        if target.suffix.lower() != baseline.suffix.lower() or (source is None) != (
            baseline_source is None
        ):
            raise ValueError("Incompatible snapshots")
        prior, _, _ = _scan(
            baseline,
            baseline_source,
            gnu_digits=gnu_digits,
            python_brace=python_brace,
            rtl=rtl,
        )
        remaining = Counter(issue for _, issue in prior)
    findings, counts, index = _scan(
        target, source, gnu_digits=gnu_digits, python_brace=python_brace, rtl=rtl
    )
    if baseline is None:
        for row, issue in findings[:100]:
            print(f"row {row}: {issue[1]}")
        status = bool(findings)
    else:
        new, existing = [], []
        for row, issue in findings:
            if remaining[issue]:
                remaining[issue] -= 1
                existing.append((row, issue[1]))
            else:
                new.append((row, issue[1]))
        for row, code in new[:100]:
            print(f"new row {row}: {code}")
        for row, code in existing[: max(0, 100 - len(new))]:
            print(f"existing row {row}: {code}")
        print(
            f"New: {len(new)}. Existing: {len(existing)}. No longer flagged: {sum(remaining.values())}."
        )
        status = bool(new)
    print(f"Checked {index} pairs. Flagged {len(findings)}. Showing up to 100.")
    if target.suffix.lower() == ".po":
        print(
            f"Plural entries checked: {counts['plural_entries']}. "
            f"Skipped entries: {counts['fuzzy']} fuzzy, {counts['untranslated']} untranslated, {counts['obsolete']} obsolete."
        )
    if gnu_digits:
        print(
            f"GNU digit formatting compared in {counts['gnu_digit_pairs']} current pairs."
        )
    return int(status)


def main(argv=None):
    import csv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--source", type=Path, help="Reference JSON file")
    parser.add_argument(
        "--baseline", type=Path, help="Previous target. Fail only for new findings."
    )
    parser.add_argument(
        "--baseline-source",
        type=Path,
        help="Previous reference JSON. Required with JSON baseline.",
    )
    parser.add_argument(
        "--gnu-digits",
        action="store_true",
        help="Allow supported local integer digit flags in c-format PO messages",
    )
    parser.add_argument("--workspace", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--python-brace", action="store_true")
    parser.add_argument("--rtl", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.workspace:
            root = args.workspace.resolve(strict=True)
            for file in (args.source, args.target, args.baseline, args.baseline_source):
                if file is not None and not file.resolve(strict=True).is_relative_to(
                    root
                ):
                    raise ValueError("Outside workspace")
        return run(
            args.target,
            args.source,
            gnu_digits=args.gnu_digits,
            python_brace=args.python_brace,
            rtl=args.rtl,
            baseline=args.baseline,
            baseline_source=args.baseline_source,
        )
    except ImportError:
        print("Install the po extra to check PO files.", file=sys.stderr)
    except (ValueError, OSError, RuntimeError, csv.Error):
        print(
            "Invalid, empty or unsupported input. Check file format and limits.",
            file=sys.stderr,
        )
    return 2


def hook(argv=None):
    """Check all paths in a pre-commit batch without printing filenames."""
    files = sys.argv[1:] if argv is None else argv
    if not files:
        print("Expected at least one translation file.", file=sys.stderr)
        return 2
    status = 0
    for number, path in enumerate(files, 1):
        print(f"File {number} of {len(files)}")
        status = max(status, main(["--workspace=.", "--", path]))
    return status


if __name__ == "__main__":
    sys.exit(main())
