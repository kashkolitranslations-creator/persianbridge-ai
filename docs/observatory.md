# PersianBridge RTL Observatory

[Open the dashboard](https://kashkolitranslations-creator.github.io/persianbridge-ai/observatory.html) · [825 review records](rtl-review.csv) · [Source manifest](rtl-results.csv) · [Study design](rtl-study.md)

30 December 2026 · Static study · Python CLI and local render tests

We replayed 280 catalogues using their SHA-256 digests. All five warning counts agreed for each file. One record represents one warning on an eligible pair, numbered from 1 within the catalogue. Plural indices start at zero. Each record has one rule-based assessment. Targeted source and rendering checks follow below. This is not individual native-speaker validation. Counts measure a sample of public files, not installations, endorsements or bugs fixed upstream.

| Assessment | Records | Interpretation |
|---|---:|---|
| plural | 629 | A number or field is omitted in an early plural form. The wording may already express it. Check grammar and caller before editing. |
| pairing | 95 | Explicit direction controls cross boundaries or are unpaired under a strict stack check. A paragraph boundary can terminate formatting. Inspect rendering first. |
| alternate | 38 | An integer absent from the singular source occurs in the alternate source form. Verify the actual argument list. |
| interval | 30 | Multi-unit calendar labels lose variable components in isolated format tests. See below. |
| battery | 15 | Five messages with three variants each bind charge to a time argument in a local reproduction. |
| override | 9 | An explicit direction override may be deliberate. This label takes priority over pairing. |
| notation | 6 | Signed decimal notation or explicit first-argument numbering changed. No numeric loss demonstrated. |
| multi | 3 | Multiple counts absent in Arabic Evolution messages. Check whether the values can vary independently. |

## Battery indicator

[GNOME Applets source](https://github.com/GNOME/gnome-applets/blob/65c0b41b595ae69bb41c2ef016f0294a9acc8203/gnome-applets/battstat/battstat-applet.c#L334-L359) and [low-battery message](https://github.com/GNOME/gnome-applets/blob/65c0b41b595ae69bb41c2ef016f0294a9acc8203/gnome-applets/battstat/battstat-applet.c#L532-L541) pass a duration first and the battery percentage second. The Arabic file at that revision matches the study digest. In five groups the first three variants retain just one unnumbered integer conversion next to a percent sign. With 1 minute and 81 percent, the isolated formatter prints 1 percent. Each test used 37 and 81 as different charge values. The proposed Arabic labels retain both arguments in order. All 15 proposed variants preserved the two values in local GNU formatting checks. We did not run the desktop application.

## Calendar alarms

[GNOME Calendar source](https://github.com/GNOME/gnome-calendar/blob/bb8fde46c4689a01567b46e4c8ed61236875cbcf/src/gui/event-editor/gcal-alarm-row.c#L74-L176) combines days, hours and minutes using nested plural calls. Ten Arabic entries have three forms each with no numeric fields for two or three independent values. Changing the first value from 7 to 9 left each string unchanged when formatted directly. The candidate retains a positional field for every unit. All 30 changed with this probe. Some indices may be unreachable. Verifying actual runtime selection and wording is a separate step. These are format-level findings, not 30 confirmed user-facing faults.

## Reproduce locally

Use Python 3.10+ with polib 1.2.0. Supply local PO files matching the manifest. The audit scripts in the repository do not fetch or execute translations.

    python -m pip install ".[po]"
    python rtl_review.py snapshots review-copy.csv
    python rtl_candidates.py snapshots/gnome-applets.ar.po applets-proposed.po
    python rtl_candidates.py snapshots/gnome-calendar.ar.po calendar-proposed.po

The first command after installation requires all manifest snapshots. The two candidate commands are independent. Each requires its exact source digest and a new destination. Compare the candidate and the original locally. Serialization can change line wrapping. Keep the original licence and translator credits. Do not submit or deploy these candidates without native-language and application review. The published ledger contains record identifiers, language, category and assessment only.
