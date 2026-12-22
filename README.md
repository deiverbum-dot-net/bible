# bible

Public-domain Bibles as JSON: one folder per version, one file per book, the same format and the same verse ids everywhere.

| Folder | Version | Language | Books | Verses | Psalm numbers |
|---|---|---|---|---|---|
| [`crampon`](crampon) | Augustin Crampon, 1923, with its notes and headings | French | 73 | 35,589 | Hebrew |
| [`dr`](dr) | Douay-Rheims, Challoner revision | English | 73 | 35,805 | Vulgate |
| [`vul`](vul) | Clementine Vulgate, 1592 | Latin | 73 | 35,812 | Vulgate |
| [`n1904`](n1904) | Nestle, 1904 (New Testament) | Greek | 27 | 7,943 | |
| [`wlc`](wlc) | Westminster Leningrad Codex (Hebrew Bible) | Hebrew, Aramaic | 39 | 23,213 | Hebrew |

[`versions.json`](versions.json) gives the same list for programs. Where each text comes from: [SOURCES.md](SOURCES.md).

## Format

`{version}/{book}.{version}.json`, for example `dr/joh.dr.json`:

```json
{
  "docId": "joh",
  "version": "dr",
  "source": { "name": "...", "url": "...", "license": "public domain" },
  "units": [
    { "id": "joh.1", "type": "chapter", "text": "Chapter 1" },
    { "id": "joh.1.1", "type": "verse", "num": 1, "text": "In the beginning was the Word, ..." }
  ]
}
```

- A verse id is `book.chapter.verse`. `type` is `chapter`, `verse` or, in Crampon, `heading` (without an id).
- Crampon: `[fn:1]` in a text calls the note 1 of the unit's `footnotes`; a line break is a line of the printed text.
- **Each version keeps its own numbering.** The same id is not always the same text: Psalm 23 of the Hebrew is Psalm 22 of
  the Vulgate, and some chapters begin or end a verse apart.

## Tools

Python 3, no dependency: [`tools`](tools).

| Script | What it does |
|---|---|
| `check.py` | checks every file of the repository |
| `convert_dr.py`, `convert_n1904.py`, `convert_wlc.py` | rebuild these versions from their sources |
| `convert_aelf.py`, `convert_nabre.py` | put your own copy of these two Bibles in the same format |

## AELF and NABRE

These two Bibles are under copyright. **Their texts are not here**; please do not add them. The scripts put a copy of your own in
the same format, for your personal use. Run them from the root of this repository; git ignores the folders `aelf` and `nabre`.

**AELF** (French liturgical translation, © AELF). The app [AELF - Lectures du jour](https://github.com/HackMyChurch/aelf-dailyreadings)
includes the text with AELF's permission; that permission is the app's, and does not extend to republishing the text:

```sh
curl -fL -o aelf.db https://raw.githubusercontent.com/HackMyChurch/aelf-dailyreadings/master/app/src/main/assets/bible.db
python3 tools/convert_aelf.py aelf.db aelf
```

**NABRE** (© Confraternity of Christian Doctrine). We know of no freely licensed download; ask the
[CCD](https://www.usccb.org/offices/new-american-bible/permissions) for permission. With one JSON file per book
(`Genesis.json`: `{"chapters": [{"verses": [{"verse": 1, "text": "..."}]}]}`) in a folder `nabre-src`:

```sh
python3 tools/convert_nabre.py nabre-src nabre
```

## Licence

Texts: public domain. Tools: MIT. See [LICENSE](LICENSE).
