"""Book-name recognition built from the user's own modules.

MyBible's reference database contains a large, localized book-name table.
Copying that table is unnecessary and undesirable.  Sola instead combines:

* a small canonical English fallback (standard book names and abbreviations),
  and
* the long and short names exposed by every installed Bible module.

That gives correct names for the languages the user actually has, without
redistributing a third-party database.
"""

from __future__ import annotations

import re
import sqlite3
import unicodedata
from dataclasses import dataclass

from ..data.bible import BibleRepository
from ..data.discovery import ModuleRegistry
from ..data.errors import SolaError
from ..data.models import ModuleKind

_ROMAN_PREFIX = re.compile(r"^(i{1,3})\s+")
_NUMBER_PREFIX = re.compile(r"^([1-3])\s*([^\d\s])")
_DASHES = re.compile(r"[\u2010-\u2015]")
_PUNCTUATION = re.compile(r"[.,;:!?()\[\]{}<>\"\u201c\u201d\u201e]")
_SEPARATORS = re.compile(r"[-_/]+")


def normalize_book_name(name: str) -> str:
    """Return a stable lookup key for a book name or abbreviation.

    The normal form is Unicode NFKC, case-folded, punctuation-light, and
    whitespace-collapsed.  It deliberately preserves letters and digits so
    localized names (for example Cyrillic or accented Spanish) keep their
    identity.
    """
    text = unicodedata.normalize("NFKC", str(name)).casefold()
    text = text.replace("\u2019", "'").replace("\u02bc", "'")
    text = _DASHES.sub("-", text)
    text = _PUNCTUATION.sub(" ", text)
    text = _SEPARATORS.sub(" ", text)
    text = text.strip()
    text = _ROMAN_PREFIX.sub(lambda match: f"{len(match.group(1))} ", text)
    text = _NUMBER_PREFIX.sub(r"\1 \2", text)
    return re.sub(r"\s+", " ", text).strip()


@dataclass(frozen=True, slots=True)
class BookName:
    """One name, abbreviation, or alias for a Bible book."""

    book_number: int
    name: str
    language: str | None = None
    source: str = "manual"


# MyBible numbers each book in tens: Genesis is 10, Revelation is 730, with
# gaps for books that are absent from some canon traditions.  The names and
# abbreviations below are a small, standard English fallback; installed
# modules extend them in their own languages.
_CANONICAL_BOOKS: tuple[tuple[int, tuple[str, ...]], ...] = (
    (10, ("Genesis", "Gen", "Gn")),
    (20, ("Exodus", "Exod", "Exo", "Ex")),
    (30, ("Leviticus", "Lev", "Lv")),
    (40, ("Numbers", "Num", "Nm")),
    (50, ("Deuteronomy", "Deut", "Deu", "Dt")),
    (60, ("Joshua", "Josh", "Jos")),
    (70, ("Judges", "Judg", "Jdg")),
    (80, ("Ruth", "Rth", "Ru")),
    (90, ("1 Samuel", "1 Sam", "1Sam")),
    (100, ("2 Samuel", "2 Sam", "2Sam")),
    (110, ("1 Kings", "1 Kgs", "1Kgs", "1 Kin")),
    (120, ("2 Kings", "2 Kgs", "2Kgs", "2 Kin")),
    (130, ("1 Chronicles", "1 Chr", "1Chr", "1 Chron")),
    (140, ("2 Chronicles", "2 Chr", "2Chr", "2 Chron")),
    (150, ("Ezra", "Ezr")),
    (160, ("Nehemiah", "Neh")),
    (190, ("Esther", "Esth", "Est")),
    (220, ("Job", "Jb")),
    (230, ("Psalms", "Psalm", "Ps", "Psa")),
    (240, ("Proverbs", "Prov", "Pro")),
    (250, ("Ecclesiastes", "Eccl", "Ecc", "Qoheleth")),
    (260, ("Song of Solomon", "Song of Songs", "Song", "Canticles")),
    (290, ("Isaiah", "Isa")),
    (300, ("Jeremiah", "Jer")),
    (310, ("Lamentations", "Lam")),
    (330, ("Ezekiel", "Ezek", "Eze")),
    (340, ("Daniel", "Dan", "Dn")),
    (350, ("Hosea", "Hos")),
    (360, ("Joel", "Joe")),
    (370, ("Amos", "Am")),
    (380, ("Obadiah", "Obad", "Oba")),
    (390, ("Jonah", "Jona", "Jon")),
    (400, ("Micah", "Mic")),
    (410, ("Nahum", "Nah")),
    (420, ("Habakkuk", "Hab")),
    (430, ("Zephaniah", "Zeph", "Zep")),
    (440, ("Haggai", "Hag")),
    (450, ("Zechariah", "Zech", "Zec")),
    (460, ("Malachi", "Mal")),
    (470, ("Matthew", "Matt", "Mat")),
    (480, ("Mark", "Mar", "Mk")),
    (490, ("Luke", "Luk", "Lk")),
    (500, ("John", "Jn")),
    (510, ("Acts", "Act")),
    (520, ("Romans", "Rom")),
    (530, ("1 Corinthians", "1 Cor", "1Cor")),
    (540, ("2 Corinthians", "2 Cor", "2Cor")),
    (550, ("Galatians", "Gal")),
    (560, ("Ephesians", "Eph")),
    (570, ("Philippians", "Phil", "Php")),
    (580, ("Colossians", "Col")),
    (590, ("1 Thessalonians", "1 Thess", "1Thess", "1 Th")),
    (600, ("2 Thessalonians", "2 Thess", "2Thess", "2 Th")),
    (610, ("1 Timothy", "1 Tim", "1Tim")),
    (620, ("2 Timothy", "2 Tim", "2Tim")),
    (630, ("Titus", "Tit")),
    (640, ("Philemon", "Phlm", "Phm")),
    (650, ("Hebrews", "Heb")),
    (660, ("James", "Jas")),
    (670, ("1 Peter", "1 Pet", "1Pet")),
    (680, ("2 Peter", "2 Pet", "2Pet")),
    (690, ("1 John", "1 Jn", "1Jn")),
    (700, ("2 John", "2 Jn", "2Jn")),
    (710, ("3 John", "3 Jn", "3Jn")),
    (720, ("Jude", "Jud")),
    (730, ("Revelation", "Rev", "Apocalypse")),
)


