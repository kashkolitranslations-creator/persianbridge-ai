"""Build a standalone report without fetching or embedding third-party translations."""

import json
from collections import Counter
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/kashkolitranslations-creator/persianbridge-ai"
CATEGORIES = {
    "numeric_format": "Numeric formats",
    "date_format": "Date formats",
    "empty_target": "Blank translation",
    "other_field": "Added field",
}


def build():
    def read(name):
        return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))

    manifest = read("audit-sources.json")
    sources = {s["name"]: s for s in manifest}
    results = read("audit-results.json")

    if len(sources) != len(manifest) or Counter(r["name"] for r in results) != Counter(
        sources.keys()
    ):
        raise ValueError("Every pinned catalogue requires exactly one result")

    def link(name):
        s = sources[name]
        return escape(
            "https://github.com/{repo}/blob/{ref}/{path}".format(**s), quote=True
        )

    rows = []
    groups = Counter()
    for r in results:
        name = r["name"]
        categories = r["categories"]
        groups.update(categories)
        if sum(categories.values()) != r["warnings"]:
            raise ValueError(name)
        detail = (
            " · ".join(f"{CATEGORIES[k]} ({v})" for k, v in sorted(categories.items()))
            or "None"
        )
        rows.append(
            f'<tr data-count="{r["warnings"]}"><th scope="row"><a href="{link(name)}">{escape(name)}</a></th><td>{r["checked"]:,}</td><td>{r["warnings"]}</td><td>{detail}</td></tr>'
        )
    if (
        groups
        != Counter(numeric_format=179, date_format=4, empty_target=1, other_field=1)
        or len(results) != 27
        or sum(r["checked"] for r in results) != 12161
    ):
        raise ValueError("Review the narrative for a new audit before updating totals.")
    template = Template(
        (ROOT / "tools/impact.template.html").read_text(encoding="utf8")
    )
    page = template.substitute(
        repo=REPO,
        rows="\n".join(rows),
        oscar=link("django-oscar"),
        eog=link("eog"),
        allauth=link("django-allauth"),
    )
    (ROOT / "impact.html").write_bytes(page.encode("utf8"))


if __name__ == "__main__":
    build()
