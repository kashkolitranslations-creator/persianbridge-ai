# Contributing to PersianBridge AI

We welcome real feedback, bug reports, Persian language expertise and code contributions.

## Getting started
Clone the repository with Git, install Python 3.10 or later, and run `python -m unittest -v`.

## Batch QA
Create a UTF-8 CSV with `source,target` columns and run `python audit_csv.py input.csv report.csv`. The output contains row numbers and heuristic warnings, not client text.

## Contribution standards
- Explain the problem and expected behavior.
- Include regression tests for code changes.
- Use original, synthetic or appropriately licensed examples only.
- Never submit confidential translations, personal data or credentials.
- Label unreviewed terminology clearly. Numerical checks cannot establish translation accuracy.
- Do not fabricate usage metrics, endorsements or contributions.

## Priorities
Persian Unicode edge cases, accessible documentation, reviewed terminology, and feedback from actual users.

## Developer checks

Use Python 3.12 and requirements-docs.txt for document coverage. Run python -m unittest discover -v, ruff check . and ruff format --check . (Ruff 0.17.8). Run pip-audit -r requirements-docs.txt --disable-pip --no-deps on the full pinned document set. For the optional browser smoke test install Playwright and its Chromium browser, then run python browser_checks.py. Set CHROMIUM to use an existing executable. It regenerates both screenshots.

Keep glossary.csv and bridge_data/glossary.csv identical. Include provenance, scope, ambiguity and licence. Preserve unreviewed status until documented qualified review. Disclose AI assistance and check generated output. For normalization changes include before and after examples and an intentional non-change.
