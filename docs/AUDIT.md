# Persian catalogue audit · 29 December 2026

[Dashboard](../impact.html) · [Pinned sources](../data/audit-sources.json) · [Per-project counts](../data/audit-results.json) · [Comparison mode](CATALOG.md#compare-with-a-previous-version)

We checked **12,161 eligible pairs** in 27 Persian gettext files. Fourteen files produced at least one warning. We reproduced three message-level problems locally. There are no adoption, endorsement or upstream acceptance claims in these results.

## Scope and limitations

The maintainer used Codex to select and analyse one accessible Persian catalogue per project in a convenience sample of Django-related and GNOME repositories. Each file has a commit ID, path and SHA-256 checksum. The sample does not represent all Persian translations. Source files remain with their respective projects.

Counts include translated singular entries and eligible plural forms. Fuzzy, obsolete and untranslated entries are skipped and counted separately. For plural entries the checker uses the English singular for index zero and the plural for later indices, without evaluating arbitrary plural expressions. A whitespace-only singular translation can produce a warning. A clear file may still contain incorrect translations.

| Review group | Warnings | Interpretation |
| --- | ---: | --- |
| Numeric format | 179 | Removing the target-side I or apostrophe-I flags in a diagnostic copy made the supported placeholder signatures match. A locale-aware formatter may legitimately use these flags. |
| Date format | 4 | The source has weekday, day and month directives. The intended date formatter must be checked separately. |
| Blank translation | 1 | A non-empty string contained a single space. |
| Added field | 1 | A translated message included an extra named field. |

The diagnostic does not change the checker, files or warning totals. We inspected the six cases outside the numeric group and exercised three specific messages below. The other date cases and 179 numeric warnings have no defect determination here. We cannot infer accuracy, recall or a general error rate from this sample.

## Three local reproductions

1. [django-allauth](https://github.com/pennersr/django-allauth/blob/0bd3884053b543a0b1c100f2c278a378a708506f/allauth/locale/fa/LC_MESSAGES/django.po#L25-L27) returned a literal email placeholder. A local replacement removed the field. The [separate validation-layer test](CASE.md) exercises the installed account adapter. In the 387-pair comparison, an unrelated translation edit preserved one warning and passed. Correcting it cleared the full check. Adding a different broken field in that corrected copy made the comparison fail even though both revisions had one warning.
2. [Django Oscar](https://github.com/django-oscar/django-oscar/blob/b2231ba8e6a8c3161515ccf4ec9e59ffc0439da5/src/oscar/locale/fa/LC_MESSAGES/django.po#L4187-L4189) returned one space for a fixed shipping discount label. The harness compiles the catalogue in memory and confirms a proposed replacement returns a readable label. It does not open a checkout page.
3. [Eye of GNOME](https://github.com/GNOME/eog/blob/aa1370073ef99b3c3fc0e7532980878bd3f3141e/po/fa.po#L937-L939) supplied a format that printed literal `Od%` and `OY%` in a Linux Persian locale. A local alternative printed the day and year for 29 December 2026. The checker still flagged the working local alternative because it uses a locale-specific day directive. The application UI, other runtimes and other locales were not tested.

These are AI-assisted local experiments. Proposed wording and format choices require review by the relevant translation teams. The format checker alone cannot validate a date directive.

## Reproduce from the source checkout

Run from the repository root in a fresh Python 3.12 environment. Choose an empty directory outside the checkout. The download option fetches only missing files from the pinned GitHub paths. Existing files must match their checksums. Omit that option when repeating the audit offline.

```sh
python -m pip install --only-binary=:all: --require-hashes -r requirements-po.txt
python tools/audit_catalogues.py ../persian-snapshots --download --verify
python tools/check_audit_cases.py ../persian-snapshots
python tools/build_impact.py
```

The default case check runs the two gettext cases. To include the date test, use Linux with the glibc `fa_IR` locale installed and run the following command.

```sh
python tools/check_audit_cases.py ../persian-snapshots --persian-date
```

For a detailed count comparison run the audit command without `--verify`. It prints JSON. The dashboard generator reads the recorded JSON and checks the totals. Rebuilding the HTML alone does not repeat the audit.

## What changed when we allowed GNU integer flags?

In the same snapshots, 260 eligible pairs used supported integer flags. Running the optional comparison removed 161 of the original 185 warnings and raised four new questions. This left **28 warnings** across the same 12,161 pairs. The four newly flagged translations in GNOME Calendar and GNOME Disks include a number where the English singular uses words. Check the plural form and the arguments supplied by the application before deciding whether the translation is wrong.

The comparison runs on the original bytes. No message is edited. It does not validate localised floating-point formats, JavaScript placeholders or date conventions. A smaller number of warnings does not establish a better error rate. Run the following after verifying the original snapshots.

```sh
python tools/compare_digits.py ../persian-snapshots
```
