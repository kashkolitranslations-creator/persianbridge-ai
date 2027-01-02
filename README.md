# PersianBridge AI

**0.6.0** · [Installation](docs/INSTALL.md) · [Changes](CHANGELOG.md)

**Offline Persian–English translation checks for translators and software teams.** Compare amounts, dates and references in the browser, or catch renamed placeholders and missing JSON keys in a pull request. A human still needs to check the meaning.

[**Open the reviewer**](https://kashkolitranslations-creator.github.io/persianbridge-ai/) · [فارسی](README.fa.md) · [GitHub Action](https://github.com/kashkolitranslations-creator/persianbridge-check) · [Releases](https://github.com/kashkolitranslations-creator/persianbridge-ai/releases) · [Builds](https://github.com/kashkolitranslations-creator/persianbridge-ai/actions) · [MIT](LICENSE)

| Your task | Start here | What to expect |
| --- | --- | --- |
| Check a translation | [Try a fictional invoice](https://kashkolitranslations-creator.github.io/persianbridge-ai/#batch-title) | Compare £300 with £380. Correct the amount and recheck. Human review stays separate. |
| Protect a software release | [Compare a change with its base](docs/CATALOG.md#compare-with-a-previous-version) | Allow an existing warning and catch a different one even when the count stays the same. |
| Review Persian Fluent files | [Optional Tarahi guide](docs/TARAHI_FLUENT_PILOT.md) | Source checkout with the Fluent extra |
| Review team use | [Private weekly summary](https://kashkolitranslations-creator.github.io/persianbridge-ai/week.html) | Enter totals voluntarily in English or Persian. No document upload or automatic submission. |
| Explore the RTL Observatory | [Filter 825 warnings](https://kashkolitranslations-creator.github.io/persianbridge-ai/observatory.html) | Inspect record IDs, download a filtered CSV and read the [source review](docs/observatory.md). |
| Inspect the earlier study | [Explore 27 catalogues](https://kashkolitranslations-creator.github.io/persianbridge-ai/impact.html) | Inspect pinned revisions and three local reproductions. |

[One-minute demo](https://kashkolitranslations-creator.github.io/persianbridge-ai/demo.mp4) · [Try a team pilot](docs/PILOT.md) · [Word, Excel and XLIFF](#optional-documents) · [Browser benchmarks](https://kashkolitranslations-creator.github.io/persianbridge-ai/results.html) · [Security](SECURITY.md) · [Contribute](CONTRIBUTING.md) · [Changed-only JSON case study](docs/JSON_DELTA_CASE_STUDY.md)

**[Free bilingual translation quality guide: 10 tested examples](https://kashkolitranslations-creator.github.io/persianbridge-ai/translation-quality-guide.html)** — practical examples for professional translators and localisation teams, including two errors the browser checker missed. No registration required.

**[Join the January 2027 community testing initiative](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/7)** — try the ten fictional examples, report useful flags or missed errors voluntarily, and help improve Persian–English translation QA. Campaign reach and adoption are not yet measured.

[January impact report — 2 January checkpoint](docs/IMPACT_2027_01.md): verified upstream contributions, build results, adoption gaps and a limited Arabic feasibility test.

**[Historical real-world Persian translation replay](docs/HISTORICAL_REPLAY.md)** — pinned before/after changes from Scriptor, Open WebUI, Mastodon and Symfony. Three historical field regressions flagged and cleared after repair; 32 blank translations flagged; nine other changes were not detected. Retrospective maintainer-run evidence, not independent adoption or an accuracy estimate.

## External Open Source Contributions

**Five accepted contributions across two independent upstream projects**, verified 2 January 2027. These AI-assisted contributions were authored under the maintainer's GitHub account and merged into the respective upstream repositories.

| Project | Contribution | Merged (UTC date) |
| --- | --- | --- |
| Translate Toolkit | [#6902 · Bilingual CSV review documentation](https://github.com/translate/translate/pull/6902) | 31 Dec 2026 |
| Translate Toolkit | [#6905 · Explicit single-character CSV delimiter](https://github.com/translate/translate/pull/6905) | 1 Jan 2027 |
| Translate Toolkit | [#6909 · Optional UTF-8 BOM export](https://github.com/translate/translate/pull/6909) | 2 Jan 2027 |
| Translate Toolkit | [#6910 · Source and target language codes in TBX](https://github.com/translate/translate/pull/6910) | 2 Jan 2027 |
| Tarahi | [#732 · Persian drawing terminology](https://github.com/baradhili/Tarahi/pull/732) | 2 Jan 2027 |

The [Tarahi maintainer's language-roadmap report](https://github.com/baradhili/Tarahi/issues/282#issuecomment-8300265617) identifies the PersianBridge-associated terminology pass as a model for further native-language reviews. [Tarahi #733](https://github.com/baradhili/Tarahi/issues/733) is an open integration discussion; a read-only pilot is [available](docs/TARAHI_FLUENT_PILOT.md), but maintainer execution and sustained independent use are not confirmed.

[Public evidence and participation guide](https://kashkolitranslations-creator.github.io/persianbridge-ai/community-impact.html) · [Official Toolkit documentation example](https://docs.translatehouse.org/projects/translate-toolkit/en/latest/commands/csv2po.html#examples) · [Reproduce the export workflow](docs/VALIDATION.md#review-a-translate-toolkit-export).

Merged contributions are not verified downstream releases, product endorsements, installations or independent company deployments. We count actual usage separately.

## When a minute becomes a percentage

In one Arabic battery translation, the application supplies two numbers, time and charge. A single remaining field displays the first number as the charge. With one minute left at 81% the local formatting test displayed 1%. We tested candidate corrections for 15 related variants. These are local proposals awaiting language and application review.

[**RTL Observatory**](https://kashkolitranslations-creator.github.io/persianbridge-ai/observatory.html) · [Reproduction and limits](docs/observatory.md) · [Record-level CSV](docs/rtl-review.csv) · [Review guide](REVIEW.md) · [Five-tool comparison](docs/five.md)

The snapshot covers 103,833 eligible pairs from 280 catalogues across 157 repositories. The 825 warnings include plural and notation differences. These counts describe study coverage. They do not measure adoption or confirmed defects.

## Try a change locally

[**Set up pre-commit or GitHub Actions**](docs/START.md) · [Download the Python package](docs/INSTALL.md) · [Example workflow](examples/translation-check.yml)

From a current source checkout with Python 3.10 or newer, run these two checks. CSV requires no extra packages. The first command exits 0 with an inherited warning. The second exits 1 because a different field broke. Comparison mode requires 0.4.0 or newer.

```sh
python catalog.py examples/review-current.csv --baseline examples/review-base.csv
python catalog.py examples/review-regression.csv --baseline examples/review-base.csv
```

[Share a fictional test](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=pilot-feedback.md) · [Report a public integration](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=integration.md) · [How we count use](docs/USAGE.md) · [Maintenance record](docs/MAINTAINER.md)

## What the checker found

[Explore 27 Persian catalogues](https://kashkolitranslations-creator.github.io/persianbridge-ai/impact.html) · [Reproduce the three findings](docs/AUDIT.md) · [Compare a change with its base revision](docs/CATALOG.md#compare-with-a-previous-version)

We checked 12,161 translation pairs. Most of the 185 warnings involved local number formatting. We reproduced three issues in isolation, including a shipping label that returned one space and a date that lost its day and year. This is a maintainer audit of public files. The projects are not counted as users. [Compare the same files with GNU digit handling](docs/AUDIT.md#what-changed-when-we-allowed-gnu-integer-flags).

## A translation bug you can reproduce

A software update can rename a field while preserving its displayed precision. [Compare six examples with Babel](docs/COMPARISON.md), including a real Persian validation error. [Try the 1,000-row dataset](data/README.md) to see which errors the browser catches and where human review is essential. The set includes 50 destination changes that the reviewer misses.

[GitHub Action](https://github.com/kashkolitranslations-creator/persianbridge-check) · [Python package and installation](docs/INSTALL.md) · [Maintenance workflow](docs/MAINTAINER.md)

## For software translators and maintainers

A translated notification can look fluent while replacing `{user}` with `{name}`. Use **Placeholder example** in the [browser](https://kashkolitranslations-creator.github.io/persianbridge-ai/) to see the difference, or run the checker from an active virtual environment in this repository.

```sh
python -m pip install ".[po]"
pb-check examples/fa.json --source examples/en.json
pb-check examples/demo.po
```

[Use the GitHub Action or CLI](docs/CATALOG.md) · [Reproduce the six-project comparison](docs/CATALOG_RESULTS.md) · [See the changed JSON example](examples/fa-mismatch.json)

The browser caught 249 deliberately renamed fields in 249 eligible pairs drawn from six public Persian catalogues. These are controlled tests on public files. The projects have not been counted as users. The command-line check supports translated singular and plural PO entries, paired JSON objects and bilingual CSV. The browser supports text and CSV.

## Try it without installing Python

Open the demo linked above and choose **Try an example**. The source fee of £125.50 has become €152.50. Choose **Show corrected example** or correct both errors manually and check again. Use **فارسی** for the right-to-left interface. Keyboard users can Tab between controls. Clear erases both fields and returns focus to the source.

For a second test, compare `Hearing: 2027/04/08.` with `تاریخ جلسه: ۲۰۲۷/۰۸/۰۴.`. The checker should flag the date. Change the translation date to `۲۰۲۷-۴-۸` and check again. Use the feedback link above to tell us what the demo caught or missed and whether it would fit your review process. Please use fictional text in the pilot and in public reports.

For offline use, choose **Download offline reviewer** in the live demo while connected. Open the saved HTML in your browser later. It can read local CSVs and export findings without a connection.

![Offline review showing the changed amount and currency](docs/review.png)

The browser checks for empty fields and differences in signed numbers, four currency symbols, percentages and year-first dates such as `2027/04/08` or `2027-4-8`. It accepts English, Persian and Arabic-Indic digits. The browser also checks selected written currency names, explicit units and labelled references. The date check compares values and counts. Review date order, ambiguous formats and calendar conversions manually. The checker processes translation text on your device in the browser. It has a separate JavaScript implementation and a 20,000-character limit per field. Use Python for batch and terminology work.

### Review a CSV in the browser

Choose **Try a CSV example** to see switched fees and deadlines, a currency reassignment alongside an amount change, and a missing percent sign. For your own review, choose a UTF-8 CSV with unique headers including `source` and `target`. Put each segment and its translation on the same row. Quoted fields can contain commas and line breaks. The browser accepts up to 2 MiB and 2,000 data rows.

The browser applies the same checks to each pair and shows flagged rows with mismatched source and translation values side by side. Row 1 is the first data record after the headers. **Download CSV report** saves original flagged row numbers and warning codes only. Open any flagged row to try a correction and add a note. The optional **Download handover (.txt)** export includes differing values and notes, which may be sensitive. Edits stay in the tab and do not update the input CSV. Review meaning and any values swapped within a single row manually. The Python workflow also supports preferred terms and repeated-translation checks. To review a Gettext translation exported by Translate Toolkit, open its `po2csv` output directly. [Reproduce the example and browser benchmark](docs/VALIDATION.md#browser-benchmark).

## Python quick start

Use Python 3.10+ in the extracted folder. The core scripts need only the standard library. On Windows try py instead of python.

```sh
python persianbridge.py "يك  كتاب"
python search_glossary.py invoice
python audit_csv.py examples/sample.csv report.csv
python desktop_app.py
```

Expect یک کتاب, an unreviewed invoice entry and two flagged rows. Open the new report next to the original. Row 1 means the first record after the header. Reports contain row numbers and warning codes only. Choose a fresh output filename each time. Desktop requires Tk and a graphical session. If shaping or direction looks wrong in Tk, use the browser.

For installation, create and activate a virtual environment and run `python -m pip install .`. Commands are pb-check, pb-check-files, pb-normalize, pb-search, pb-audit, pb-desktop and pb-doc. Installation may need internet. Processing is offline. The HTML page stays in the source download.

## Read the flags

Use UTF-8 CSV with unique source,target columns. Quote commas and line breaks. Keep row widths consistent.

| Warning | What to inspect |
|---|---|
| empty_source / empty_target | Missing content, including invisible formatting alone |
| number_mismatch | Signs, decimals, leading zeros, grouping and repetition |
| placeholder_mismatch | Changed field names, counts or unnumbered percent argument order |
| date_mismatch | Three numeric components in order, separated by slash, dot or hyphen |
| currency_mismatch / percent_mismatch | Currency or percentage marker added, changed or lost |
| duplicate_target / inconsistent_target | Different sources share a target, or one source has different targets, compared with the first occurrence |
| term_review | A selected source term occurs without its preferred equivalent |

Numbers compare as unordered multisets. Swapping values between people can pass. Decimal commas, fractions, written numbers, ranges, identifiers, abbreviated dates and alternate calendars need manual review. For explicit date validation see the API below. No calendar conversion. Dollar signs are ambiguous and treated separately from USD. Both checkers compare nearby amounts for supported currencies and trailing percentages, preferring direct attachment over whitespace. Ambiguous associations may be missed. Unicode vulgar fractions are compared literally. No exchange rate conversion. Empty checks do not detect omitted clauses. Repeated translations and inflections may be legitimate.

**Terminology.** Use `python search_glossary.py referral --domain healthcare` or supply --path with a custom english,persian,domain CSV. The starter list contains five inherited examples and 120 AI-generated entries. None has professional sign-off. For explicit preferences, make a separate source,target CSV such as `fee,هزینه` under the header and run `python audit_csv.py input.csv new.csv --terms preferred.csv`. Phrase matching is literal after normalization and case folding. No automatic enforcement of unreviewed vocabulary.

## Optional documents

In a Python 3.12 virtual environment run `python -m pip install -r requirements-docs.txt`. Use trusted small files only.

```sh
python documents.py examples/pilot.xlf xliff-review.csv
python documents.py pairs.xlsx excel-review.csv
python documents.py pairs.docx word-review.csv
python documents.py text.pdf extracted.txt
```

For a file picker, run `python desktop_app.py` with Tk installed and choose **Review file**. Select a supported document and a new CSV filename. The report lists numbered rows and warning codes without the input text. Existing reports are never overwritten. The web demo still accepts text and CSV only.

**XLIFF pilot.** Use a plain [1.2 example](examples/pilot.xlf) or a 2.0 file with the standard namespace and version. The reader accepts files and groups containing simple 1.2 trans-units in a body or 2.0 units with segments. Each pair needs a plain source and an optional plain target. A missing target gets a warning. Rows count pairs from 1 in file order across groups and files. No round-trip editing or schema validation. Inline markup, notes, headers, locked segments, extensions with extra elements and DTDs are outside this subset. Limit 10,000 pairs. Confirm the file's language direction yourself.

Use exactly one worksheet with two plain text columns or one simple Word table headed source and target. No formulas, merged cells or tracked changes. Word text outside that table is ignored. PDF output includes the actual text. Only 1–50 unencrypted pages with extractable text are accepted. Verify reading order and characters manually. Scans, complex layouts and OCR are outside scope. Input cap 5 MB, Office declared expansion cap 25 MB. These limits do not make untrusted files safe.

## Development, FAQ and history

- Can this certify a translation? No. Can it translate automatically? No.
- A file already exists? Select another output path. Missing module? Check the interpreter and optional requirements. Unexpected CSV error? Export as UTF-8 comma-delimited text.
- persianbridge.py provides normalization and pair checks. audit_csv.py tracks repeated records and writes reports. documents.py adapts file formats. desktop_app.py uses the Python core. review.html is standalone.
- Run `python -m unittest discover -v`. Document tests skip without optional dependencies. See [developer notes](CONTRIBUTING.md).
- Initial development introduced normalization, CSV review, lookup and Tk. **0.2.0** adds the browser, stronger numerical checks, document adapters, packaging and structured terms. Use the Releases page to confirm published versions.

## Persian–English translation QA resources

[Three-minute demo, date validation API, printable checklist and measured limitations](docs/VALIDATION.md) · [Report a synthetic example](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new/choose) · [Maintenance](ROADMAP.md)

Review unsupported currency names and codes, unit conversions, and ambiguous amounts manually. Prefer explicit spacing around dates and unrelated numbers.

**Project evidence:** [Professional pilot feedback and adoption update](#translator-pilot-feedback) · [Two agency owners’ written statements of intended adoption](#agency-owner-statements-of-support-and-intended-adoption) · [Public catalogue audit: 12,161 translation pairs in 27 catalogues](docs/AUDIT.md) · [Feedback-driven maintenance](docs/MAINTAINER.md) · [Package releases](https://github.com/kashkolitranslations-creator/persianbridge-ai/releases).

## Maintainer statement

As an independent maintainer with limited development resources, I applied to the OpenAI Codex for Open Source programme to accelerate PersianBridge AI’s development.

Receiving six months of ChatGPT Pro would help me improve software reliability, address community-reported issues, expand multilingual accessibility and develop free, practical translation quality-assurance tools for professionals and the wider open-source community.

My long-term commitment is to keep PersianBridge freely accessible and develop it into a dependable resource that benefits translators, translation agencies and software developers worldwide.

## Translator pilot feedback

[**Four new responses and reproducible tests**](docs/PILOT_RESULTS.md) · [Try meaning checks](https://kashkolitranslations-creator.github.io/persianbridge-ai/#batch-title)

Seven colleagues have provided requested feedback across two rounds, including two translation agency owners. The four later written reviews describe AI-assisted exercises on fictional material. The original responses and follow-up trials are documented below and in [Pilot results](docs/PILOT_RESULTS.md).

**Adoption update — 29 December 2026:** The maintainer reports that all seven colleagues, including the two agency owners, have since confirmed that they use PersianBridge regularly. This is a maintainer-reported account of their confirmations, not seven independently verified recurring users or verified agency deployments. The newer confirmations and usage periods, work-document counts and measured time savings have not yet been independently checked. The optional [weekly summary](https://kashkolitranslations-creator.github.io/persianbridge-ai/week.html) is available to capture voluntary, non-confidential totals. [How we count use](docs/USAGE.md).


**Further adoption intentions — 29 December 2026:** In addition to the two agency owners' statements below, the maintainer reports receiving text messages from five colleagues expressing an intention to adopt PersianBridge AI in their professional work and three friends expressing an intention to use the tool. The maintainer reports that all eight gave permission for this anonymised update. The earlier pilot records already include five non-owner colleagues and two agency owners; the newer text-message senders have not been individually matched against those records, so no additional unique-user total is claimed. The original text messages, consent, the friends' professional roles, actual use and measured outcomes have not been independently verified. These are reported intentions, not established adoption or verified active users.

### Agency owner statements of support and intended adoption

**29 December 2026:** Following a request for written confirmation, the maintainer received the following two statements by text message, as reported by the maintainer. They are reproduced as supplied, with the signatories' names omitted in accordance with their authorisation for anonymous publication. Both signatories are among the seven existing pilot respondents. These statements evidence reported professional support and an intention to evaluate and adopt PersianBridge within two agencies; they are not evidence that either agency has completed deployment. The messages, identities, actual start dates, active team-member counts, frequency of use and measured outcomes have not been independently verified.

**Follow-up — 1 January 2027:** The maintainer reports that the same two agency owners have reconfirmed their intention to use PersianBridge independently within their agencies and authorised anonymous publication of this update. Their original follow-up messages have not been reviewed independently. This is a renewed indication of prospective adoption, not confirmation that independent agency use has started, and it does not increase the number of distinct agencies or verified users.

#### Statement 1 — Translation agency owner

> **Professional Statement of Support and Intended Adoption – PersianBridge**
>
> As the owner of a professional translation agency, I am pleased to confirm that I have personally used PersianBridge AI, developed by Ali Kashkoli, and intend to introduce it into our agency’s translation quality-assurance workflow.
>
> Having explored its capabilities, I recognise its potential to support professional translators and proofreaders in identifying inconsistencies, detecting translation errors and strengthening quality-control procedures.
>
> I intend to evaluate its practical effectiveness within our agency’s professional workflow, with particular attention to accuracy, consistency, efficiency and its contribution to the human review process.
>
> I believe PersianBridge AI represents a valuable initiative for the Persian–English translation community, and I fully support its continued development as an accessible, open-source linguistic quality-assurance tool.
>
> I hereby authorise Ali Kashkoli to publish this statement anonymously on the official PersianBridge AI GitHub repository as an expression of my professional support and intended adoption.

— Translation agency owner (name withheld), 29 December 2026.

#### Statement 2 — Translation agency owner and director

> **Professional Statement of Support and Intended Adoption – PersianBridge AI**
>
> As the owner of a professional translation agency, I am pleased to confirm my intention to adopt PersianBridge AI within our agency and introduce it to relevant members of our translation and proofreading team.
>
> I believe that making specialised linguistic quality-assurance technology freely accessible has considerable potential to benefit independent translators, proofreaders and translation agencies, particularly those working with Persian–English language pairs.
>
> I intend to evaluate PersianBridge AI through practical use within our professional workflow, with particular attention to its ability to identify discrepancies, improve consistency and support the accuracy and efficiency of translation reviews.
>
> I am also committed to providing constructive feedback based on our practical experience to help inform future improvements and support the continued development of the project.
>
> I recognise the value of Ali Kashkoli’s contribution to the professional translation community and fully support his efforts to develop an accessible, reliable and practical open-source quality-assurance solution.
>
> I hereby authorise Ali Kashkoli to publish this statement anonymously on the official PersianBridge AI GitHub repository as confirmation of my professional support and intention to adopt the software within our agency.

— Owner and director, translation agency (name withheld), 29 December 2026.

We will distinguish intended adoption from actual use in any future reporting. Voluntary, anonymised [weekly pilot summaries](https://kashkolitranslations-creator.github.io/persianbridge-ai/week.html) may help document practical use once it begins. No client data or identifying information is required.


In the browser, select **Try meaning checks** to compare weekdays, timing, tenant and landlord roles, and permission versus obligation. Reviewers can now test corrections and prepare a handover. The demonstrations use fictional text.

Mehdi Arami, a Persian translator, reported trying both the built-in CSV example and a separate fictional Persian–English CSV. He highlighted numerical discrepancies, dates and reference numbers as risks in translation review.

> I believe it could become a valuable addition to a translator’s quality assurance workflow, improving efficiency without compromising the importance of human linguistic judgement.

— Mehdi Arami, Persian translator, 28 December 2026. Quoted with permission.

A second translator reported trying PersianBridge and highlighted its potential for reviewing longer translations.

> Having an extra tool to help identify discrepancies in numbers, dates and other important details could make the review process much easier, especially when working with larger documents.

— PersianBridge pilot tester, 28 December 2026. Shared anonymously.

Tom Mehri reported trying the translation reviewer and finding it straightforward to use. He said he would use it again.

> I would also confidently recommend it to other Persian–English language professionals as a useful supplementary quality assurance tool.

— Tom Mehri, Persian–English translator, 28 December 2026. Quoted with permission.

### Follow-up tests and changes

On 28 December 2026, the same three colleagues reported a second trial after receiving individual prompts that day. They reviewed fictional examples supplied by the maintainer. These are follow-up exercises. Routine use and independent retesting of the changes below remain unverified. Excerpts appear with permission.

**Mehdi · Invoice reference AB-204 versus AB-240**

> One improvement I would suggest is colour-coded, side-by-side highlighting of discrepancies to make reviewing longer documents even more efficient.

The browser now highlights complete labelled invoice IDs in separate, colour-coded source and translation columns.

**Adam · Returned and accepted form counts reversed**

> One feature I would particularly welcome in future versions is a contextual warning when identical numerical values appear in a different sequence or are associated with different meanings. This would be especially useful when reviewing complex administrative, financial and legal documents.

A new prompt shows the two number sequences. The reviewer must still match values to their roles. A valid change in word order can trigger the same prompt.

**Tom · Missing negative in a £45 refund clause**

> One improvement I would love to see is a dedicated warning for potentially missing negations, particularly in contractual, financial and legal texts.

The browser now prompts for review when it detects a negative expression on only one side of a Persian–English pair. It also recognises £45 and ۴۵ پوندی as matching in this example.

[Try the three examples and three corrections](examples/follow-up.csv) · [See results and false warnings](docs/VALIDATION.md#follow-up-browser-checks)
