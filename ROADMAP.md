# First 90 days • proposed work

Every week review safety reports privately first, then reproductions, false negatives and false positives. Search for duplicates. Label impact, responsible reviewer and next check. Test fixes against the original failure and a valid control. Review dependencies and CI failures before merging. Publish only synthetic cases.

| Week | Work and decision |
|---|---|
|1|Observe five voluntary first runs if available. Record time to first warning and friction.|
|2|Have bilingual reviewers independently label unseen cases. Record disagreements.|
|3|Check VoiceOver and keyboard paths. Fix blocked controls first.|
|4|Audit document rejection and dependency pins. Consider a preview only after clean installs and green CI.|
|5|Review amounts next to ranges, dates and abbreviations. Retain controls.|
|6|Test CAT exports with synthetic bilingual segments. Require a second workflow before expanding formats.|
|7|Review glossary provenance by domain. Keep unsupported entries unreviewed.|
|8|Measure elapsed time and peak memory for 100, 1000 and 10000 synthetic pairs. Compare on the same host.|
|9|Resolve Python and browser discrepancies. Document remaining differences.|
|10|Invite a newcomer to follow setup. Remove any unclear steps.|
|11|Review accessibility findings and date limitations with users.|
|12|Repeat clean wheel installation, document audit and benchmark. Triage regressions.|
|13 (days 85–90)|Publish limitations and change history. Tag only if reviewed, CI passes, critical bugs are resolved and installation works on supported platforms.|

Contributors can describe a mistake in Persian or English without writing code. Maintainers should obtain permission before adapting feedback, credit genuine authors, review licensing, explain declines and close with a tested result. For security reports follow SECURITY.md.
