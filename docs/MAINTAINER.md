# Maintaining PersianBridge

[Ali Kashkoli](https://github.com/kashkolitranslations-creator) · Persian–English interpreter and translator · Primary maintainer

I maintain PersianBridge to help reviewers compare figures, references and software variables across writing systems. A warning is a reason to check the original. Human reviewers remain responsible for meaning. Development and testing have used AI assistance.

## Evidence trail

| What prompted the work | What a reviewer can inspect |
| --- | --- |
| Three colleagues tested the reviewer again on the same day | [Their requests](../README.md#follow-up-tests-and-changes) and [resulting changes](https://github.com/kashkolitranslations-creator/persianbridge-ai/commit/fc69d8ca4f183a48e2c3e708729e2887e1ec78f7) |
| Software messages can lose fields | [Placeholder implementation](https://github.com/kashkolitranslations-creator/persianbridge-ai/commit/661fee3af0ad892d2c47bbf1fb092f34b0ba6cb8) and [reproducible tests](CATALOG_RESULTS.md) |
| One unmodified Persian translation introduced a field | [Isolated reproduction and local correction](CASE.md) |
| Plurals and our own labels need repeatable checks | [Plural tests](../test_plural.py) and [interface check](../tools/check_interface.cjs) |

## Public work

[Commit history](https://github.com/kashkolitranslations-creator/persianbridge-ai/commits/main/) · [Builds](https://github.com/kashkolitranslations-creator/persianbridge-ai/actions) · [Releases](https://github.com/kashkolitranslations-creator/persianbridge-ai/releases) · [Contributing](../CONTRIBUTING.md)

Please report problems with fictional examples. Describe the expected result, what happened, and the interface used. Future work includes testing more plural conventions, checking warnings on independently labelled examples, and improving accessibility with assistive technology users. Public benchmark files do not establish external use.

## A Codex-assisted maintenance cycle

A local comparison with Babel surfaced a missed rename in a formatted Python field. Codex helped isolate the defect, create failing cases, update the Python and browser checks and compare the results. The maintainer owns the release decision. No user documents or credentials are required.

1. Reproduce the mismatch with the two fictional precision CSVs in examples. Record the original behaviour and a matching control.
2. Run the Python precision tests and the browser challenge suite. Keep the accepted formatting subset explicit. Test literal percent signs and valid argument reordering.
3. Review the proposed changes, including the [comparison](COMPARISON.md) and known misses. CI records the test results. A failed structural check should be investigated, while linguistic judgements remain with the human reviewer.
4. Check the wheel and source archive, install the wheel into an empty environment and compare the release against the browser and CSV examples. Publish reviewed files and record the exact commit.

For a pull request in another project, configure the [catalogue check](CATALOG.md) against a fixed path on changes to your translations. The job needs only read access to public examples. No external model calls, paid service, access token or automatic code edits are needed to run the checks.
