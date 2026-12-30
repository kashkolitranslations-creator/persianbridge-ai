"""Run from the checkout root with the tool versions documented in docs/five.md."""

import csv
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import polib

import catalog

# family, id, source, control, mutation
cases = [
    ("c", "hex", "Hex %x", "هگز %x", "هگز"),
    ("c", "char", "Letter %c", "حرف %c", "حرف"),
    ("c", "dynamic", "Value %*d", "مقدار %*d", "مقدار"),
    ("c", "scientific", "Value %.2e", "مقدار %.2e", "مقدار"),
    ("python", "repr", "Item %(item)r", "مورد %(item)r", "مورد %(other)r"),
    ("python", "ascii", "Code %(key)a", "کد %(key)a", "کد %(other)a"),
    ("python-brace", "escaped", "{{x}} {item!s}", "{{x}} {item!s}", "{{x}} {other!s}"),
    ("python-brace", "width", "Item {0:04d}", "مورد {0:04d}", "مورد {1:04d}"),
    ("python-brace", "named", "Hi {user}", "سلام {user}", "سلام {name}"),
    ("python-brace", "decimal", "Total {fee:.2f}", "مبلغ {fee:.2f}", "مبلغ {sum:.2f}"),
    ("python-brace", "nested", "Sum {x:{w}.2f}", "جمع {x:{w}.2f}", "جمع {y:{w}.2f}"),
    (
        "python-brace",
        "access",
        "File {item[id]}",
        "پرونده {item[id]}",
        "پرونده {item[code]}",
    ),
    ("python-brace", "reorder", "{a} to {b}", "به {b} از {a}", "به {c} از {a}"),
    ("python-brace", "literal", "Show {{a}}", "نمایش {{a}}", "نمایش {a}"),
    ("python", "string", "Hi %(user)s", "سلام %(user)s", "سلام %(name)s"),
    ("python", "price", "Fee %(sum).2f", "هزینه %(sum).2f", "هزینه %(fee).2f"),
    ("python", "type", "Count %(n)d", "تعداد %(n)d", "تعداد %(n)s"),
    ("c", "percent", "Fee %d%%", "هزینه %d%%", "هزینه %s%%"),
    ("c", "unsigned", "Items %u", "موارد %u", "موارد"),
    ("c", "long", "Total %ld", "مجموع %ld", "مجموع"),
    ("c", "localized", "Hours %d", "ساعت %Id", "ساعت"),
    ("c", "indexed", "%1$d of %2$d", "از %2$d، %1$d", "از %2$d، %3$d"),
    ("c", "battery", "Time %d charge %d%%", "زمان %Id شارژ %Id%%", "شارژ %Id%%"),
    ("python-brace", "malformed", "Cost {x:.2f}", "مبلغ {x:.2f}", "مبلغ {x:.2f"),
]


def cli(*args):
    r = subprocess.run(args, check=False, capture_output=True, text=True, timeout=30)
    if r.returncode not in (0, 1) or "Traceback" in r.stderr:
        raise RuntimeError(r.stderr)
    return r.returncode, r.stdout + r.stderr


def check(folder, kind, a, b):
    from babel.messages.pofile import read_po

    p = folder / "fa.po"
    po = polib.POFile()
    po.metadata = {
        "Language": "fa",
        "Content-Type": "text/plain; charset=UTF-8",
        "MIME-Version": "1.0",
        "Content-Transfer-Encoding": "8bit",
    }
    po.append(polib.POEntry(msgid=a, msgstr=b, flags=[kind + "-format"]))
    po.save(str(p))
    pb = bool(catalog._scan(p, None, gnu_digits=True)[0])
    with p.open("rb") as f:
        messages = read_po(f, locale="fa")
        babel = any(m.id and errs for m, errs in messages.check())
    gnu, err = cli("msgfmt", "--check-format", "-o", os.devnull, str(p))
    if gnu and "fatal error" not in err:
        raise RuntimeError(err)
    _, out = cli(sys.executable, os.environ["I18NSPECTOR"], str(p))
    inspector = any(
        "msgid " in line or "-format-string-" in line for line in out.splitlines()
    )
    dennis, log = cli("dennis-cmd", "lint", "--strict", str(p))
    if "dennis version" not in log or (dennis and "Totals" not in log):
        raise RuntimeError(log)
    target = folder / "filtered.po"
    status, log = cli(
        "pofilter",
        "-t",
        "printf",
        "-t",
        "pythonbraceformat",
        "-t",
        "variables",
        str(p),
        str(target),
    )
    if status:
        raise RuntimeError(log)
    filtered = target.exists() and bool(polib.pofile(str(target)))
    return [int(x) for x in (pb, gnu, babel, inspector, dennis, filtered)]


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf8", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            [
                "family",
                "case",
                "input",
                "PersianBridge",
                "msgfmt",
                "Babel",
                "i18nspector",
                "Dennis",
                "pofilter",
            ]
        )
        for kind, name, a, b, c in cases:
            for label, text in [("control", b), ("mutation", c)]:
                with TemporaryDirectory() as tmp:
                    w.writerow([kind, name, label, *check(Path(tmp), kind, a, text)])
                    out.flush()
