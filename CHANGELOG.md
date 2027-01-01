# Change history

## 0.6.0rc1 · Unreleased

- Add the optional `fluent` extra and `pb-fluent` for advisory review of English and Persian Fluent files.
- Include the post-0.5.0 `pb-check --check-numbers` option in the release candidate.
- [Install and migrate from 0.5.0](docs/INSTALL.md#060rc1). Fluent review is advisory and skips complex patterns for number and direction checks.

نسخهٔ آزمایشی ۰٫۶٫۰ برای بازبینی آفلاین پرونده‌های Fluent فرمان اختیاری `pb-fluent` را اضافه می‌کند. با گزینهٔ `--check-numbers` می‌توانید اعداد را نیز در `pb-check` بررسی کنید. در پیام‌های پیچیدهٔ Fluent بررسی عدد و جهت متن انجام نمی‌شود. [نصب و مهاجرت](docs/INSTALL.md#060rc1)

## 0.5.0 · 30 December 2026

- Add offline document review, explicit Python brace checks, RTL review and GNU integer hints.
- Publish a filterable 825-record study with hash-checked candidate generation for two Arabic snapshots.
- The browser checker and Python tools have different coverage. No automatic document changes.

## 0.4.1

- Detect missing, extra, and replaced anonymous brace placeholders (`{}`) in Python catalogue and browser review checks; literal doubled braces remain outside this check.
- Add regression controls for CSV, JSON, PO, browser review and the Action. The checker cannot distinguish every literal empty object from a format field, or verify the semantic order of anonymous values.

## 0.4.0

- Add local pre-commit hooks for gettext, bilingual CSV and paired JSON. Include a ready-to-copy pull request workflow and installation guide.
- Check batches of files with pb-check-files. The command continues after an invalid file and returns the highest exit code.

- Add an opt-in comparison for local integer digits in GNU gettext c-format messages.
- Provide a bilingual offline seven-day summary for voluntary team reviews. Nothing is submitted automatically.

- Compare current and earlier PO, bilingual CSV or paired JSON snapshots. Keep reporting inherited warnings while failing on new findings.
- Add a reproducible audit of 27 Persian catalogues with three message-level reproductions and an offline dashboard.

## 0.3.0

- Detect changes to supported percent placeholders with decimal precision and fixed widths, including renamed fields and reordered unnumbered arguments.
- Add a reproducible comparison against Babel, paired positive and negative controls and a 1,000-row English–Persian development set.
- Build the Python wheel and source distribution from the same project metadata and check installation on a clean environment.

- Compare selected legal roles, permission, obligation, weekdays and relative timing in English–Persian text and CSV. Try the eight-row example in the browser.
- Test corrections and add local review notes. Export values and notes only by opting into the separate text handover. The standard CSV keeps its existing format.
- Document [pilot evidence and limitations](docs/PILOT_RESULTS.md) and check context prompts in CI.

## 0.2.0
- Review PO plural forms, flag missing forms in partial translations and report skipped entries. Verify the browser dictionary on every CI run.
- Reproduce a Persian placeholder mismatch in the django-allauth validation layer with an isolated translation override.
- Check common placeholders in Python and the bilingual browser. Add a composite GitHub Action and pb-check for paired JSON, CSV and translated singular PO entries.
- Add a 1,000-case regression matrix, a pinned six-project comparison and an offline accessibility check. Refine negation prompts and add a dedicated software example.
- Highlight source and translation values side by side, compare invoice IDs, and prompt for possible number-order and negation changes in browser text and CSV. See the six-row follow-up fixture and false-warning analysis.
- Choose trusted DOCX and XLSX tables or plain XLIFF 1.2 and 2.0 files on desktop. Export numbered CSV warnings and try a three-row fictional pilot.
- Download the standalone browser checker in one click and see a manual-meaning reminder with CSV results.
- Reproduce the browser benchmark and review a tested Translate Toolkit export.
- Check adjacent currency amounts and trailing percentages, including mixed scripts. Show a corrected browser example and preserve results across language changes.
- Add explicit year-first date checks, synthetic evaluation and Office structure checks.
- Known limits and reproducible comparisons are in docs/VALIDATION.md.

## 0.2.0.dev0 development baseline
Offline Python review, bilingual browser and desktop, CSV, glossary lookup and optional document adapters. No stable tag.
