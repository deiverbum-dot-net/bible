#!/usr/bin/env python3
"""
Nestle 1904 Greek New Testament: MACULA Greek (TSV, one word per row) -> one JSON per book.

  convert_n1904.py macula-greek-Nestle1904.tsv OUT

Source: https://github.com/Clear-Bible/macula-greek, Nestle1904/tsv (the text is in the public domain; the analysis,
CC BY 4.0, is not taken). The table leaves out the space after a punctuation mark or an elision (δι’ αὐτοῦ): it is put back here.
"""
import csv
import json
import re
import sys
from pathlib import Path

BOOKS = dict(zip(
    "MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split(),
    "mat mar luk joh act rom 1co 2co gal eph phi col 1th 2th 1ti 2ti tit phm heb jam 1pe 2pe 1jo 2jo 3jo jud rev".split()))
SOURCE = {
    "name": "Eberhard Nestle, Novum Testamentum Graece, 1904",
    "url": "https://github.com/Clear-Bible/macula-greek",
    "license": "public domain",
}


def main():
    csv.field_size_limit(10**9)
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    books = {}
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            book, cv = r["ref"].split("!")[0].split(" ")            # "JHN 1:1!1"
            c, v = map(int, cv.split(":"))
            books.setdefault(BOOKS[book], {}).setdefault((c, v), []).append((r["text"] or "") + (r["after"] or ""))
    for book, verses in books.items():
        units, last = [], None
        for (c, v), words in verses.items():
            if c != last:
                units.append({"id": f"{book}.{c}", "type": "chapter", "text": f"Chapter {c}"})
                last = c
            text = re.sub(r"([,.;:\u00b7\u0387\u2019])(?=[^\s\W])", r"\1 ", "".join(words)).strip()
            units.append({"id": f"{book}.{c}.{v}", "type": "verse", "num": v, "text": text})
        doc = {"docId": book, "version": "n1904", "source": SOURCE, "units": units}
        (out / f"{book}.n1904.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(books), "books,", sum(len(b) for b in books.values()), "verses")


if __name__ == "__main__":
    main()
