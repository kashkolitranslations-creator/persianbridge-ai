# PersianBridge 0.5.0rc1 | Local preview
[Read the 157-repository study and preview command guide](docs/rtl-study.md)

English source only. Use trusted synthetic files. This is a rules-based second check. Human reviewers decide meaning, name variants, clinical terminology and legal usage.

## Install
Python 3.10+ in a fresh virtual environment. From this preview checkout run

    python -m pip install ".[review]"
    pb-review --lang fa --domain legal examples/review-legal-preview.csv


The sample should show term_review for record 1 and exit 1. Exit 0 means no flags, 2 means an input or setup error. JSON includes counts and warning codes only. Use --terms glossary.csv and --names names.csv with UTF-8 source,target headers for approved project-specific equivalents. Use --domain healthcare or --domain legal for unreviewed Persian suggestions. Do not upload private mappings.

## Inputs
Use a UTF-8 CSV, a single DOCX table or single XLSX sheet of plain text with source,target headers. Text outside the table is ignored. Plain XLIFF 1.2/2.0 (.xlf or .xliff) and plain TMX with xml:lang supported. No inline markup. For TMX choose one English variant and one target per unit. Missing targets trigger review. Duplicate selected variants fail. Limit 5 MB, 50,000 pairs, 20,000 characters per field. Reports are record numbers, not line numbers.

Select fa Persian, ar Arabic, ur Urdu, prs Dari (also fa-AF in TMX), ps Pashto or ckb Central Kurdish (Sorani). These options select TMX segments. Other formats assume pre-aligned pairs. All use shared script and structural rules, including legacy Persian normalization. No language identification, dialect validation or automatic translation. A script match cannot distinguish these languages. Review possible_omission for merged sentences or abbreviations, unchanged_text for names and brands, and reference_review for uppercase codes like AB-123. Name checks use supplied mappings only. Calendar equivalence, paraphrases, partial untranslated phrases and semantic omissions can be missed.

## Editor and validation
Build from editor/ using vsce package --allow-missing-repository --no-dependencies -o review.vsix. Install review.vsix using Install from VSIX in VS Code with pb-review on PATH. See editor/README.md. For source tests install polib and pypdf alongside the review extra. Run python -m unittest discover -v and python review_cases.py. The latter checks 10 patterns with 1,000 variations each. Positive examples require the expected code but may have additional flags. Neutral examples require no flags. This is internal regression testing, not an independent accuracy study.

## Independent evaluation
Try invented examples, including clean controls. Report reproducible false alarms or missed warnings through GitHub Issues with the language, file format, expected result and actual codes. Never include client data, identifying details or private files. The VSIX has not been interactively tested.
