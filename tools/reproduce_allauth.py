"""Offline reproduction with an installed, pinned django-allauth wheel."""

import hashlib
import os
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import allauth
import polib

ROOT = Path(__file__).resolve().parents[1]
MSG = "You cannot remove your primary email address."
FIELD = "%(email)s"
FIX = "نمی‌توانید نشانی ایمیل اصلی خود را حذف کنید."
LOCALE = Path("fa/LC_MESSAGES/django.po")
PACKAGED = Path(allauth.__file__).resolve().parent / "locale" / LOCALE


def render():
    import django
    from django.conf import settings
    from django.utils.translation import override

    settings.configure(
        SECRET_KEY=os.urandom(32).hex(),
        USE_I18N=True,
        LANGUAGE_CODE="en",
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "allauth",
            "allauth.account",
        ],
        MIDDLEWARE=["allauth.account.middleware.AccountMiddleware"],
        LOCALE_PATHS=sys.argv[2:3],
    )
    django.setup()
    from allauth.account.adapter import get_adapter

    for lang in ("en", "fa"):
        with override(lang):
            message = (
                get_adapter()
                .validation_error("cannot_remove_primary_email")
                .messages[0]
            )
            if lang == "en" and message != MSG:
                raise RuntimeError("Unexpected source")
            if lang == "fa":
                if (len(sys.argv) == 2 and FIELD not in message) or (
                    len(sys.argv) > 2 and message != FIX
                ):
                    raise RuntimeError("Unexpected translation")
                print("Persian message contains literal field:", FIELD in message)


def main():
    for package, release in (
        ("Django", "5.2.20"),
        ("django-allauth", "65.23.4"),
        ("polib", "1.2.0"),
    ):
        if version(package) != release:
            raise RuntimeError("Use pinned environment from docs/CASE.md")
    if len(sys.argv) > 1:
        render()
        return
    original = PACKAGED.read_bytes()
    if (
        hashlib.sha256(original).hexdigest()
        != "e0f20419fcec0f2658fda5016ea59ce34f30cb8742d6b762c6e2f94965fae068"
    ):
        raise RuntimeError("Unexpected catalogue bytes")
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / LOCALE
        target.parent.mkdir(parents=True)
        source = polib.pofile(str(PACKAGED))
        entry = source.find(MSG)
        if FIELD not in entry.msgstr or FIELD in MSG:
            raise RuntimeError("Fixture changed")
        entry.msgstr = FIX
        source.save(str(target))
        source.save_as_mofile(str(target.with_suffix(".mo")))
        for path, expected, extra in [(PACKAGED, 1, []), (target, 0, [tmp])]:
            report = subprocess.run(
                [sys.executable, str(ROOT / "catalog.py"), str(path)],
                capture_output=True,
                check=False,
                text=True,
            )
            if (
                report.returncode != expected
                or f"Flagged {expected}." not in report.stdout
                or (expected and "row 2: placeholder_mismatch" not in report.stdout)
            ):
                raise RuntimeError("Unexpected catalogue result")
            print(report.stdout.strip(), flush=True)
            subprocess.run([sys.executable, __file__, "render", *extra], check=True)
        if PACKAGED.read_bytes() != original:
            raise RuntimeError("Original changed")


if __name__ == "__main__":
    main()
