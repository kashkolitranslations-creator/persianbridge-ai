# Trying PersianBridge in a real workflow

[Browser reviewer](https://kashkolitranslations-creator.github.io/persianbridge-ai/) · [Software checks](CATALOG.md) · [Catalogue audit](AUDIT.md)

## Translators and agencies

Try the [fictional example](PILOT.md) first. Stop if the checker does not suit your process. Use only approved tools for actual work. Always have a person check meaning.

After seven completed days, the optional [private weekly summary](https://kashkolitranslations-creator.github.io/persianbridge-ai/week.html) turns totals into a reply for your own review. Open it in English or فارسی. You can also open the raw week.html file offline. No account or analytics are involved. The page does not read your review, count documents or send your reply. Closing it discards unsaved entries.

- Enter one set of totals per team and period. Count each distinct person and work document once, even across multiple reviewers and repeat checks.
- Exclude demos and test material. Keep confirmed discrepancies separate from false alarms and unresolved warnings. Leave unknown counts blank. A known zero is useful.
- Only authorised people should share a summary, privately, with their original contact. The default answer to anonymous grant use is no. Public use requires separate permission. Omit any details that could identify a client.

## Software maintainers

Try the Action in a disposable workflow with a public example. See [the integration guide](https://github.com/kashkolitranslations-creator/persianbridge-check#try-it). Compare a known issue with a new one at the same total. Check the specific warnings and the input coverage before deciding to require the workflow. If the diagnosis is wrong, a minimal fictional example is useful.

If your project is public you can [share an integration](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues/new?template=integration.md). Include a commit or workflow link that others can inspect. Never put agency summaries or confidential logs on GitHub.

## How we interpret evidence

| Observation | What it establishes |
| --- | --- |
| Local reproduction with a public catalogue | Behaviour of a message in the tested environment |
| Invited feedback or trial | Experience reported by the participant |
| Team totals with dates | Self-reported use for that period, subject to permission |
| Independent public workflow and a completed run | Verifiable integration at that revision |
| Repeated runs on distinct real changes | Evidence of continuing use in that repository |

We separate maintainer demonstrations, automated builds, forks, mirrors and invited trials from independent projects. A merged translation fix is a contribution. It does not mean the recipient installed PersianBridge. The same team reporting twice is still one team. We do not infer user counts from clones or stars.
