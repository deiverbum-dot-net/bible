#!/usr/bin/env python3
"""Check every version of the repository: check.py   (exit code 1 on an error)"""
import json
import re
import sys
from pathlib import Path

root, errors = Path(__file__).resolve().parent.parent, 0
for name, version in json.loads((root / "versions.json").read_text(encoding="utf-8")).items():
    chapters = verses = 0
    files = sorted((root / name).glob("*.json"))
    for f in files:
        doc, seen = json.loads(f.read_text(encoding="utf-8")), set()
        bad = [] if (doc["docId"], doc["version"]) == tuple(f.name.split(".")[:2]) and doc["version"] == name else ["name"]
        for u in doc["units"]:
            if u["type"] == "heading":
                continue
            chapters += u["type"] == "chapter"
            if u["type"] == "verse":
                verses += 1
                if not re.fullmatch(rf"{doc['docId']}\.\d+\.{u['num']}", u["id"]):
                    bad.append(u["id"])
            if u["id"] in seen or not u["text"].strip():
                bad.append(u["id"])
            seen.add(u["id"])
        if bad:
            errors += 1
            print(f.name, bad[:5])
    got = {"books": len(files), "chapters": chapters, "verses": verses}
    if got != {k: version[k] for k in got}:
        errors += 1
        print(name, "expected", {k: version[k] for k in got})
    print(name, got)
sys.exit(bool(errors))
