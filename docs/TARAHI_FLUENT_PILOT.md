# Optional Persian Fluent review pilot (Tarahi #733)

Experimental, AI-assisted, read-only prototype for
[Tarahi's integration discussion](https://github.com/baradhili/Tarahi/issues/733).
Not part of a stable release, not an installed integration, and not a replacement
for Tarahi's existing Fluent/Rust validation or a native-language review.

## Try locally

Use a separate checkout of this PersianBridge preview branch and Python 3.10+.
In a virtual environment, install the optional parser once:

```sh
python -m pip install fluent.syntax==0.19.0
```

From the PersianBridge checkout, point the tool to a local Tarahi checkout:

```sh
python -m tools.fluent_review /path/to/Tarahi/locales/en/app.ftl /path/to/Tarahi/locales/fa/app.ftl
python -m unittest -v test_fluent_review
```

Add `--show-ids` only for public catalogues if you want to locate prompts.
By default only summary counts and warning codes are printed, not text, paths
or message IDs. No file is rewritten, no network access occurs during scanning,
and no credentials or API keys are needed. Exit 0 means the scan completed
(regardless of heuristic prompts); exit 2 means invalid input or missing parser.
This is advisory, not a proposed required CI gate.

## Reproduced on Tarahi

Upstream revision: [81e6aca](https://github.com/baradhili/Tarahi/commit/81e6aca872d89d314bc0edee29d66ae6c22ccf65).
The source English and target Persian app.ftl blob hashes were checked against
GitHub. Also repeated on [draft PR 732's amended head](https://github.com/kashkolitranslations-creator/Tarahi/commit/188b89d931a001d81288181bc54bb2e863efce8e).

Both catalogues produced the same summary:
- 1,252 paired message/attribute patterns.
- 1,076 fully literal pairs; 176 complex pairs skipped for text checks.
- Three number-review prompts, all legitimate numbers written as Persian words:
  2D shape, 2-prong and 1-D endpoints. None is a confirmed error.
- No missing/extra patterns or variable-name-set or bidi prompts.
- 14 focused unit tests passed locally, including malformed input, duplicate
  keys, attributes/terms, digit equivalence, variable names and privacy of output.
- In a disposable copy only, changing the Persian rotation label from 90 to 80
  produced exactly one additional prompt for that ID. No injected change was
  published in Tarahi.

## Boundaries and next step

Fluent is parsed with its own AST parser, not a brace regex; the existing
PersianBridge number comparison and bidi-control checks are reused. Only wholly
literal patterns are checked for numbers and direction controls; selectors,
references, functions and other placeables are skipped for those checks. Variable
name sets are compared conservatively, not occurrences or selector branches.
The tool cannot judge number words, semantic equivalence, terminology, plural
rules, visual RTL behavior, runtime correctness or the correctness of every
translation. A zero-prompt report does not prove translation quality.

Tarahi already has resource/key and UI checks. Keep them authoritative. For now,
the suggested next step is simply for the owner to decide whether a one-off
offline review is useful. No dependency, changed workflow, or required CI gate
is proposed for Tarahi. If requested, the next iteration can focus on a short
terminology glossary or changed-only reports.
