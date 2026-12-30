# Translation format checks across six tools

30 December 2026 · PersianBridge 0.5.0 · [All 48 outcomes per tool](five.csv) · [Reproduction script](../tools/compare_five.py)

## What this test measures

For each English message we wrote one intended-valid Persian translation and one changed translation with a field error. A paired detection means the tool flagged the changed translation and left the control clear. We counted any message-level warning under the settings below. A warning may have a cause other than the intended defect. Every tool received the same one-message UTF-8 PO files.

| Tool | Controls flagged / 24 | Mutations flagged / 24 | Paired detections / 24 |
|---|---:|---:|---:|
| PersianBridge 0.5.0 | 0 | 18 | 18 |
| GNU msgfmt 0.23.1 | 0 | 21 | 21 |
| Babel 2.19.0 | 2 | 13 | 11 |
| i18nspector 0.27.1 | 0 | 24 | 24 |
| Dennis 1.3.0 | 6 | 23 | 17 |
| Translate Toolkit pofilter 3.21.4 | 2 | 23 | 21 |

i18nspector separated every pair in this sample. PersianBridge missed six mutations involving C hexadecimal, character, dynamic width and scientific notation, plus Python repr and ASCII conversions. For those projects, use a complementary format validator. PersianBridge caught the two-argument battery mutation with GNU local digits enabled. This example is synthetic.

## Limitations

This is a developer-designed diagnostic, not independent validation. The first 16 pairs were close to known use cases. After looking at that run we added eight challenge pairs, including the six misses above. The implementation under test was not tuned on those new results. The final sample has nine Python brace pairs, five Python percent pairs and ten C pairs. Counts do not estimate general accuracy, translation quality or performance across languages. The tools target different conventions. No speed ranking was attempted.

## Repeat

Use Python 3.12, a fresh virtual environment and the versions above. Install the GNU and i18nspector executables separately. The latter needs rply 0.7.8 and polib 1.2.0. Use a new output path.

    python -m pip install polib==1.2.0 Babel==2.19.0 dennis==1.3.0 translate-toolkit==3.21.4 rply==0.7.8
    export I18NSPECTOR="$(command -v i18nspector)"
    PYTHONPATH=. LC_ALL=C.UTF-8 python tools/compare_five.py repeat.csv
    cmp docs/five.csv repeat.csv

Run in the source checkout. The script calls the checkout's catalogue scanner with GNU digits, Babel Catalog.check, msgfmt --check-format, the Python i18nspector entry point, Dennis lint --strict, and pofilter with printf, pythonbraceformat and variables. It excludes i18nspector header diagnostics. A CSV value of 1 is a signal, 0 is clear. Use the same installed tool versions and English diagnostic messages.
