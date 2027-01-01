# Check a translation catalogue

PersianBridge checks whether a translated string still contains the placeholders that the program will fill. For example, replacing `{number}` with `{invoice_number}` changes the lookup name. Review that change before shipping.

## Install

Use Python 3.10 or newer in an active virtual environment. From a checkout, one command installs the CLI and its optional PO reader.

```sh
python -m pip install ".[po]"
```

For the packaged release, see [installation and verification](INSTALL.md). For a checkout of the release with Git available, use this command for v0.4.1.

```sh
python -m pip install "persianbridge-ai[po] @ git+https://github.com/kashkolitranslations-creator/persianbridge-ai.git@v0.4.1"
```

## Review numbers in labels

From a checkout containing this option, run `python catalog.py fa.po --check-numbers`.
For CSV, use the same option with a file containing `source,target` columns.
For paired JSON, add `--source en.json`. The option applies to both sides of
a baseline comparison. Without it, the usual structural checks are unchanged.

For example, `Room 6` translated as `اتاق ۸` triggers `number_mismatch`.
The corresponding `اتاق ۶` passes. Reports give the row and warning code only.
A structural finding takes priority over a numeric warning on the same row.

Review the result before changing a translation. Writing a digit as a word,
localising a calendar or using a hyphen in a label can trigger a warning.
Swapping the roles of two unchanged numbers can go undetected.

## Try a check

Run from the project root. The first three should exit 0. The last should exit 1 with `row 1: placeholder_mismatch`.

```sh
pb-check examples/demo.po
pb-check examples/fa.json --source examples/en.json
pb-check examples/follow-up.csv
pb-check examples/fa-mismatch.json --source examples/en.json
```

Exit 0 means no structural findings in supported entries. Exit 1 means review findings. Exit 2 means a missing dependency, an unreadable or unsupported file, or no eligible rows. Up to 100 numbered findings are shown, followed by totals. Files stay unchanged. The command prints no translation text or JSON keys. Use the browser for separate linguistic review. The CLI deliberately leaves language judgements out of automatic build failures.

| Input | What counts as one row |
| --- | --- |
| PO | One usable singular translation or one plural form, in entry then index order. Fuzzy, fully untranslated and obsolete entries are counted separately and skipped. |
| JSON | One path in the sorted union of both objects' leaf paths, compared by exact key. Missing and extra keys are flagged. Use nested objects with string leaves. Arrays, duplicate keys, empty objects and non-string leaves are rejected. |
| CSV | A data row below unique headers including `source` and `target`. Quoted commas and multiline cells are supported. |

**Plural review.** Use `pb-check examples/plural.po` with the current checkout. The reader uses the declared number of forms (1–10). It compares index zero to the singular source and later forms to the plural source. This convention suits the English–Persian examples but is not universal. It never executes a plural formula. Missing forms in partly translated entries are flagged. Fully blank entries are skipped. Check locale semantics manually.

Use trusted UTF-8 files up to 5 MB each, 50,000 rows, 20,000 characters per field and at most 32 nested JSON object levels. Avoid sensitive file names. The browser accepts text and CSV. Use the command line for PO and paired JSON.

Supported forms include `{}`, `{user}`, `{0}`, `{{user}}`, `${user}`, `%(user)s`, `%2$d` and `%s`. Names are case-sensitive ASCII identifiers. Percent conversions cover s, d, i and f with optional fixed widths and decimal precision, such as %(price)08.2f. The complete token must match. Dynamic widths, space flags and other percent dialects are outside the supported subset. Counts must match. Named and indexed fields can move, but unnumbered percent conversions must retain their sequence. Literal double percent is ignored. Since 0.4.1, empty braces are counted individually outside doubled braces. A real empty object in a message may also be flagged. The checker cannot tell whether two anonymous values appear in the right semantic order. These checks cannot distinguish every template dialect or literal brace, evaluate ICU messages, validate plural rules, parse complex format specifications or detect swapped values with identical argument types.

## GitHub Actions

