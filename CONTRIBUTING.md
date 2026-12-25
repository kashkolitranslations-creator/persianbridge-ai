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
