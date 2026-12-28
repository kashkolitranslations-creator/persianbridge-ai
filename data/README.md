# English–Persian challenge set

[Download the CSV](https://raw.githubusercontent.com/kashkolitranslations-creator/persianbridge-ai/main/data/persian-challenges.csv) · [Generator](../tools/make_challenges.py) · [MIT licence](../LICENSE)

This original, AI-assisted development set contains 500 English prompts, each paired with a matching Persian version and a deliberately changed version. The 1,000 unique bilingual pairs are synthetic. No client text, colleague correspondence or third-party catalogue is included. They have not been independently annotated by professional linguists. Template reuse and development on these examples limit generalisation.

Each UTF-8 CSV row has a stable id, an expectation (valid or error), a category, source and target. Each category contributes 50 errors and 50 controls. The filename and IDs are public. Keep labels and IDs out of any model input. For evaluation, keep the two rows for one prompt together and split by template family to limit leakage.

| Category | Intended change | Targeted detections | Clear controls |
|---|---|---:|---:|
| number | Fee changed by £10 | 50/50 | 50/50 |
| currency | Currency name substituted | 50/50 | 50/50 |
| date | Day shifted by one | 50/50 | 50/50 |
| reference | Letter changed in a reference | 50/50 | 50/50 |
| unit | Different measurement unit | 50/50 | 50/50 |
| field | Python variable renamed, width or precision retained | 50/50 | 50/50 |
| weekday | Day of week changed | 50/50 | 50/50 |
| timing | Before and after reversed | 50/50 | 50/50 |
| negation | Event affirmed or denied | 50/50 | 50/50 |
| destination | Different place, e.g. library becomes laboratory | 0/50 | 50/50 |

Run these commands in a trusted checkout with Python 3.10+ and Node.js 20+.

~~~sh
python tools/make_challenges.py
git diff --exit-code -- data/persian-challenges.csv
node tools/check_challenges.cjs
node browser_benchmark.cjs review.html data/persian-challenges.csv
~~~

The first Node script requires the intended warning for every supported change and no warning on matching controls. It records the current destination limitation as an expected miss. Revisit that expectation when adding destination support. The second script lists misses and false alerts and counts any warning as a detection. These are browser results. The structural CLI has narrower scope. The separate 1,000-case placeholder matrix is a different test.