In a consuming repository, save the following in `.github/workflows/translation.yml`. Replace the paths with your own. This example uses the 0.4.1 release with singular and plural PO support, read-only permissions and a GitHub-hosted Linux runner with Python 3.12. A [dedicated Action](https://github.com/kashkolitranslations-creator/persianbridge-check) provides the same inputs and pins the underlying checker to a specific commit.

```yaml
name: Check translations
on: [pull_request]
permissions:
  contents: read
jobs:
  translations:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - uses: kashkolitranslations-creator/persianbridge-ai@v0.4.1
        with:
          source: examples/en.json
          target: examples/fa.json
```

For a PO or CSV, omit the source input and set target to the file path. Each step checks one target. The Action runs Bash and Python on the runner. It fetches a hash-checked polib wheel for PO files only. The target must be inside the workspace. Do not use private client data in pull requests, logs or examples. Pin the Action to a reviewed full commit SHA in production. See [the latest test runs](https://github.com/kashkolitranslations-creator/persianbridge-ai/actions) and [measurements](CATALOG_RESULTS.md).

## Compare with a previous version

Available from version 0.4.0 or Action v1.1.0. The 0.3.0 package and the separate Action's v1.0.0 tag predate these inputs. Use Python 3.10+ and install the PO dependency for gettext files. Try these commands at the project root.

```sh
python catalog.py examples/review-current.csv --baseline examples/review-base.csv
python catalog.py examples/review-regression.csv --baseline examples/review-base.csv
python catalog.py examples/review-current.csv
```

The first command reports one existing issue and exits 0. The second fixes that issue but changes a different field. It reports one new issue and exits 1. The third performs a full scan, reports the outstanding mismatch and exits 1. Invalid or unsupported files still exit 2.

For PO or CSV supply one previous target of the same format. For JSON keep both the old and new language pairs, even when the reference did not change.

```sh
python catalog.py new/fa.json --source new/en.json --baseline old/fa.json --baseline-source old/en.json
```

**Matching rules.** A finding matches once per occurrence, using its code and both placeholder signatures. JSON uses the exact nested key path. PO uses context, message ID, plural ID and form index. CSV uses the exact source cell, so duplicate sources with identical defects are interchangeable. Reordering rows or editing surrounding target prose without changing a broken field does not create a new warning. A renamed argument can be new even if the total warning count stays constant. The output lists up to 100 findings, new first. No translations, keys or file names are printed.

“No longer flagged” includes deleted and skipped entries, changed identities and corrected translations. It does not establish that an issue was fixed. Check coverage and skipped counts separately. A fully empty or unsupported input fails, including an empty baseline. Keep full checks before a release.

### Using a trusted baseline in a pull request

Use a base revision provided by the pull request event. Avoid baselines supplied by the proposed change itself. The example below assumes the target exists in both revisions. For a new file, run a full check. Choose a reviewed revision containing the new inputs. Keep the checkout read-only with no persisted credentials.

```yaml
name: Translation changes
on: [pull_request]
permissions:
  contents: read
jobs:
  compare:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Extract an earlier copy inside the workspace
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
        run: |
          # Use a fresh directory inside the checkout for the comparison.
          old=$(mktemp -d ./pb-base-XXXXXXXX)
          git show "$BASE_SHA:locale/fa.po" > "$old/fa.po"
          echo "PREVIOUS_PO=$old/fa.po" >> "$GITHUB_ENV"
      - uses: kashkolitranslations-creator/persianbridge-ai@v0.4.1
        with:
          target: locale/fa.po
          baseline: ${{ env.PREVIOUS_PO }}
```

Replace `@v0.4.1` with a full reviewed commit SHA for production. For paired JSON provide `source`, `target`, `baseline-source` and `baseline`. For a bilingual CSV provide `target` and `baseline`.

## Localised integer digits in GNU gettext

Use this option only when your software uses GNU-compatible printf and allows local integer formatting. In a translated PO message marked solely with the `c-format` format flag, the checker compares integer arguments after removing the digit flag `I` and grouping flag `'` from supported decimal d and i conversions. For example, a Persian translation can render the same integer with Persian digits. Argument index, order for unnumbered conversions, width and precision still matter. An escaped double percent stays literal. Other message types keep their usual checks. The default remains strict.

```sh
python catalog.py examples/gnu-digits.po --gnu-digits
```

Omit the option for two deliberate warnings. Use `gnu-digits: 'true'` with the updated Action and a PO target to apply it to both revisions. The option rejects CSV and JSON. The checker does not run format strings. A successful check cannot guarantee the runtime supports a flag or that a plural message receives an argument. See [printf flags](https://man7.org/linux/man-pages/man3/printf.3.html) and [the same 27 files checked both ways](AUDIT.md#what-changed-when-we-allowed-gnu-integer-flags).
