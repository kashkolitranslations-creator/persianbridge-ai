# A five-minute Persian–English review

Use fictional text only. Participation is optional. Never share client files, excerpts, names or screenshots.

## First review

1. Open the [browser reviewer](https://kashkolitranslations-creator.github.io/persianbridge-ai/#batch-title). Try the built-in CSV and inspect the warnings. Compare the source and translation yourself.
2. Decide which warning you would act on. If the checker missed something or wasted time, describe it in one sentence.
3. For a team pilot, ask one reviewer to repeat the task on another day. Record the number of people separately from the number of sessions.

## Another day

Save [pilot.csv](../examples/pilot.csv) using GitHub's **Download raw file** button and open it in the CSV reviewer. You can also try the [same examples in XLIFF](../examples/pilot.xlf) with the [desktop reader](../README.md#optional-documents). Review every line yourself before opening the answer key.

<details>
<summary>Answer key and known limitation</summary>

| Row | What to look for |
| --- | --- |
| 1 | The same £75 appears in two digit scripts. No warning is expected. |
| 2 | 12 became 21. Look for a number warning. Change ۲۱ to ۱۲ and check again. |
| 3 | The Persian text says the item is refundable. It should say قابل استرداد نیست. The browser now prompts for a negation check on this example. The desktop reader still misses it. Always review the meaning yourself. |

</details>

## Give feedback

Reply privately to the person who invited you, or use the [public feedback form](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=pilot-feedback.md) for a fictional example. Public GitHub posts show your account name.

- What did you try, on which day and with which version or interface?
- Which row was useful, missed or flagged incorrectly? What did you expect?
- If you came back, was it for this exercise or for a task you chose yourself?
- Which part would you change or stop using?

Please keep criticism in the report. A second exercise is a follow-up test. Use in an ongoing workflow should be recorded separately. Private feedback stays private unless you explicitly agree to publication.
