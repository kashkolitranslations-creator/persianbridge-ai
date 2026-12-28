# Persian–English QA • evidence and limits

From the repository root run `python benchmark.py` (Python 3.10+, standard library). Inspect [the 34 original synthetic rows](../examples/benchmark.csv) under the project MIT licence. The script applies two explicit term preferences, Book → کتاب and I go → می‌روم. The latter is an editorial spacing choice. Label 1 means an intended error under these conventions. Each pair is scored once. Any flag counts as a positive, even if it identifies the wrong reason. No external data, random sampling, or network.

| Python check_translation | TP | FP | TN | FN | Precision | Recall | False positive rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 418bcdf | 11 | 2 | 14 | 7 | 84.6% | 61.1% | 12.5% |
| Context checks | 14 | 2 | 14 | 4 | 87.5% | 77.8% | 12.5% |

Precision = TP / flagged. Recall = TP / 18 errors. False positive rate = FP / 16 correct pairs. To reproduce the baseline copy benchmark.py and examples/benchmark.csv into a clean checkout of 418bcdf and run the same command. Keep both files unchanged.

The new detections are swapped, misbound and percent. Both versions warn about spelling out two and rearranging date components for a different locale. Both miss a value assigned to the wrong person, lost negation, a changed unit and a changed letter identifier. This is a development set written alongside the fixes. It overrepresents known cases. Scores cannot be extrapolated to real documents or the browser. Independent blind tests with reviewed labels are still needed.

## Browser benchmark

Run the browser-specific benchmark from the repository root with Node.js.

```sh
node browser_benchmark.cjs
```

