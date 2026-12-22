#!/usr/bin/env python3
"""
AELF Bible (SQLite, table « verses ») -> one JSON per book.

  convert_aelf.py aelf.db OUT

The text is copyright AELF and is NOT in this repository: bring your own copy, lawfully obtained.
"""

import json
import sqlite3
import os
import sys
import re

# Configuration
DB_FILE = sys.argv[1] if len(sys.argv) > 1 else "./aelf.db"
OUTPUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "./output_aelf"
AELF_LABEL = "aelf"

# Book abbreviation mapping (including Deuterocanonical books)
BOOK_ABBREVIATIONS = {
    "Gn": "gen", "Ex": "exo", "Lv": "lev", "Nb": "num",
    "Dt": "deu", "Jos": "jos", "Jg": "jdg", "Rt": "rut",
    "1S": "1sa", "2S": "2sa", "1R": "1ki", "2R": "2ki",
    "1Ch": "1ch", "2Ch": "2ch", "Esd": "ezr", "Ne": "neh",
    "Est": "est", "Tb": "tob", "Jdt": "jdt", "1M": "1ma", "2M": "2ma", "Jb": "job", "Ps": "psa", "Pr": "pro",
    "Qo": "ecc", "Ct": "sol", "Sg": "wis", "Si": "sir", "Is": "isa",
    "Jr": "jer", "Lm": "lam", "Ba": "bar", "1Jr": "letter_jer", "Ez": "eze",
    "Dn": "dan", "Os": "hos", "Jl": "joe", "Am": "amo",
    "Ab": "oba", "Jon": "jon", "Mi": "mic", "Na": "nah",
    "Ha": "hab", "So": "zep", "Ag": "hag", "Za": "zec",
    "Ml": "mal", "Mt": "mat", "Mc": "mar", "Lc": "luk",
    "Jn": "joh", "Ac": "act", "Rm": "rom", "1Co": "1co",
    "2Co": "2co", "Ga": "gal", "Ep": "eph",
    "Ph": "phi", "Col": "col", "1Th": "1th",
    "2Th": "2th", "1Tm": "1ti", "2Tm": "2ti",
    "Tt": "tit", "Phm": "phm", "He": "heb", "Jc": "jam",
    "1P": "1pe", "2P": "2pe", "1Jn": "1jo", "2Jn": "2jo",
    "3Jn": "3jo", "Jude": "jud", "Ap": "rev"
}


