# Check a translation catalogue

PersianBridge checks whether a translated string still contains the placeholders that the program will fill. For example, replacing `{number}` with `{invoice_number}` changes the lookup name. Review that change before shipping.

## Install

Use Python 3.10 or newer in an active virtual environment. From a checkout, one command installs the CLI and its optional PO reader.

```sh
python -m pip install ".[po]"
```

For the packaged release, see [installation and verification](INSTALL.md). For a checkout of the release with Git available, use this command after the release tag is published.

```sh
python -m pip install "persianbridge-ai[po] @ git+https://github.com/kashkolitranslations-creator/persianbridge-ai.git@v0.3.0"
```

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

Supported forms include `{user}`, `{0}`, `{{user}}`, `${user}`, `%(user)s`, `%2$d` and `%s`. Names are case-sensitive ASCII identifiers. Percent conversions cover s, d, i and f with optional fixed widths and decimal precision, such as %(price)08.2f. The complete token must match. Dynamic widths, space flags and other percent dialects are outside the supported subset. Counts must match. Named and indexed fields can move, but unnumbered percent conversions must retain their sequence. Literal double percent is ignored. These checks cannot distinguish every template dialect or literal brace, evaluate ICU messages, validate plural rules, parse complex format specifications or detect swapped values with identical argument types.

## GitHub Actions

In a consuming repository, save the following in `.github/workflows/translation.yml`. Replace the paths with your own. This example uses the 0.3.0 release with singular and plural PO support, read-only permissions and a GitHub-hosted Linux runner with Python 3.12. A [dedicated Action](https://github.com/kashkolitranslations-creator/persianbridge-check) provides the same inputs and pins the underlying checker to a specific commit.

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
      - uses: kashkolitranslations-creator/persianbridge-ai@v0.3.0
        with:
          source: examples/en.json
          target: examples/fa.json
```

For a PO or CSV, omit the source input and set target to the file path. Each step checks one target. The Action runs Bash and Python on the runner. It fetches a hash-checked polib wheel for PO files only. The target must be inside the workspace. Do not use private client data in pull requests, logs or examples. Pin the Action to a reviewed full commit SHA in production. See [the latest test runs](https://github.com/kashkolitranslations-creator/persianbridge-ai/actions) and [measurements](CATALOG_RESULTS.md).
