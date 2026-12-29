# Try PersianBridge in a small project

[فارسی](../README.fa.md) · [Install without Git](INSTALL.md) · [What gets checked](CATALOG.md)

## Check one translation before changing any settings

Use a disposable checkout with Python 3.10 or newer. From its root, run the following commands. Git downloads the project once. The CSV check uses only Python.

```sh
git clone --branch v0.4.0 --depth 1 https://github.com/kashkolitranslations-creator/persianbridge-ai.git
cd persianbridge-ai
python catalog.py examples/review-current.csv --baseline examples/review-base.csv
python catalog.py examples/review-regression.csv --baseline examples/review-base.csv
```

The first example keeps a known warning after the rows move. The second fixes that warning but changes `amount` to `fee` elsewhere. Both have one warning. Only the second command should fail. This is a controlled demonstration. Use a full check before shipping a release.

## Choose how to use it

### On your computer with pre-commit

The [sample configuration](../examples/pre-commit.yaml) enables three hooks. Keep just the ones you need. Copy the configuration to `.pre-commit-config.yaml` at your project root, or merge its repository entry into your existing list. Always review third-party hooks before running them.

| Hook | Which files it reads |
| --- | --- |
| persianbridge-po | Each changed gettext PO under locale. The first setup also installs polib 1.2.0. |
| persianbridge-csv | Each changed CSV under translations, requiring source and target headers. Narrow the path to avoid unrelated CSVs. |
| persianbridge-json | Both locale/en.json and locale/fa.json whenever either changes. Change both the filter and arguments together. |

With [pre-commit](https://pre-commit.com/) installed, test the configuration once in a clean working tree. The first run fetches dependencies and builds an isolated environment.

```sh
pre-commit run --all-files
```

A skipped hook means no relevant file matched. The initial check covers all matching files, including pre-existing problems. If you want ongoing checks, run `pre-commit install` in that repository. The checks read files locally. They never fix a translation or send a usage report. Other hooks in your configuration may behave differently. Keep the file paths free of confidential information.

### In a GitHub pull request

1. Save [the workflow](../examples/translation-check.yml) in your project as `.github/workflows/translation-check.yml`. The default names are `locale/en.json` and `locale/fa.json`. If you change them, update both the trigger paths and the inputs. For production, pin the Action to the reviewed commit behind [v1.1.0](https://github.com/kashkolitranslations-creator/persianbridge-check/releases/tag/v1.1.0).
2. Try the fictional [English](../examples/en.json) and [Persian](../examples/fa.json) files first. Keep client content and credentials out of the repository. The job has read access and needs no separate secret.
3. In a test branch, replace the target with [the mismatch example](../examples/fa-mismatch.json). The check should fail. Restore the original to confirm it passes. To allow known issues while catching new ones, see [comparison mode](CATALOG.md#using-a-trusted-baseline-in-a-pull-request).

### Tell us what happened, only if you want to

[Share a public integration](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=integration.md) with a public workflow and run link. For [a bug report](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=review.md) use a fictional example. A report that you dropped the tool because of a false alarm is useful too. Keep all private usage summaries out of public issues.
