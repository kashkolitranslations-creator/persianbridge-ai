# Offline translation checks across 157 repositories

30 December 2026 · Preview 0.5.0a2 · [Per-file results and SHA-256 digests](rtl-results.csv) · [Scanner](../study_rtl.py) · [Regression tests](../test_integrity.py)

We inspected 103,833 eligible source/target pairs in 280 public gettext files. This is a convenience sample of repositories with available translations, concentrated in GNOME. The projects did not need to install PersianBridge or endorse this study. These counts measure test coverage. They cannot establish adoption or accuracy.

| Target | Files | Pairs | C integer reviews, singular / plural | Python brace reviews, singular / plural | Direction reviews |
|---|---:|---:|---:|---:|---:|
| Persian | 157 | 58,163 | 0 / 48 | 0 / 0 | 81 |
| Arabic | 118 | 45,273 | 2 / 668 | 0 / 3 | 23 |
| Urdu | 5 | 397 | 0 / 0 | 0 / 0 | 0 |
| Total | 280 | 103,833 | 2 / 716 | 0 / 3 | 104 |

## Reading the results

Each plural variant counts as a pair. Index zero is compared with the English singular and later indices with the English plural. This approximation is particularly limited for Arabic. The tool never runs a file's plural expression. Fuzzy, obsolete and wholly untranslated entries are excluded. Empty variants of partially translated entries can remain. Identical files were deduplicated by digest. Of 283 downloaded files, two Urdu catalogues were excluded (django-cms had no eligible rows and file-roller lacked a supported plural count). Two Arabic files shared one digest. Repository totals count distinct owner/repository paths. Individual strings may recur across projects.

The CSV counts overlapping checks independently. The CLI gives one primary finding per record. The generic column counts legacy token disagreements after GNU digit normalization. The integer check was applied to 10,756 explicitly C-formatted pairs. The Python check was applied to 615 Python brace pairs. Direction checks look for unbalanced explicit controls and directional overrides. They do not simulate visual rendering. Review results in context before proposing a correction.

Two singular integer reviews in Brasero and GNOME Power Manager involved a change between decimal signed conversion spellings. Both can render the same output. All three Python findings were Arabic plural variants in GNOME Tweaks. A numeral may be unnecessary in those forms. No upstream defect is asserted. Arabic and Urdu results cannot be extrapolated to Persian.

## Reproduction

Use Python 3.10+ and polib 1.2.0. Each input is a local UTF-8 .po file with the original URL in a sibling .url file of the same stem. Use only trusted snapshots. Compare SHA-256 digests with the manifest before interpreting results. Some URLs follow a moving branch. If the bytes have changed, a new scan is a different study. Source translations are not included.

    python -m pip install ".[po,review]"
    python study_rtl.py ./snapshots ./counts.csv
    python -m unittest test_integrity -v
    python review_cases.py

The output path must be new. Compare results by repository, locale and digest. Two local runs over the same frozen input produced byte-identical CSVs. Results are generated from the Python code on this preview branch. Browser and Marketplace behavior are outside this study.

## What changed

For CSV and JSON with Python replacement fields, use pb-check --python-brace. Use this only with Python brace syntax. It replaces generic placeholder matching, checks names, indexes, conversions and nested specifications without evaluating fields, and allows escaped literal braces. PO messages marked python-brace-format use this mode automatically. The parser is conservative about specification changes and cannot validate runtime types or all field paths. Use --rtl for catalogue direction warnings. Use --gnu-digits on PO files for the additional signed and unsigned integer checks. Dynamic widths and all C conversions are outside the supported subset. Plural mismatches may require manual review.

The installed pb-review command accepts --python-brace, checks directional controls and offers narrow Persian hints for negation and whole-pound fee/deposit labels. These hints are prompts to reread a sentence. They do not establish meaning. No natural-language accuracy claim is made.

Seven intentionally broken Python cases now trigger review in explicit Python mode. An earlier generic scan caught one of these. The 10,000 synthetic cases now cover 60 language/template combinations. Those cases share templates and are not an independent benchmark.
