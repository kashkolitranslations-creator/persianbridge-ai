# Optional Persian Fluent review for Tarahi

This local, AI-assisted integration builds on [the original pilot](https://github.com/kashkolitranslations-creator/persianbridge-ai/commit/e235ebac16f6aa9420153e82fd8b870218a1d6f5) for [Tarahi #733](https://github.com/baradhili/Tarahi/issues/733). It needs no change to Tarahi. Run Tarahi’s native Fluent and Rust checks as usual.

## Run from a checkout containing this feature

Use Python 3.10+ in a fresh virtual environment. The released 0.5.0 wheel predates this command. Use the [v0.6.0 tagged source](https://github.com/kashkolitranslations-creator/persianbridge-ai/tree/v0.6.0) or a compatible current checkout.

~~~sh
python -m venv .venv
. .venv/bin/activate  # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install '.[fluent]'
python -m pip show persianbridge-ai  # Expect 0.6.0 for this checkout
pb-fluent ../Tarahi/locales/en/app.ftl ../Tarahi/locales/fa/app.ftl
~~~

Scanning is offline and read-only. Supply two UTF-8 files up to 5 MB each. Exit 0 means review completed, even with prompts. Exit 2 means the review could not run. Check the optional parser, paths, file sizes, duplicate keys and syntax.

For public catalogues, append `--show-ids` to locate up to 100 prompts. Find the ID in both files and review the surrounding text. For example, `open-2-prong` uses دوشاخهٔ باز, which spells the number in words. Keep valid wording. Check changed digits against the original, compare variable names and inspect unexpected direction controls before editing.

برای بازبینی، شناسهٔ پیام را در هر دو پرونده پیدا کنید. هشدار عددی همیشه به معنی خطا نیست. مثلاً در «دوشاخهٔ باز» عدد با حروف نوشته شده است. ابزار پرونده‌ها را تغییر نمی‌دهد. برای پرونده‌های محرمانه از نمایش شناسه‌ها خودداری کنید.

The scanner compares message, term and attribute presence and variable name sets. It checks numbers and direction controls only on fully literal pairs. Selectors, references and other placeables count toward skipped text checks. Repeated variables, branch semantics, terminology, visual layout and translation quality still need human review.

## Reproduce the benchmark

Download the public fixtures once from the pinned upstream and the [historical #732 candidate](https://github.com/baradhili/Tarahi/pull/732). Use an empty directory for the downloads. Run these commands at the checkout root.

~~~sh
sample=$(mktemp -d)
root=https://raw.githubusercontent.com/baradhili/Tarahi/81e6aca872d89d314bc0edee29d66ae6c22ccf65
draft=https://raw.githubusercontent.com/kashkolitranslations-creator/Tarahi/188b89d931a001d81288181bc54bb2e863efce8e
curl -fsSL "$root/locales/en/app.ftl" -o "$sample/en.ftl"
curl -fsSL "$root/locales/fa/app.ftl" -o "$sample/fa.ftl"
curl -fsSL "$draft/locales/fa/app.ftl" -o "$sample/pr.ftl"
python tools/benchmark_fluent.py "$sample/en.ftl" "$sample/fa.ftl" "$sample/pr.ftl"
~~~

The offline benchmark prints SHA-256 digests and five timings per pair including reads, parsing and comparison. Each pair should yield 1,252 patterns, 1,076 literal and 176 skipped for text checks. All three expected prompts involve Persian words for numbers in 2D, 2-prong and 1D labels. Temporary copies test a rotation change from 90 to 80, a variable rename, a balanced direction override and equivalent digits. Timings depend on hardware. These cases measure specific checks on the pinned inputs.

## Current upstream checkpoint — 2 January 2027

[Tarahi #732](https://github.com/baradhili/Tarahi/pull/732) is merged, and the [maintainer's roadmap report](https://github.com/baradhili/Tarahi/issues/282#issuecomment-8300265617) identifies its terminology pass as a model for language reviews. The optional scanner integration remains an open discussion in #733.

A maintainer-side local evaluation of PersianBridge v0.6.0 scanner source (Fluent parser 0.19.0) on Tarahi revision [71f94ad4](https://github.com/baradhili/Tarahi/commit/71f94ad4) paired 1,286 patterns, with 1,109 literal pairs and 177 complex pairs skipped for text checks. Three numeric prompts were valid number words; no confirmed defect was found by this scan. A separate deliberately altered copy with a 90-to-80 rotation label produced a warning. This was not an independent deployment, a full translation audit, or proof of native-language quality.

For a one-off independent evaluation, run the command above against your own public checkout, inspect prompts in both files, and record the exact revisions, command, exit status and confirmed findings (including zero). Share only public-repository evidence if you wish; keep the scanner advisory and retain native tests. There is no need to change Tarahi's build or add a dependency before the maintainer decides whether this fits.
