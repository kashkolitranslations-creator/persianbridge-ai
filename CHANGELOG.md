# Change history

## Unreleased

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
