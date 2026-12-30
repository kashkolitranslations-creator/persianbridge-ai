"""Propose edits for two frozen Arabic PO files. No network, no overwrite."""

import hashlib
import re
import sys
from pathlib import Path

import polib

BATTERY = "7c8aac71153939c452cd15d5bec644fbfa7737879f17de67d7d00378601e75e5"
CALENDAR = "3c87cf18e33cb0d75e0804d3476a5344c03806903449c34fce194eca4e2c66ec"


def proposal(msg, kind):
    if (
        kind == BATTERY
        and msg.startswith(("%d minute", "%d hour", "You have %d minute"))
        and "(%d%%" in msg
    ):
        label = "الوقت حتى اكتمال الشحن" if "until charged" in msg else "الوقت المتبقي"
        unit = "بالساعات" if "hour" in msg else "بالدقائق"
        return f"{label} {unit}: %Id — الشحن: %Id%%"
    if kind == CALENDAR and msg.endswith(" before") and "%2$u" in msg:
        units = [
            label
            for word, label in [
                ("day", "الأيام"),
                ("hour", "الساعات"),
                ("minute", "الدقائق"),
            ]
            if word in msg
        ]
        if len(units) >= 2:
            return "قبل الموعد — " + "، ".join(
                f"{u}: %{i}$u" for i, u in enumerate(units, 1)
            )
    return None


def generate(src, dest):
    raw = src.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest not in (BATTERY, CALENDAR):
        raise ValueError("Unrecognised snapshot")
    po = polib.pofile(raw.decode("utf8"))
    changes = 0
    for entry in po:
        if entry.obsolete or entry.fuzzy:
            continue
        text = proposal(entry.msgid, digest)
        if text is None:
            continue
        for idx in range(3):
            old = entry.msgstr_plural[idx]
            if digest == BATTERY:
                if old.count("%Id%%") != 1 or old.count("%") != 3:
                    raise ValueError("Unexpected arguments")
                if text.count("%Id") != 2:
                    raise ValueError("Missing percentage")
            elif "%" in old or re.findall(r"%[1-3]\$u", entry.msgid) != re.findall(
                r"%[1-3]\$u", text
            ):
                raise ValueError("Unexpected calendar fields")
            entry.msgstr_plural[idx] = text
            changes += 1
    if changes != (15 if digest == BATTERY else 30):
        raise ValueError("Unexpected changes")
    data = str(po)
    check = polib.pofile(data)
    if check.to_binary() != po.to_binary():
        raise ValueError("Round trip failed")
    with dest.open("x", encoding="utf8") as out:
        out.write(data)
    print(changes, "candidate variants. Review Arabic before use.")


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
