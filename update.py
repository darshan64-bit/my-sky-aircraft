#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Builds the list in aircraft/ from the newest Mictronics aircraft database.

One small file for each first three characters of the aircraft code, with code, registration and type.
It stops without changing anything if the source looks wrong. Needs only Python itself, and little memory.

    python3 update.py [aircraft_db.zip]      the file is downloaded when none is given
"""
import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

SOURCE = "https://github.com/Mictronics/aircraft-database/raw/refs/heads/main/aircraft_db.zip"
FOLDER = Path(__file__).resolve().parent / "aircraft"
HEADER = "icao,registration,type"
HEX = "0123456789ABCDEF"

PART = re.compile(r"([0-9A-F]{1,5})\.json")
CODE = re.compile(r"[0-9A-F]{6}")
REGISTRATION = re.compile(r"(?=.*[0-9-])[A-Z0-9][A-Z0-9 .+/-]{1,11}")     # with a digit or a hyphen, so never just a name
TYPE = re.compile(r"[A-Z0-9]{2,4}")

MAX_DOWNLOAD = 30_000_000
MAX_PART = 5_000_000
AT_LEAST = 400_000          # aircraft in a complete list
AT_LEAST_KEPT = 0.98        # of the aircraft in the list before
AT_LEAST_TYPED = 0.9        # of all aircraft


def download():
    """The source as bytes."""
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "my-sky-aircraft"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        data = reply.read(MAX_DOWNLOAD + 1)
    if len(data) > MAX_DOWNLOAD:
        raise SystemExit("The download is far too big")
    return data


class Source:
    """The database: a zip file with parts named after the first 1 to 5 characters of the codes in them."""

    def __init__(self, data):
        self.zip = zipfile.ZipFile(io.BytesIO(data))
        self.parts = {}
        self.kept = {}
        for info in self.zip.infolist():
            name = PART.fullmatch(info.filename)
            if name and info.file_size <= MAX_PART:
                self.parts[name[1]] = info

    def read(self, part):
        if part in self.kept:
            return self.kept[part]
        entries = json.loads(self.zip.read(self.parts[part]))
        if len(part) == 1:
            self.kept = {part: entries}         # needed 16 times in a row
        return entries

    def aircraft(self, start):
        """All aircraft whose code begins with these two characters: code -> (registration, type)."""
        found = {}
        for part in sorted(self.parts):
            if not (part.startswith(start) or start.startswith(part)):
                continue
            for rest, entry in self.read(part).items():
                code = part + rest
                if code.startswith(start) and CODE.fullmatch(code) and isinstance(entry, dict):
                    registration, kind = clean(entry)
                    if registration or kind:
                        found[code] = (registration, kind)
        return found


def clean(entry):
    """Registration and type of an entry. What does not look like one is left empty."""
    registration = str(entry.get("r") or "").strip().upper()
    kind = str(entry.get("t") or "").strip().upper()
    if not REGISTRATION.fullmatch(registration):
        registration = ""
    if not TYPE.fullmatch(kind) or kind == "ZZZZ":      # ZZZZ: there is no code for this type
        kind = ""
    return registration, kind


def build(source):
    """The new files as name -> text, and how many aircraft and types are in them."""
    files, total, typed = {}, 0, 0
    for start in (a + b for a in HEX for b in HEX):
        lines = {}
        for code, (registration, kind) in sorted(source.aircraft(start).items()):
            lines.setdefault(code[:3], [HEADER]).append(f"{code},{registration},{kind}")
            total += 1
            typed += bool(kind)
        files.update((name + ".csv", "\n".join(rows) + "\n") for name, rows in lines.items())
    return files, total, typed


def main():
    data = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else download()
    files, total, typed = build(Source(data))

    before = {path.name: path.read_text(encoding="ascii") for path in FOLDER.glob("*.csv")}
    count = sum(text.count("\n") - 1 for text in before.values())
    if total < max(AT_LEAST, count * AT_LEAST_KEPT) or typed < total * AT_LEAST_TYPED:
        raise SystemExit(f"Not updated: only {total} aircraft, {typed} with a type (before: {count})")

    FOLDER.mkdir(exist_ok=True)
    changed = 0
    for name, text in files.items():
        old = before.pop(name, "")
        if text != old:
            changed += len(set(text.splitlines()) - set(old.splitlines()) - {HEADER})
            (FOLDER / name).write_text(text, encoding="ascii", newline="\n")
    for name in before:
        (FOLDER / name).unlink()
    print(f"{total:,} aircraft, {changed:,} new or changed")


if __name__ == "__main__":
    main()
