# Persian–English QA • evidence and limits

From the repository root run `python benchmark.py` (Python 3.10+, standard library). Inspect [the 34 original synthetic rows](../examples/benchmark.csv) under the project MIT licence. The script applies two explicit term preferences, Book → کتاب and I go → می‌روم. The latter is an editorial spacing choice. Label 1 means an intended error under these conventions. Each pair is scored once. Any flag counts as a positive, even if it identifies the wrong reason. No external data, random sampling, or network.

| Python check_translation | TP | FP | TN | FN | Precision | Recall | False positive rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 418bcdf | 11 | 2 | 14 | 7 | 84.6% | 61.1% | 12.5% |
| Context checks | 14 | 2 | 14 | 4 | 87.5% | 77.8% | 12.5% |

Precision = TP / flagged. Recall = TP / 18 errors. False positive rate = FP / 16 correct pairs. To reproduce the baseline copy benchmark.py and examples/benchmark.csv into a clean checkout of 418bcdf and run the same command. Keep both files unchanged.

The new detections are swapped, misbound and percent. Both versions warn about spelling out two and rearranging date components for a different locale. Both miss a value assigned to the wrong person, lost negation, a changed unit and a changed letter identifier. This is a development set written alongside the fixes. It overrepresents known cases. Scores cannot be extrapolated to real documents or the browser. Independent blind tests with reviewed labels are still needed.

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
