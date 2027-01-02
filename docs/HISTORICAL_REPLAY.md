# Historical Persian translation replay — 2 January 2027

**Retrospective, maintainer-run, AI-assisted case series, not an independent evaluation or an adoption claim.** We held the published PersianBridge v0.6.0 scanner fixed and replayed four upstream changes that were made by other developers. Unlike injected-error examples, their before/after text came from actual public history. We selected these four commits after a targeted search for Persian translation fixes, not through random sampling.

## Results

| Change category | Changed Persian rows | Flag before → clear after | Clear both |
| --- | ---: | ---: | ---: |
| Missing or renamed dynamic field (three distinct upstream issues) | 3 | 3 | 0 |
| Empty translations subsequently filled (16 plural pairs, not independent bugs) | 32 | 32 | 0 |
| Shared invalid placeholder syntax in English and Persian | 2 | 0 | 2 |
| Contextual bidirectional display corrections | 5 | 0 | 5 |
| Nonempty English target replaced by Persian | 1 | 0 | 1 |
| Reviewed Persian wording | 1 | 0 | 1 |
| **Total** | **44** | **35** | **9** |

All 44 changed Persian text rows in the chosen catalogue files had matched source/target values on both sides. There were no missing-pair exclusions. All 44 corrected rows were clear in the configured structural scan. Of 3,303 unchanged nonempty paired rows, four generated structural warnings at both revisions; these have **not** been adjudicated and cannot be called false positives or true defects. These are not accuracy, precision or recall estimates: the sample is small, selected and clustered. Empty translations are coverage gaps and the applications may fall back to English; do not count those 32 rows as bugs prevented.

## Provenance and observations

- [Scriptor, 18 November 2026](https://github.com/AmirrezaFarnamTaheri/Scriptor/commit/87d03edf65f3446011ccc48e0aa067703fa74eab): the upstream fix describes a dropped pending-approval count in `tasks.google.pushResult`. PersianBridge flagged that old row as `placeholder_mismatch` and cleared the repaired row. Two other rows had incorrect single-brace syntax in both English and Persian, so a signature comparison could not detect the shared error. Scriptor's own syntax-aware tests are necessary.
- [Open WebUI, 22 September 2026, PR #30329](https://github.com/open-webui/open-webui/commit/845b791609c9df26763a59cfe3b7147a130f4816): an actual prompt variable `{{topic}}` had been replaced by prose. The old row flagged; the repaired row cleared. All 32 previously blank counter translations flagged `empty_target` before and cleared after. This project's [i18next configuration](https://github.com/open-webui/open-webui/blob/845b791609c9df26763a59cfe3b7147a130f4816/src/lib/i18n/index.ts) sets `returnEmptyString: false`; the adapter uses the literal English key when the English resource value is blank, stripping the paired plural suffix for comparison. This is a structural offline comparison, not a runtime test.
- [Mastodon, 28 May 2017, PR #3380](https://github.com/mastodon/mastodon/commit/b619362a361d71d369ed922bea723953c4a643d5): two field names within `onboarding.page_three.search` were translated, breaking the expected field names. The old row flagged and the repaired row cleared. Five other changes added directional controls for context-sensitive rendering; the existing balanced-control checker cannot establish their necessity. One nonempty English target was translated; it cleared both times. Scope is the frontend JSON only; the separate Rails YAML file is outside the study.
- [Symfony, Validator, PR #71200](https://github.com/symfony/symfony/commit/4ef7545545af80b66576f39a5afabaa4eac28c36): the upstream review changed one translation's wording; that row cleared before and after. A review marker was also removed from an unchanged translation and is not a text change. This is a human wording review, not a proven structural defect.

Additional candidate fixes were screened, including Carbon's [Persian ordinal formatting repair](https://github.com/CarbonPHP/carbon/commit/269538494). The PHP locale's runtime colon-prefixed variable is outside this paired JSON/XLIFF study; no detection or adoption claim is made for it.

## Reproduce

The [manifest](historical-replay/manifest.json) pins all 14 input Git blobs and all four scanner source blobs; the [runner](historical-replay/replay.py) refuses changed input or engine bytes. It reads local files or uses `git show` on local clones; it does not execute upstream repositories, send data, require API keys, or fetch data itself. Full third-party catalogues and their prose are not redistributed here. Public results identify changed units by SHA-256 of their key tuple. Check the upstream licence before redistributing derived input fixtures.

From a PersianBridge repository checkout containing this report, use a shell with Git and Python 3.10+:
```sh
git worktree add --detach ../pb-stable 0139ce0bc435d3cb5019b755f1b9187dc94709c7
mkdir -p ../pb-historical-upstreams
git clone --filter=blob:none --no-checkout https://github.com/AmirrezaFarnamTaheri/Scriptor.git ../pb-historical-upstreams/scriptor
git clone --filter=blob:none --no-checkout https://github.com/open-webui/open-webui.git ../pb-historical-upstreams/open-webui
git clone --filter=blob:none --no-checkout https://github.com/mastodon/mastodon.git ../pb-historical-upstreams/mastodon
git clone --filter=blob:none --no-checkout https://github.com/symfony/symfony.git ../pb-historical-upstreams/symfony-validator
python -B docs/historical-replay/replay.py --engine-dir ../pb-stable --git-root ../pb-historical-upstreams > replay-output.json
```

The commits and their first parents must be available in the corresponding local clones; if not, fetch the required refs. Partial clones may retrieve missing blobs through Git. The executed study used `--input-dir` with all 14 Git-blob-verified files retrieved from the upstream commit and first parent, not the clone-bootstrap commands. The runner uses the pinned release's `catalog._scan` with `rtl=True, check_numbers=True` for both snapshots, without changing the engine. XLIFF 1.2 is read as text-only source/target pairs; it is not a claim of native catalogue-format support in pb-check. The supplied output is [results.json](historical-replay/results.json); two separate local runs matched byte for byte. Any findings on corrected or unchanged strings require human review.

The 3/3 historical field-regression results demonstrate a narrow, reproducible practical use case. The nine undetected changes show where project-specific checks and human review are indispensable. These OSS developers did not use or endorse PersianBridge in the commits cited. No upstream fix, independent installation, usage count, grant decision or new release is claimed.
