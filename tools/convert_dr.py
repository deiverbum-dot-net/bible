#!/usr/bin/env python3
"""
Douay-Rheims (Challoner revision): dr_bible.txt -> one JSON per book.

  convert_dr.py dr_bible.txt OUT

Source: dr_bible.txt of https://github.com/xxruyle/Bible-DouayRheims
Its ready-made JSON files lose 69 chapters (1 Corinthians 13, Job 20-42...) and number the following ones wrongly;
the text file is complete, so this script reads the text file.

A chapter starts at a line such as « 1 CORINTHIANS 13 »; a verse is a line such as « 4 Charity is patient... ».
Summaries, titles and cross-references are left out, and so are the « * » that call the cross-references.
Whatever is not understood is printed on stderr.
"""
import json
import re
import sys
from pathlib import Path

BOOKS = {
    "GENESIS": "gen", "EXODUS": "exo", "LEVITICUS": "lev", "NUMBERS": "num", "DEUTERONOMY": "deu", "JOSUE": "jos",
    "JUDGES": "jdg", "RUTH": "rut", "1 KINGS": "1sa", "2 KINGS": "2sa", "3 KINGS": "1ki", "4 KINGS": "2ki",
    "1 PARALIPOMENON": "1ch", "2 PARALIPOMENON": "2ch", "1 ESDRAS": "ezr", "2 ESDRAS": "neh", "TOBIAS": "tob",
    "JUDITH": "jdt", "ESTHER": "est", "JOB": "job", "PSALM": "psa", "PROVERBS": "pro", "ECCLESIASTES": "ecc",
    "CANTICLES": "sol", "WISDOM": "wis", "ECCLESIASTICUS": "sir", "ISAIAS": "isa", "JEREMIAS": "jer",
    "LAMENTATIONS": "lam", "BARUCH": "bar", "EZECHIEL": "eze", "DANIEL": "dan", "OSEE": "hos", "JOEL": "joe",
    "AMOS": "amo", "ABDIAS": "oba", "JONAS": "jon", "MICHEAS": "mic", "NAHUM": "nah", "HABACUC": "hab",
    "SOPHONIAS": "zep", "AGGEUS": "hag", "ZACHARIAS": "zec", "MALACHIAS": "mal", "1 MACHABEES": "1ma",
    "2 MACHABEES": "2ma", "MATTHEW": "mat", "MARK": "mar", "LUKE": "luk", "JOHN": "joh", "ACTS": "act",
    "ROMANS": "rom", "1 CORINTHIANS": "1co", "2 CORINTHIANS": "2co", "GALATIANS": "gal", "EPHESIANS": "eph",
    "PHILIPPIANS": "phi", "COLOSSIANS": "col", "1 THESSALONIANS": "1th", "2 THESSALONIANS": "2th",
    "1 TIMOTHY": "1ti", "2 TIMOTHY": "2ti", "TITUS": "tit", "PHILEMON": "phm", "HEBREWS": "heb", "JAMES": "jam",
    "1 PETER": "1pe", "2 PETER": "2pe", "1 JOHN": "1jo", "2 JOHN": "2jo", "3 JOHN": "3jo", "JUDE": "jud",
    "APOCALYPSE": "rev",
}
SOURCE = {
    "name": "Douay-Rheims Bible, Challoner revision",
    "url": "https://github.com/xxruyle/Bible-DouayRheims",
    "license": "public domain",
}

# Verses printed without their number: first words -> (book, chapter, verse)
UNNUMBERED = {
    "O Lord, save the king:": ("psa", 19, 10),
    "The Lord will give strength to his people:": ("psa", 28, 11),
    "And Harbona, one of the eunuchs": ("est", 7, 9),
}
# Psalms numbered « 1(10) » where the Vulgate's verse is the one in brackets (elsewhere it is the first one)
VULGATE_IN_BRACKETS = {115, 147}


def warn(*a):
    print(*a, file=sys.stderr)


def parse(path):
    books, verses, notes, where = {}, None, False, None
    for n, line in enumerate(open(path, encoding="utf-8-sig"), 1):
        line = line.strip()
        head = re.fullmatch(r"([A-Z0-9 ]+?) (\d+)", line)
        if head and head[1] in BOOKS:
            chapters = books.setdefault(BOOKS[head[1]], {})
            if int(head[2]) in chapters:
                warn(f"line {n}: chapter twice: {line}")
            where = (BOOKS[head[1]], int(head[2]))
            verses, notes = chapters.setdefault(where[1], {}), False
            continue
        if verses is None or not line:
            continue
        if notes:
            continue
        if "_____" in line or line == "*":  # above the cross-references, sometimes stuck to the last verse
            notes = True
            line = re.sub(r"\s*_____.*", "", line)
            if line in ("", "*", "."):
                continue
        if re.fullmatch(r"[. ]+\d+", line) or line.startswith("(Psalm ") or re.fullmatch(r"[A-Z]{2,6}\.", line):
            # line counts, Hebrew psalm numbers, Hebrew letters of Psalm 118
            continue
        # « 4 Charity », and the odd « 34And », « 9: The », « 22(1) Why » (Psalms 9 and 113: Vulgate, then Hebrew number)
        if where[0] == "psa" and where[1] in VULGATE_IN_BRACKETS:
            line = re.sub(r"\b\d+\((\d+)\)", r"\1", line)
        for start, (book, c, v) in UNNUMBERED.items():
            if where == (book, c) and line.startswith(start):
                line = f"{v} {line}"
        verse = re.match(r"(\d+)(?:\(\d+\)|:)? *(\D.*)", line)
        text = re.sub(r" {2,}", " ", (verse[2] if verse else line).replace("*", "")).strip()
        if verse:
            num, last = int(verse[1]), max(verses, default=0)
            text = re.sub(rf"^{num}(?=[A-Z])", "", text)     # « 11 11The »
            if num == last + 2 and last:    # « 21 ... unjust are not acceptable. 22 The Lord is... » on one line
                run_in = re.fullmatch(rf"(.*\S) {last + 1} ([A-Z\[a-z].*)", verses[last])
                if run_in:
                    verses[last], verses[last + 1] = run_in[1], run_in[2]
                    last += 1
            if num in verses and num - 1 not in verses and num > 1:     # « 14, 16, 16 »: the first one is 15
                warn(f"line {n}: {num} twice, the first one read as {num - 1}")
                verses[num - 1] = verses.pop(num)
            elif num in verses:
                warn(f"line {n}: verse twice: {line[:90]}")
                continue
            elif last and num != last + 1:
                warn(f"line {n}: verse {num} after {last}: {line[:70]}")
            verses[num] = text
        elif verses:                        # the end of a verse, printed on its own line
            warn(f"line {n}: added to verse {max(verses)}: {line[:90]}")
            glue = "" if verses[max(verses)].endswith(" Sol") else " "      # « Sol / omon »
            verses[max(verses)] += glue + text
    return books


def main():
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    books = parse(sys.argv[1])
    for book in BOOKS.values():
        units = []
        for c, verses in sorted(books[book].items()):
            units.append({"id": f"{book}.{c}", "type": "chapter", "text": f"Chapter {c}"})
            units += [{"id": f"{book}.{c}.{v}", "type": "verse", "num": v, "text": t} for v, t in verses.items()]
        doc = {"docId": book, "version": "dr", "source": SOURCE, "units": units}
        (out / f"{book}.dr.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(books), "books,", sum(len(b) for b in books.values()), "chapters,",
          sum(len(c) for b in books.values() for c in b.values()), "verses")


if __name__ == "__main__":
    main()
