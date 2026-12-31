# Install PersianBridge 0.5.0

Use a clean virtual environment with Python 3.10 or newer. Get the wheel, source archive and SHA256SUMS from the [project download directory](https://github.com/kashkolitranslations-creator/persianbridge-ai/tree/gh-pages/downloads/0.5.0). These files are distributed through GitHub. No package index account or API key is required.

~~~sh
python -m venv .venv
# Linux or macOS
. .venv/bin/activate
# Windows PowerShell users can activate with .\.venv\Scripts\Activate.ps1 instead.
python -m pip install ./persianbridge_ai-0.5.0-py3-none-any.whl
pb-check --help
~~~

Compare the file hash to SHA256SUMS before installing. For example, use sha256sum on Linux, shasum -a 256 on macOS or Get-FileHash on Windows. The checksum helps detect a damaged download.

To enable PO files, install the pinned dependency from the source checkout with the command below. CSV and JSON need only the wheel.

~~~sh
python -m pip install --require-hashes --only-binary=:all: -r requirements-po.txt
pb-check examples/plural.po
pb-check examples/precision.csv
pb-check examples/precision-mismatch.csv
~~~

The first two examples should pass. The last one should return exit code 1 with a placeholder warning. A malformed or missing file exits 2. The files are included in the source distribution and repository. The browser version can be used without Python.

## Test anonymous brace placeholders

Version 0.4.1 introduced detection of missing anonymous format fields in supported catalogues. Run the matching and deliberately broken examples from a source checkout:

```sh
pb-check examples/anonymous.csv
pb-check examples/anonymous-mismatch.csv
```

The first exits 0; the second exits 1 with a placeholder warning. Review literal empty objects, complex format dialects and semantic order manually.

## Local checks before a commit

[Configure the hooks](START.md) for your own repository. After installing the wheel, you can also run `pb-check-files examples/precision.csv examples/review-current.csv` from a source checkout. The second file contains a deliberate mismatch, so the batch should exit 1. Supply only files in your working directory or its subdirectories.

## Rebuild

From the repository root, use Python 3.12 and an isolated build. Release builds use setuptools 84.2.1 and build 1.6.1.

~~~sh
python -m pip install build==1.6.1 twine==7.0.0
python -m build
python -m twine check --strict dist/*
~~~

Document readers require requirements-docs.txt. The desktop interface also requires Tk. Use trusted inputs and keep real translations out of CI and public issues.

## Troubleshooting / رفع اشکال

If a command is not found after installation, activate the same virtual environment used to install the wheel. Run `python -m pip show persianbridge-ai` to check the installed version and location. If the version differs from the documentation, use the instructions for that release.

- Exit 0: no new warnings under the selected checks; not proof of translation accuracy.
- Exit 1: review the reported warnings before accepting the translation.
- Exit 2: check the input path, format and command options; do not treat this as a clean review.

اگر فرمان پس از نصب پیدا نمی‌شود، همان محیط مجازی نصب را فعال کنید. با دستور `python -m pip show persianbridge-ai` نسخه و محل نصب را بررسی کنید. اگر نسخه متفاوت است، راهنمای همان نسخه را بخوانید.

- کد خروج ۰: در بررسی انتخاب‌شده هشدار تازه‌ای یافت نشد؛ به معنی صحت ترجمه نیست.
- کد خروج ۱: هشدارها را پیش از تأیید ترجمه بررسی کنید.
- کد خروج ۲: مسیر، قالب فایل و گزینه‌های فرمان را بررسی کنید؛ این نتیجه به معنی نبود خطا نیست.

These exit codes apply to `pb-check`. For a public bug report, reproduce the problem with fictional text and include the installed version, Python version and command, removing private paths and client information.

این کدها مربوط به فرمان `pb-check` هستند. برای گزارش عمومی خطا، از متن ساختگی استفاده کنید و نسخهٔ برنامه، نسخهٔ پایتون و فرمان را بدون مسیرهای خصوصی و اطلاعات مشتری بنویسید.
