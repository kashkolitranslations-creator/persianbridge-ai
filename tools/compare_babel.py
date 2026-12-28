"""Compare Babel validation and pb-check on a pinned catalogue and tiny controls."""

import hashlib
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import polib
from babel.messages.pofile import read_po

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "e0f20419fcec0f2658fda5016ea59ce34f30cb8742d6b762c6e2f94965fae068"


def measure(label, path, cli):
    with path.open("rb") as fp:
        entries = list(read_po(fp, locale="fa").check())
    pb = subprocess.run(
        [sys.executable, str(cli), str(path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if pb.returncode not in (0, 1) or "Checked " not in pb.stdout:
        raise RuntimeError("The CLI could not check this example.")
    print(
        f"{label}: Babel messages flagged {len(entries)} | {pb.stdout.splitlines()[-2]}"
    )


def main():
    from importlib.util import find_spec

    cli = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "catalog.py"
    source = (
        Path(find_spec("allauth").origin).parent / "locale/fa/LC_MESSAGES/django.po"
    )
    if (
        version("django-allauth") != "65.23.4"
        or hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST
    ):
        raise ValueError("Unexpected catalogue. See docs/COMPARISON.md")
    print(
        "Babel",
        version("babel"),
        "polib",
        version("polib"),
        "django-allauth",
        version("django-allauth"),
    )
    measure("Original", source, cli)
    with tempfile.TemporaryDirectory() as temp:
        destination = Path(temp) / "fa.po"
        copy = polib.pofile(str(source))
        copy.find(
            "You cannot remove your primary email address."
        ).msgstr = "نمی‌توانید نشانی ایمیل اصلی خود را حذف کنید."
        copy.save(str(destination))
        measure("Local correction", destination, cli)
        for fmt in ["s", ".2f"]:
            for key in ["amount", "fee"]:
                sample = polib.POFile()
                sample.metadata = copy.metadata
                sample.append(
                    polib.POEntry(
                        msgid="Total %(amount)" + fmt,
                        msgstr="مجموع %(" + key + ")" + fmt,
                        flags=["python-format"],
                    )
                )
                sample.save(str(destination))
                measure(f"{fmt} / {key}", destination, cli)


if __name__ == "__main__":
    main()
