# From feedback to a testable change

28 December 2026 · [Try the browser reviewer](https://kashkolitranslations-creator.github.io/persianbridge-ai/#batch-title) · [Check the test cases](../tools/check_context.cjs)

Two translators and two agency owners responded to an invitation from the maintainer. All four described AI-assisted evaluation of fictional material. The invitation disclosed the planned open-source programme application and requested candid criticism. Their personal assessments concern the earlier build. The checks below are the maintainer’s retests. We have no confirmation of team deployment or independent verification of this update.

## Reproduce the changes in a minute

1. Select **Try meaning checks** under **Review a CSV**. Four of eight rows should be flagged. Rows 5–8 are matching controls for rows 1–4.
2. Open the first flagged row. Replace its translation with **مستأجر می‌پردازد.** and select **Recheck translation**. One row should now be clear on recheck. This changes only your local trial.
3. Add a fictional note and mark the row reviewed. Edit the proposed correction again. The mark should reset until the new version has been checked.
4. **Download CSV report** still exports the original row numbers and warning codes. For a handover, explicitly select the separate text report. It includes warning explanations, differing values, review marks, notes and recheck outcomes. It can contain sensitive material. Clear the review after use.

| Original | Example translation | What to check |
| --- | --- | --- |
| The tenant pays. | موجر می‌پردازد. | Which party pays? |
| You may withdraw. | باید انصراف دهید. | Is withdrawal optional? |
| Closed on Friday. | شنبه تعطیل است. | Is the day correct? |
| Call before the meeting. | پس از جلسه تماس بگیرید. | When should the call take place? |

The browser compares single recognised cues in each language. It cannot reason about an entire contract or appointment. Ambiguous cases, multiple events, omitted terms and paraphrases may escape detection. A review mark records a local choice. It does not certify correctness or prove a second person reviewed anything. The original CSV remains unchanged.

## How we checked the update

Run these commands in a trusted checkout with Node.js and Git. The first run against the previous release should fail the new mismatch assertions.

```sh
git show v0.2.0:review.html > /tmp/persianbridge-previous.html
node tools/check_context.cjs /tmp/persianbridge-previous.html
node tools/check_context.cjs
node tools/check_interface.cjs
```

| Development set | v0.2.0 | Updated browser |
| --- | ---: | ---: |
| Targeted prompts on 10 constructed mismatches in both directions | 0/20 | 20/20 |
| No warnings on 20 matching translations and 10 guard cases | 30/30 | 30/30 |

These examples informed development. The two directions reuse the same content. The numbers cannot estimate general translation accuracy. Existing [browser benchmarks](VALIDATION.md) still include false warnings. [Browser smoke tests](../browser_checks.py) also exercise corrections, language switching, report contents and clearing. The new language prompts apply to the browser and its CSV reviewer only.

## Personal endorsements

The following quotations and attributions are reproduced with permission. Roles and experience are self-reported. Statements about future use describe intent.

### Elnaz — Professional Translator, 20 years of experience

> “With 20 years of professional translation experience, I consider PersianBridge AI a valuable and promising open-source resource for English–Persian translation quality assurance. Its simplicity, practical numerical verification capabilities and transparent approach to human oversight make it a worthwhile addition to the professional translator’s toolkit. I strongly support its continued development and wider adoption.”

### Farhad — Professional Translator, 20 years of experience

> “With 20 years of professional translation experience, I consider PersianBridge AI a valuable and highly promising addition to the English–Persian translator’s professional toolkit. Having personally used the software, I particularly appreciate its accessibility, practical functionality and potential to prevent costly translation and localisation errors. I would confidently use it again, recommend it to fellow language professionals and strongly support its continued development and wider adoption.”

### Behtash — Translation Agency Owner

> “As a translation agency owner, I recognise the genuine commercial and operational value of PersianBridge AI. I would confidently incorporate it into my own agency’s regular quality assurance workflow and use it on an ongoing basis. Its practical approach to bilingual verification makes it a valuable resource for professional translation teams, and I strongly support its continued development and wider adoption.”

### Raha Tohidi — Professional Translation Agency Owner

> “Having personally used PersianBridge AI on multiple occasions, I can confidently recommend it as a valuable professional translation quality assurance tool. As a translation agency owner, I would certainly incorporate PersianBridge into my agency’s regular pre-delivery review process. Its ability to identify potentially consequential discrepancies, combined with its accessibility and ease of use, makes it a practical and worthwhile resource for professional translation agencies. I strongly support its continued development and wider adoption.”
