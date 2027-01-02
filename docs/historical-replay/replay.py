"""Read-only retrospective case series. Requires pinned PersianBridge source.

Fetch inputs yourself from the four public upstream Git repositories (or supply
the verified files). No upstream code runs, no network calls, no copied
translations in the output. Hashes pin exact input and scanner bytes.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def flat(value, prefix=()):
    if isinstance(value, str):
        yield prefix, value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from flat(child, prefix + (key,))
    else:
        raise TypeError("Expected string or object")


def unique(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("Duplicate key")
    return out


def decode(data, fmt):
    if fmt == "json":
        return dict(flat(json.loads(data, object_pairs_hook=unique)))
    items = ET.fromstring(data).findall(".//{*}trans-unit")
    sources, targets = {}, {}
    for unit in items:
        key = (unit.attrib["id"],)
        a, b = unit.find("{*}source"), unit.find("{*}target")
        if a is None or b is None or len(a) or len(b):
            raise ValueError("Unsupported embedded XML")
        if key in sources:
            raise ValueError("Duplicate XLIFF ID")
        sources[key], targets[key] = a.text or "", b.text or ""
    return sources, targets


def read_inputs(project, folder, git_root):
    data = {}
    for tag, spec in project["files"].items():
        if folder is not None:
            value = (folder / spec["local"]).read_bytes()
        else:
            # Use an explicit revision/path from the pinned manifest.
            value = subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(git_root / project["id"]),
                    "show",
                    spec["revision"] + ":" + spec["path"],
                ]
            )
        if git_blob(value) != spec["blob"]:
            raise ValueError(f"Input blob changed: {project['id']} {tag}")
        data[tag] = decode(value, project["format"])
    if project["format"] == "xlf":
        a0, b0 = data["target_before"]
        a1, b1 = data["target_after"]
    else:
        a0, b0 = data["source_before"], data["target_before"]
        a1, b1 = data["source_after"], data["target_after"]
    if project["id"] == "open-webui":
        # en-US uses empty values for literal English keys; i18next declares
        # returnEmptyString:false. Restore the source text for those keys only,
        # dropping the conventional plural suffix when its sibling exists.
        def english(mapping):
            out = {}
            for key, val in mapping.items():
                if val.strip():
                    out[key] = val
                    continue
                assert len(key) == 1
                raw = key[0]
                match = re.fullmatch(r"(.*)_(one|other)", raw, re.DOTALL)
                if (
                    match
                    and (match[1] + ("_other" if match[2] == "one" else "_one"),)
                    in mapping
                ):
                    raw = match[1]
                out[key] = raw
            return out

        a0, a1 = english(a0), english(a1)
    return a0, b0, a1, b1


def category(project, key, a0, b0, a1, b1):
    if project == "scriptor":
        if a0 != a1:
            return "shared_placeholder_syntax"
        return "lost_or_renamed_placeholder"
    if project == "open-webui":
        return (
            "translation_coverage" if not b0.strip() else "lost_or_renamed_placeholder"
        )
    if project == "mastodon":
        if key == ("onboarding.page_three.search",):
            return "lost_or_renamed_placeholder"
        if key == ("account.media",):
            return "untranslated_nonempty"
        return "bidi_context"
    if project == "symfony-validator":
        return "wording_review"
    raise ValueError("Unknown project")


def scan(a, b, keys, engine, work):
    # Remap identical source/target identities to one opaque ID each, preserving
    # the exact strings and placeholder syntax; no plural or text normalization.
    names = {key: f"row_{i:06}" for i, key in enumerate(keys)}
    back = {name: key for key, name in names.items()}
    source, target = work / "source.json", work / "target.json"
    for mapping, path in ((a, source), (b, target)):
        path.write_text(
            json.dumps(
                {names[k]: mapping[k] for k in keys if k in mapping}, ensure_ascii=False
            ),
            encoding="utf-8",
        )
    findings, _, count = engine._scan(target, source, rtl=True, check_numbers=True)
    assert count == len(keys)
    return {back[issue[0][0]]: issue[1] for _, issue in findings}


def run_project(project, folder, git_root, engine, work):
    a0, b0, a1, b1 = read_inputs(project, folder, git_root)
    changed = sorted(k for k in b0.keys() | b1.keys() if b0.get(k) != b1.get(k))
    eligible = [k for k in changed if k in a0 and k in b0 and k in a1 and k in b1]
    exclusions = len(changed) - len(eligible)
    # Full, deterministic unchanged nonblank target/source comparison; NOT validated negatives.
    same = sorted(
        k
        for k in a0.keys() & b0.keys() & a1.keys() & b1.keys()
        if a0[k] == a1[k] and b0[k] == b1[k] and a0[k].strip() and b0[k].strip()
    )
    chosen = eligible + same
    before = scan(a0, b0, chosen, engine, work)
    after = scan(a1, b1, chosen, engine, work)
    assert all(before.get(k) == after.get(k) for k in same)
    rows = []
    for key in eligible:
        cat = category(project["id"], key, a0[key], b0[key], a1[key], b1[key])
        # Keep hashes rather than redistributing catalogue content (some source keys are prose).
        ident = hashlib.sha256(
            json.dumps(key, ensure_ascii=False, separators=(",", ":")).encode()
        ).hexdigest()
        rows.append(
            {
                "key_sha256": ident,
                "category": cat,
                "before": before.get(key, "clear"),
                "after": after.get(key, "clear"),
            }
        )
    counts = Counter((r["category"], r["before"], r["after"]) for r in rows)
    return {
        "project": project["id"],
        "commit": project["commit"],
        "changed_rows": len(changed),
        "excluded_missing_pair": exclusions,
        "unchanged_nonblank": len(same),
        "unchanged_flagged": sum(k in before for k in same),
        "counts": [
            {"category": cat, "before": x, "after": y, "count": n}
            for (cat, x, y), n in sorted(counts.items())
        ],
        "rows": rows,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--manifest", type=Path, default=Path(__file__).with_name("manifest.json")
    )
    p.add_argument("--engine-dir", type=Path, required=True)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--input-dir", type=Path)
    group.add_argument("--git-root", type=Path)
    args = p.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf8"))
    for file, expected in manifest["engine"]["blobs"].items():
        if git_blob((args.engine_dir / file).read_bytes()) != expected:
            raise ValueError("Engine must match the stable release: " + file)
    sys.path.insert(0, str(args.engine_dir.resolve()))
    import catalog

    with tempfile.TemporaryDirectory() as folder:
        results = [
            run_project(project, args.input_dir, args.git_root, catalog, Path(folder))
            for project in manifest["projects"]
        ]
    print(
        json.dumps(
            {"engine_commit": manifest["engine"]["commit"], "results": results},
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