def load_verses_from_db(db_path):
    """Load verses from the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT book, book_id, book_title, chapter, chapter_id, chapter_title, verse, text FROM verses"
        )
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"Database error: {e}")
        return []

def parse_verses(rows):
    """Organize verses by book -> chapter -> verse."""
    books = {}
    for row in rows:
        book_name, book_id, book_title, chapter, chapter_id, chapter_title, verse_num, verse_text = row
        chapter = str(chapter)
        verse_num = str(verse_num)

        # special case: Tobie 9, verse "3-04" -> keep as 3 only.
        # `book_name` (the `book` column) holds the ABBREVIATION ("Tb"),
        # never the full name -- checking "tobit"/"tobie" against it never
        # matched, so this never fired. `book_title` is the column that holds "Tobie".
        if book_name == "Tb" and chapter == "9" and verse_num == "3-04":
            verse_num = "3"

        if book_name not in books:
            books[book_name] = {"book_id": book_id, "chapters": {}}

        books[book_name]["chapters"].setdefault(chapter, []).append({
            "chapter_id": chapter_id,
            "chapter_title": chapter_title,
            "verse_num": verse_num,
            "text": verse_text
        })

    return books

def chapter_sort_key(ch):
    """Sort chapters like 1, 2, 9, 9A, 9B, 10"""
    match = re.match(r"(\d+)([A-Za-z]*)", ch)
    if match:
        return (int(match.group(1)), match.group(2) or "")
    return (float('inf'), ch)


def verse_sort_key(v):
    """Natural sort for verse numbers: plain integers (1, 2, ..., 10, 11 --
    NOT the lexicographic 1, 10, 11, ..., 2 a naive string sort on
    `verse_num` would give), Esther's Greek-addition lettered sub-verses
    (13a, 13b, ..., 13g), and the literal 'None' used by a handful of
    unnumbered liturgical lines (e.g. Ps 119's "Alléluia" heading), which
    sorts first -- verified against the currently-deployed docs' order,
    which predates (and is correct against) this sort key."""
    if v == "None":
        return (-1, "")
    match = re.match(r"(\d+)([A-Za-z]*)", v)
    if match:
        return (int(match.group(1)), match.group(2) or "")
    return (float('inf'), v)


def create_aelf_json(book_data, book_abbreviation):
    """Create JSON using the chapter's own citation number as its unit id.

    Previously the chapter/verse `id` used a sequential position counter
    instead of `chapter_num` (which is also stored, redundantly, as
    `label`). That silently diverges from the citation for every book whose
    chapters aren't a plain 1..N run: Psalms (Greek Ps 9 -> AELF's own
    liturgical "9A"/"9B" split, Ps 113 -> "113A"/"113B"), and the four books
    starting at chapter "0" (Sirach's prologue, Esther's/Obadiah's/Letter of
    Jeremiah's chapter 0). Every consumer that builds a verse id from
    chapter+verse number (deiverbum's site, the Bible365 audio pipeline,
    the Postgres importer) now gets AELF's real citation, not a position --
    no separate id<->label translation needed anywhere downstream.
    Verified: every (book, chapter) value in aelf.db is a plain
    [0-9A-Za-z]+ token with no '.', so it's always a safe id component.
    """
    output_data = {
        "docId": book_abbreviation,
        "version": AELF_LABEL,
        "units": []
    }

    for chapter_num in sorted(book_data["chapters"].keys(), key=chapter_sort_key):
        verses = sorted(book_data["chapters"][chapter_num],
                        key=lambda v: verse_sort_key(v["verse_num"]))

        # Chapter unit
        output_data["units"].append({
            "id": f"{book_abbreviation}.{chapter_num}",
            "type": "chapter",
            "label": chapter_num,
            "text": f"Chapter {chapter_num}"
        })

        # Verse units
        for verse in verses:
            output_data["units"].append({
                "id": f"{book_abbreviation}.{chapter_num}.{verse['verse_num']}",
                "type": "verse",
                "num": verse["verse_num"],
                "text": verse["text"]
            })

    return output_data


def save_json_file(filepath, data):
    """Save JSON file with UTF-8 encoding."""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        return False


def main():
    if not os.path.exists(DB_FILE):
        print(f"Error: Input file not found: {DB_FILE}")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    rows = load_verses_from_db(DB_FILE)
    if not rows:
        print("No data retrieved from database.")
        sys.exit(1)

    books = parse_verses(rows)

    processed = 0
    failed = 0

    print("Processing AELF Bible database (verses table)...\n")

    for book_name, book_data in books.items():
        book_abbreviation = BOOK_ABBREVIATIONS.get(
            book_name,
            book_name.lower().replace(' ', '').replace('(', '').replace(')', '')
        )

        output_filename = f"{book_abbreviation}.aelf.json"
        output_path = os.path.join(OUTPUT_DIR, output_filename)

        output_json = create_aelf_json(book_data, book_abbreviation)

        if save_json_file(output_path, output_json):
            print(f"✓ {book_name} -> {output_filename}")
            processed += 1
        else:
            print(f"✗ Failed: {book_name}")
            failed += 1

    print("\n" + "=" * 50)
    print("Conversion complete.")
    print(f"Processed: {processed}")
    print(f"Failed: {failed}")
    print(f"Total books: {len(books)}")
    print("=" * 50)


if __name__ == "__main__":
    main()
