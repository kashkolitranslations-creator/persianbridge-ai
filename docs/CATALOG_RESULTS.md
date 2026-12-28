# Persian localisation checks · 28 December 2026

The browser detected **249 of 249 deliberately renamed fields** in selected pairs. The earlier build flagged none of those mutations. The test covers a narrow class of software errors. It cannot estimate general translation accuracy.

## What was measured

Six public Persian translation files supplied 1,788 translated singular entries. We tested local snapshots. The projects did not participate in the test and no use or endorsement by their maintainers is implied. [File URLs, revisions and SHA-256 checksums](../tools/catalogues.json) are provided instead of republishing the catalogues.

| Project | Pairs | Negation prompts before → after | Renamed fields detected before → after | New placeholder alerts on matched controls |
| --- | ---: | ---: | ---: | ---: |
| Django | 322 | 7 → 1 | 0 → 43 of 43 | 0 |
| Weblate | 373 | 13 → 0 | 0 → 17 of 17 | 0 |
| Django Debug Toolbar | 120 | 8 → 1 | 0 → 6 of 6 | 0 |
| Django REST framework | 124 | 16 → 0 | 0 → 31 of 31 | 0 |
| Wagtail | 466 | 18 → 2 | 0 → 109 of 109 | 0 |
| django-allauth | 383 | 19 → 4 | 0 → 43 of 43 | 0 |
| **Total** | **1,788** | **81 → 8** | **0 → 249 of 249** | **0 of 249** |

**Selection and scoring.** We kept entries with matching named brace or Python mapping placeholders and no prior browser warning. We prefixed the first supported target name with `pbchanged_` exactly once per pair. The old score counts any warning on the changed target. The new score requires the specific placeholder warning. Controls are the original pairs before mutation. This selection favours simple cases and excludes existing mismatches. The browser and Python CLI use separate implementations.

**Unmodified files.** A separate run of the installed CLI on the six original catalogues produced one structural warning. In [this django-allauth snapshot](https://github.com/pennersr/django-allauth/blob/e1661f5ad56f7ee0d529ae70136e1a3e49f4c8e3/allauth/locale/fa/LC_MESSAGES/django.po#L25-L27), the translated string includes a named email field absent from its source. A maintainer would need to check the runtime context before deciding on a correction. We did not count this as a seeded case.

**Negation.** The updated cues recognise additional Persian constructions and English negative expressions. All eight remaining prompts also appeared in the earlier set. The catalogues lack independently judged labels. Fewer prompts may hide missed errors. In a separate [12-row development set](../examples/negation-checks.csv) focused on these phrases, the earlier build warned on 1 of 6 errors and 5 of 6 correct translations. The new build warned on 6 of 6 errors and none of the six correct translations. These examples informed development. Review negation and scope manually.

**Regression coverage.** Five placeholder families × five field names × five contexts × eight transformations produce 1,000 deterministic examples. They include 625 altered and 375 matching cases. Python and the browser passed the same matrix. The [earlier browser benchmarks](VALIDATION.md#follow-up-browser-checks) still produce three false warnings on the 28-row set and one on the 30-row set.

## Reproduce

Use a clean checkout with the [PO extra installed](CATALOG.md), Node.js and a Git history containing the baseline. Download the six raw files in the manifest, saving each as its manifest name with the .po extension in a directory outside the project. Preserve the bytes. The runner checks hashes before parsing. Use a trusted checkout because the harness executes both browser scripts locally.

```sh
git show fc69d8ca4f183a48e2c3e708729e2887e1ec78f7:review.html > /tmp/pb-baseline.html
python tools/benchmark.py /path/to/catalogues /tmp/pb-baseline.html
node browser_benchmark.cjs /tmp/pb-baseline.html examples/negation-checks.csv
node browser_benchmark.cjs review.html examples/negation-checks.csv
python -m unittest test_matrix test_catalog
```

After the project name, the columns printed by the comparison script are pairs, previous negation prompts, current prompts, newly introduced prompts, eligible mutations, old alerts on mutations, new placeholder detections and placeholder alerts on matched controls. Use `pb-check` on each unchanged file to reproduce the separate structural check.

## Reliability and accessibility

- The local suite ran 132 Python test methods with the optional readers installed, including the single test method that iterates the 1,000 examples. Ruff lint and formatting checks passed.
- A clean virtual environment installed the package with the PO extra. Valid examples exited 0, a changed JSON placeholder exited 1, and missing or unsupported input exited 2.
- Offline Chromium checked switching languages, clearing input and focus, code-only CSV downloads, a narrow viewport, escaping and the absence of external requests in the tested flow.
- [Accessibility script](../tools/accessibility.py) used the WCAG 2.0, 2.1 and 2.2 A/AA tags available in axe-core 4.14.1. Eight states combined English and Persian, 320 and 1280 pixel widths, and empty versus populated forms. No automated violations or horizontal overflow were found. Manual assistive-technology testing is still needed. This is not a conformance certification.

With Playwright and Chromium installed, run `python browser_checks.py` and `python tools/accessibility.py /path/to/axe.min.js`. Set CHROMIUM to your executable path when using a system browser. The browser smoke test refreshes the two documentation screenshots.
