"""Optional read-only Fluent review; not a Fluent runtime or translation validator."""

import argparse
from collections import Counter
from pathlib import Path

from pb_integrity import rtl_issues
from persianbridge import numbers

LIMIT = 5_000_000


def read_catalog(path):
    from fluent.syntax import FluentParser, ast

    if not path.is_file():
        raise ValueError("Expected a regular file")
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Catalog exceeds size limit")
    resource = FluentParser(with_spans=False).parse(raw.decode("utf-8-sig"))
    patterns = {}
    seen = set()
    for item in resource.body:
        if isinstance(item, ast.Junk):
            raise ValueError("Invalid Fluent syntax")  # noqa: TRY004
        if not isinstance(item, (ast.Message, ast.Term)):
            continue
        name = ("-" if isinstance(item, ast.Term) else "") + item.id.name
        if name in seen:
            raise ValueError("Duplicate Fluent ID")
        seen.add(name)
        fields = [(name, item.value)] if item.value is not None else []
        fields += [(name + "." + a.id.name, a.value) for a in item.attributes]
        for key, pattern in fields:
            if key in patterns:
                raise ValueError("Duplicate Fluent attribute")
            patterns[key] = pattern
    if not patterns:
        raise ValueError("No eligible Fluent patterns")
    return patterns


def plain_text(pattern):
    """Only fully literal patterns; skip all placeables, including selectors."""
    from fluent.syntax import ast

    if all(isinstance(x, ast.TextElement) for x in pattern.elements):
        return "".join(x.value for x in pattern.elements)
    return None


def variable_names(pattern):
    """Collect names, not multiplicities: locale grammar may repeat variables."""

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "VariableReference":
                yield node["id"]["name"]
            for value in node.values():
                yield from walk(value)
        elif isinstance(node, list):
            for value in node:
                yield from walk(value)

    return set(walk(pattern.to_json()))


def scan(source, target):
    counts = Counter()
    findings = []
    for key in sorted(source.keys() | target.keys()):
        if key not in source:
            findings.append((key, "extra_pattern"))
            continue
        if key not in target:
            findings.append((key, "missing_pattern"))
            continue
        counts["paired"] += 1
        if variable_names(source[key]) != variable_names(target[key]):
            findings.append((key, "variable_set_review"))
        a, b = plain_text(source[key]), plain_text(target[key])
        if a is None or b is None:
            counts["complex_skipped"] += 1
            continue
        counts["literal_pairs"] += 1
        if numbers(a) != numbers(b):
            findings.append((key, "number_review"))
        findings.extend((key, code) for code in rtl_issues(b))
    return counts, findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument(
        "--show-ids", action="store_true", help="Print public catalogue IDs, not text."
    )
    args = parser.parse_args(argv)
    try:
        counts, findings = scan(read_catalog(args.source), read_catalog(args.target))
    except ImportError:
        print("Install PersianBridge with the [fluent] extra to read Fluent files.")
        return 2
    except (OSError, ValueError, RecursionError):
        print("Unable to read Fluent catalogues: check paths, syntax and size.")
        return 2
    print(
        f"Paired patterns: {counts['paired']}; "
        f"literal pairs: {counts['literal_pairs']}; "
        f"complex pairs skipped for text checks: {counts['complex_skipped']}"
    )
    totals = Counter(code for _, code in findings)
    print(f"Review prompts: {len(findings)}")
    for code in sorted(totals):
        print(f"{code}: {totals[code]}")
    if args.show_ids:
        for key, code in findings[:100]:
            print(f"{key}: {code}")
        if len(findings) > 100:
            print("Only first 100 prompts listed.")
    # A prompt is not a confirmed defect. Never fail CI on heuristic prompts.
    # Native Fluent validation remains the authority.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