class BookNameIndex:
    """A normalized book-name lookup with language-aware disambiguation."""

    def __init__(self) -> None:
        self._by_key: dict[str, list[BookName]] = {}
        self._by_book: dict[int, list[BookName]] = {}

    @classmethod
    def canonical(cls) -> BookNameIndex:
        """Return an index containing only the built-in English fallback."""
        index = cls()
        for book_number, names in _CANONICAL_BOOKS:
            for name in names:
                index.add(name, book_number, language="en", source="canonical")
        return index

    def add(
        self,
        name: str,
        book_number: int,
        language: str | None = None,
        source: str = "manual",
    ) -> None:
        """Add one name for *book_number*."""
        key = normalize_book_name(name)
        if not key:
            return
        entry = BookName(
            book_number=int(book_number),
            name=str(name),
            language=language,
            source=source,
        )
        key_entries = self._by_key.setdefault(key, [])
        if entry not in key_entries:
            key_entries.append(entry)
        book_entries = self._by_book.setdefault(entry.book_number, [])
        if entry not in book_entries:
            book_entries.append(entry)

    def add_bible(self, bible: BibleRepository, language: str | None = None) -> None:
        """Add the long and short names from one Bible module."""
        module = bible.module
        language = language or module.language
        for book in bible.books():
            for name in (book.long_name, book.short_name):
                self.add(
                    name,
                    book.number,
                    language=language,
                    source=module.abbreviation,
                )

    def candidates(
        self, name: str, language: str | None = None
    ) -> tuple[BookName, ...]:
        """Return every name entry matching *name*.

        When *language* is supplied and at least one entry has that language,
        only those entries are returned.  Otherwise all matches are returned
        so an unrecognized language never hides a valid book.
        """
        entries = tuple(self._by_key.get(normalize_book_name(name), ()))
        if language is not None:
            wanted = language.casefold()
            localized = tuple(
                entry
                for entry in entries
                if (entry.language or "").casefold() == wanted
            )
            if localized:
                entries = localized
        return tuple(
            sorted(
                entries,
                key=lambda entry: (
                    entry.book_number,
                    entry.language or "",
                    entry.name,
                    entry.source,
                ),
            )
        )

    def resolve(self, name: str, language: str | None = None) -> int | None:
        """Return a book number only when the match is unambiguous."""
        numbers = {entry.book_number for entry in self.candidates(name, language)}
        if len(numbers) != 1:
            return None
        return next(iter(numbers))

    def aliases(self, book_number: int) -> tuple[BookName, ...]:
        """Return every known alias for *book_number*."""
        return tuple(
            sorted(
                self._by_book.get(int(book_number), ()),
                key=lambda entry: (
                    entry.language or "",
                    entry.name,
                    entry.source,
                ),
            )
        )

    def languages(self) -> tuple[str, ...]:
        """Return the languages represented in the index."""
        return tuple(
            sorted(
                {
                    entry.language
                    for entries in self._by_book.values()
                    for entry in entries
                    if entry.language
                }
            )
        )

    def __len__(self) -> int:
        return sum(len(entries) for entries in self._by_key.values())


def build_book_name_index(
    registry: ModuleRegistry, *, include_canonical: bool = True
) -> BookNameIndex:
    """Build an index from the Bible modules in *registry*.

    A module that cannot be read is skipped; the rest of the library still
    produces a useful index.
    """
    index = BookNameIndex.canonical() if include_canonical else BookNameIndex()
    for module in registry.modules:
        if module.kind is not ModuleKind.BIBLE:
            continue
        try:
            index.add_bible(BibleRepository(module))
        except (SolaError, sqlite3.Error, OSError):
            continue
    return index
