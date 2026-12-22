# Sources

**crampon**: SWORD module [FreCrampon 3.4](https://www.crosswire.org/sword/modules/ModInfo.jsp?modName=FreCrampon) (public domain), text of
[French Wikisource](https://fr.wikisource.org/wiki/Bible_Crampon_1923). The module puts some verses together: they were cut again at
their numbers, or by comparison with another version. A few are still together, so some verse numbers are absent.

**dr**: `dr_bible.txt` of [xxruyle/Bible-DouayRheims](https://github.com/xxruyle/Bible-DouayRheims), read by `tools/convert_dr.py`.
The JSON files of that repository lose 69 chapters (1 Corinthians 13, Job 20-42...) and misnumber others; these files do not come from them.
Chapter summaries and cross-references are left out. Twelve books have a verse fewer than the Vulgate at some place: the text is
there, inside the verse before. In Ezechiel 23, verse 2 is inside verse 1.

**vul**: SWORD module [VulgClementine 2.0.1](https://www.crosswire.org/sword/modules/ModInfo.jsp?modName=VulgClementine), Clementine
Vulgate Project (public domain). æ and œ are written ae and oe. John 11:57, 2 Corinthians 1:24 and 3 John 15 were cut from the verse before.

**n1904**: words of [MACULA Greek](https://github.com/Clear-Bible/macula-greek), Nestle1904 (Clear Bible, Biblica). The text is in the public
domain; the linguistic analysis (CC BY 4.0) is not included. Spaces after punctuation and elisions were put back.

**wlc**: [Open Scriptures Hebrew Bible](https://github.com/openscriptures/morphhb), commit db6c5c9. The text is in the public domain; the
lemmas and the morphology (CC BY 4.0) are not included. Vowel points and accents are kept; the qere is given where it differs from
the ketiv; פ and ס mark the open and closed sections.
