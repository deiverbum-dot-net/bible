#!/usr/bin/env python3
"""
Westminster Leningrad Codex: Open Scriptures Hebrew Bible (OSIS XML) -> one JSON per book.

  convert_wlc.py morphhb/wlc OUT

Source: https://github.com/openscriptures/morphhb (the WLC text is in the public domain; the lemmas and the morphology,
CC BY 4.0, are not taken). Points and accents are kept. Where the codex has a ketiv and a qere, the qere is given.
The marks of open and closed sections (pe, samekh) are kept at the end of the verse, after a space.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BOOKS = dict(zip(
    "Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam "
    "Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal".split(),
    "gen exo lev num deu jos jdg rut 1sa 2sa 1ki 2ki 1ch 2ch ezr neh est job psa pro ecc sol isa jer lam "
    "eze dan hos joe amo oba jon mic nah hab zep hag zec mal".split()))
NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"
MAQQEF, SOF_PASUQ = "\u05be", "\u05c3"
SOURCE = {
    "name": "Westminster Leningrad Codex, Open Scriptures Hebrew Bible",
    "url": "https://github.com/openscriptures/morphhb",
    "license": "public domain",
}


def pieces(verse):
    for e in verse:
        if e.tag == NS + "w" and e.get("type") != "x-ketiv" or e.tag == NS + "seg":
            yield "".join(e.itertext()).replace("/", "")
        elif e.tag == NS + "note":
            for rdg in e.iter(NS + "rdg"):
                if rdg.get("type") == "x-qere":
                    for x in rdg:
                        yield "".join(x.itertext()).replace("/", "")


def verse_text(verse):
    text = ""
    for p in pieces(verse):
        glued = not text or text.endswith(MAQQEF) or p in (MAQQEF, SOF_PASUQ)
        text += p if glued else " " + p
    return text


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    for osis, book in BOOKS.items():
        units, last = [], None
        for verse in ET.parse(src / f"{osis}.xml").iter(NS + "verse"):
            _, c, v = verse.get("osisID").split(".")
            if c != last:
                units.append({"id": f"{book}.{c}", "type": "chapter", "text": f"Chapter {c}"})
                last = c
            units.append({"id": f"{book}.{c}.{v}", "type": "verse", "num": int(v), "text": verse_text(verse)})
            total += 1
        doc = {"docId": book, "version": "wlc", "source": SOURCE, "units": units}
        (out / f"{book}.wlc.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(BOOKS), "books,", total, "verses")


if __name__ == "__main__":
    main()
