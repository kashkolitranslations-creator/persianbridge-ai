"""Local Persian text normalization and basic bilingual QA."""
import re
import unicodedata
from collections import Counter

def normalize(text):
    """Normalize Arabic yeh/kaf variants and horizontal whitespace; preserve ZWNJ."""
    text = unicodedata.normalize("NFC", text).translate(str.maketrans("يك", "یک"))
    return "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n"))

def numbers(text):
    return Counter("".join(str(unicodedata.decimal(c)) for c in token)
                   for token in re.findall(r"\d+", text))

def check_translation(source, target):
    """Return heuristic warnings, not a translation accuracy verdict."""
    warnings = []
    if source.strip() and not target.strip():
        warnings.append("empty_target")
    if numbers(source) != numbers(target):
        warnings.append("number_mismatch")
    return warnings

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text")
    print(normalize(p.parse_args().text))
