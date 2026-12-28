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