The runner calls the same CSV reader and reviewer as the standalone browser page. The [28 fictional cases](../examples/browser-benchmark.csv) were [committed with their labels before scoring](https://github.com/kashkolitranslations-creator/persianbridge-ai/commit/fa284312913cb6c9af83c706addfb278fda2ccaf). They contain 14 deliberate errors and 14 valid controls. Each row counts once. A flag on an error row counts as a detection and the individual categories can be inspected in the cases. This is a maintainer-designed set with no external reviewer or real client text.

| Browser checker | Detected errors | Missed errors | False warnings | Correct rows clear |
|---|---:|---:|---:|---:|
| Prior build `0a62633` | 9 / 14 | 5 / 14 | 2 / 14 | 12 / 14 |
| Offline download build | 9 / 14 | 5 / 14 | 2 / 14 | 12 / 14 |

To repeat the baseline, run `git show 0a6263321847fbc1e12187062f22b06254859efe:review.html > baseline-review.html` and then `node browser_benchmark.cjs baseline-review.html`. The offline and reminder changes address access and usability. Both builds missed negation, changed units, swapped same-currency amounts between people, a written-currency substitution and a changed identifier. Both flagged a valid written-out number and a valid date written in day-first order. Review meaning and these formats manually.

## Browser reference, currency and unit checks

The browser compares ASCII reference IDs such as `ZX-28` when the row uses a case or reference label. Persian and Arabic-Indic digits are normalized. For selected written currencies (such as pounds, euros and their Persian equivalents) and units (such as km, metres, mg and grams), the checker compares the term attached to the same number when each side has one matching occurrence. Ambiguous repetitions, unsupported terms and unit conversions need human review. The report uses `identifier_mismatch`, `written_currency_mismatch` and `unit_mismatch`.

The [30 fictional cases](../examples/browser-terms-benchmark.csv) were [committed before implementation and scoring](https://github.com/kashkolitranslations-creator/persianbridge-ai/commit/24a9b951a159e1dda7b8f7bd16241b242f693966). The set contains 15 seeded error rows and 15 valid rows.

| Browser build | Errors caught | Errors missed | False warnings | Correct rows clear |
|---|---:|---:|---:|---:|
| v0.2.0-pilot.2 | 5 / 15 | 10 / 15 | 1 / 15 | 14 / 15 |
| Reference, currency and unit checks | 13 / 15 | 2 / 15 | 1 / 15 | 14 / 15 |

```sh
git show v0.2.0-pilot.2:review.html > baseline-review.html
node browser_benchmark.cjs baseline-review.html examples/browser-terms-benchmark.csv
node browser_benchmark.cjs review.html examples/browser-terms-benchmark.csv
```

The two remaining error rows involve dropped negation and amounts swapped between people. The false warning is an equivalent kilometre-to-metre conversion, which the browser leaves for manual judgment. In the original 28-row benchmark, the updated checker caught 12 of 14 seeded errors (previously 9) and flagged the same 2 of 14 valid rows. Both sets were designed by the maintainer side with fictional material. They demonstrate specific behavior and give no estimate of field accuracy.

## Follow-up browser checks

Use the [six fictional rows](../examples/follow-up.csv) in the browser CSV reviewer. Rows 1–3 are the prompted examples. Rows 4–6 are maintainer-created corrections. The earlier browser at commit `65d1d62` flagged the invoice digits, missed the reordered counts and warned about currency on both refund rows. The updated browser reports only the following rows.

| Row | Code | What to review |
| --- | --- | --- |
| 1 | `identifier_mismatch` | Compare AB-204 with AB-240. The hyphen belongs to the ID. |
| 2 | `number_order_review` | Compare 80, 15, 65 with 80, 65, 15 and verify which forms were returned. |
| 3 | `negation_review` | Check whether the refund condition was reversed. |

The browser compares the order of otherwise matching numbers, excluding labelled IDs and some structured or mixed-currency cases. It cannot determine who a value belongs to. It compares the presence of selected English and Persian negation cues, including “not” and “نیست”. Paraphrases, multiple negatives, scope and unrecognised forms can cause false warnings or misses. Single £ or € amounts can match selected written equivalents. These additions apply to browser text and CSV only.

| Existing fictional set | Earlier errors flagged | Updated errors flagged | Earlier valid rows flagged | Updated valid rows flagged |
| --- | ---: | ---: | ---: | ---: |
| 28 rows | 12/14 | 14/14 | 2/14 | 3/14 |
| 30 rows | 13/15 | 15/15 | 1/15 | 1/15 |

The additional false warning is row 24 in the 28-row set. The people and their amounts were correctly reordered together. These are known development cases, not a measure of real-world accuracy. A warning on an erroneous row does not prove that every defect on it was identified.

Run `node browser_benchmark.cjs` and `node browser_benchmark.cjs review.html examples/browser-terms-benchmark.csv`. With Playwright and Chromium installed, `python browser_checks.py` also verifies the six-row example, downloaded codes and bilingual display.

## Review a Translate Toolkit export

Use [Translate Toolkit’s po2csv command](https://docs.translatehouse.org/projects/translate-toolkit/en/latest/commands/csv2po.html) to export a bilingual Gettext PO file. This workflow is tested with version 3.21.4.

```sh
po2csv examples/translate-toolkit-fa.po toolkit-review.csv
```

Open the output directly in the browser reviewer. The file's `location` column can remain in place. The checker uses `source` and `target`, and the report refers to the original CSV data rows. Reproduce with the [fictional PO](../examples/translate-toolkit-fa.po) and [generated CSV](../examples/translate-toolkit-fa.csv). The example flags row 1 for £175.50 versus £157.50 and leaves rows 2 and 3 clear. Use the original PO or your localization workflow for any edits.

## Three-minute demonstration

1. Open review.html locally. Choose Try an example. The fee changed from £125.50 to €152.50. Switch to فارسی while the warning is visible. Choose the correction to restore the source value. This button only loads the fixed synthetic example.
2. Change the source to 5% of 12 and translation to ۱۲٪ از ۵. Run the check, then correct to ۵٪ از ۱۲. The digits and number of signs stayed the same.
3. Try Do not enter and وارد شوید. No warning is expected. The meaning is reversed. Human review is essential.

## API for tools that export aligned segments

Pass one pair at a time. Keep original text unchanged and store only a local ID and codes. CSV adapters expect UTF-8 source,target headers. No CAT vendor plugin or upstream endorsement is implied.

```python
from persianbridge import check_translation, date_status

assert check_translation("5% of 12", "۱۲٪ از ۵") == ["percent_mismatch"]
assert date_status("۱۴۰۵/۰۷/۳۱", "solar_hijri") == "invalid"
assert date_status("۲۰۲۴-۰۲-۲۹", "gregorian") == "valid"
```

Call date_status explicitly on year-first dates with one consistent separator (slash, dot or hyphen). Gregorian validation uses datetime.date. Solar Hijri checks month lengths only. Esfand 30 returns review because leap years require a calendar authority. No automatic calendar selection or conversion. Date comparison in check_translation remains purely structural.

## Manual checklist | فهرست بازبینی

- Check names, identifiers, amounts, currencies, units and who receives each amount. نام‌ها، شناسه‌ها، مبلغ، ارز، واحد و گیرندهٔ هر مبلغ را کنترل کنید.
- Verify the calendar, ordering, minus signs and percentages. تقویم، ترتیب تاریخ، علامت منفی و درصدها را بررسی کنید.
- Read aloud for missing negation, conditions and omissions. منفی بودن جمله، شرط‌ها و حذف احتمالی متن را با خواندن دوباره بررسی کنید.
- Check approved terms and half-spaces in context. اصطلاحات تأییدشده و نیم‌فاصله را در بافت جمله بسنجید.
- Review the final exported file and keep client data private. فایل خروجی را بررسی کنید و اطلاعات مشتری را محرمانه نگه دارید.
