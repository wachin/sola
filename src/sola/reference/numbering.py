"""English/Russian verse-numbering correspondence.

MyBible ships a 404-row `en_ru_numbering` table for the four books whose
English and Russian verse divisions differ: Job (220), Psalms (230), Song of
Solomon (260), and Daniel (340).  Sola does not copy that database.  The rules
below are a compact, independently written encoding of the same public
versification facts: a base rule per chapter plus a few exception anchors.

The mapping follows the same "last anchor at or before the requested verse"
behavior used by MyBible, so a chapter with a title verse maps to the first
numbered verse of the other tradition and the remaining verses shift by the
same offset.
"""

from __future__ import annotations

from dataclasses import dataclass

JOB = 220
PSALMS = 230
SONG_OF_SOLOMON = 260
DANIEL = 340

BOOKS_WITH_DIFFERENT_NUMBERING = frozenset(
    {JOB, PSALMS, SONG_OF_SOLOMON, DANIEL}
)

# English psalms that carry a title in verse 1.  Russian Synodal numbering
# omits the title verse, so English verse 2 becomes Russian verse 1 and the
# whole chapter shifts by one.  The list is a public versification fact, not a
# copy of MyBible's table.
_ENGLISH_PSALM_TITLE_CHAPTERS = frozenset(
    {
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        11,
        12,
        17,
        18,
        19,
        20,
        21,
        29,
        30,
        33,
        35,
        37,
        38,
        39,
        40,
        41,
        43,
        44,
        45,
        46,
        47,
        48,
        52,
        54,
        55,
        56,
        57,
        58,
        60,
        61,
        62,
        63,
        64,
        66,
        67,
        68,
        69,
        74,
        75,
        76,
        79,
        80,
        82,
        83,
        84,
        86,
        87,
        88,
        89,
        91,
        101,
        107,
        139,
    }
)


@dataclass(frozen=True, slots=True)
class ChapterVerse:
    """A chapter and verse position."""

    chapter: int
    verse: int


@dataclass(frozen=True, slots=True)
class _Rule:
    """The base mapping for one target chapter."""

    chapter_delta: int
    first_verse: int
    verse_delta: int


@dataclass(frozen=True, slots=True)
class _Anchor:
    """An extra target-verse/source-position correspondence."""

    target_verse: int
    source_chapter: int
    source_verse: int


@dataclass(frozen=True, slots=True)
class _Direction:
    rules: dict[tuple[int, int], _Rule]
    exceptions: dict[tuple[int, int], tuple[_Anchor, ...]]


def _build_english_to_russian() -> _Direction:
    rules: dict[tuple[int, int], _Rule] = {}
    exceptions: dict[tuple[int, int], tuple[_Anchor, ...]] = {}

    # Psalms: English -> Russian.
    for chapter in range(3, 10):
        rules[(PSALMS, chapter)] = _Rule(0, 2, -1)
    for chapter in range(10, 114):
        rules[(PSALMS, chapter)] = (
            _Rule(1, 2, -1)
            if chapter in _ENGLISH_PSALM_TITLE_CHAPTERS
            else _Rule(1, 1, 0)
        )
    for chapter in (50, 51, 53, 59):
        rules[(PSALMS, chapter)] = _Rule(1, 3, -2)
    rules[(PSALMS, 114)] = _Rule(2, 1, 0)
    rules[(PSALMS, 115)] = _Rule(1, 1, 9)
    for chapter in range(116, 147):
        rules[(PSALMS, chapter)] = _Rule(1, 1, 0)
    rules[(PSALMS, 139)] = _Rule(1, 2, -1)
    rules[(PSALMS, 147)] = _Rule(0, 1, 11)

    exceptions[(PSALMS, 9)] = (_Anchor(22, 10, 1),)
    exceptions[(PSALMS, 86)] = (_Anchor(2, 87, 2),)
    exceptions[(PSALMS, 89)] = (_Anchor(6, 90, 5), _Anchor(6, 90, 6))
    exceptions[(PSALMS, 113)] = (_Anchor(9, 115, 1),)

    # Job: English -> Russian.
    rules[(JOB, 39)] = _Rule(0, 1, 0)
    exceptions[(JOB, 39)] = (_Anchor(31, 40, 1),)
    rules[(JOB, 40)] = _Rule(0, 1, 5)
    exceptions[(JOB, 40)] = (_Anchor(20, 41, 1),)
    rules[(JOB, 41)] = _Rule(0, 1, 8)

    # Song of Solomon: English -> Russian.
    rules[(SONG_OF_SOLOMON, 1)] = _Rule(0, 1, 1)
    rules[(SONG_OF_SOLOMON, 6)] = _Rule(0, 1, 0)
    exceptions[(SONG_OF_SOLOMON, 6)] = (_Anchor(12, 6, 12),)
    rules[(SONG_OF_SOLOMON, 7)] = _Rule(-1, 1, 12)
    exceptions[(SONG_OF_SOLOMON, 7)] = (_Anchor(2, 7, 1),)

    # Daniel: English -> Russian.
    rules[(DANIEL, 3)] = _Rule(0, 1, 0)
    exceptions[(DANIEL, 3)] = (_Anchor(31, 4, 1),)
    rules[(DANIEL, 4)] = _Rule(0, 1, 3)

    return _Direction(rules, exceptions)


def _build_russian_to_english() -> _Direction:
    rules: dict[tuple[int, int], _Rule] = {}
    exceptions: dict[tuple[int, int], tuple[_Anchor, ...]] = {}

    # Psalms: Russian -> English.
    for chapter in range(3, 10):
        rules[(PSALMS, chapter)] = _Rule(0, 1, 1)
    rules[(PSALMS, 10)] = _Rule(-1, 1, 21)
    for chapter in range(11, 115):
        rules[(PSALMS, chapter)] = _Rule(
            -1,
            1,
            1 if chapter - 1 in _ENGLISH_PSALM_TITLE_CHAPTERS else 0,
        )
    rules[(PSALMS, 115)] = _Rule(-2, 1, 8)
    rules[(PSALMS, 116)] = _Rule(-2, 1, 0)
    for chapter in range(117, 148):
        rules[(PSALMS, chapter)] = _Rule(-1, 1, 0)
    rules[(PSALMS, 140)] = _Rule(-1, 1, 1)

    exceptions[(PSALMS, 51)] = (_Anchor(1, 50, 3),)
    exceptions[(PSALMS, 52)] = (_Anchor(1, 51, 3),)
    exceptions[(PSALMS, 54)] = (_Anchor(1, 53, 3),)
    exceptions[(PSALMS, 60)] = (_Anchor(1, 59, 3),)
    exceptions[(PSALMS, 87)] = (_Anchor(2, 86, 2),)
    exceptions[(PSALMS, 90)] = (_Anchor(5, 89, 6), _Anchor(6, 89, 6))
    exceptions[(PSALMS, 116)] = (_Anchor(10, 115, 1),)
    exceptions[(PSALMS, 147)] = (_Anchor(12, 147, 1),)

    # Job: Russian -> English.
    rules[(JOB, 39)] = _Rule(0, 1, 0)
    rules[(JOB, 40)] = _Rule(-1, 1, 30)
    exceptions[(JOB, 40)] = (_Anchor(6, 40, 1),)
    rules[(JOB, 41)] = _Rule(-1, 1, 19)
    exceptions[(JOB, 41)] = (_Anchor(9, 41, 1),)

    # Song of Solomon: Russian -> English.
    rules[(SONG_OF_SOLOMON, 1)] = _Rule(0, 2, -1)
    rules[(SONG_OF_SOLOMON, 6)] = _Rule(0, 1, 0)
    exceptions[(SONG_OF_SOLOMON, 6)] = (_Anchor(13, 7, 1),)
    rules[(SONG_OF_SOLOMON, 7)] = _Rule(0, 1, 1)

    # Daniel: Russian -> English.
    rules[(DANIEL, 3)] = _Rule(0, 1, 0)
    rules[(DANIEL, 4)] = _Rule(-1, 1, 30)
    exceptions[(DANIEL, 4)] = (_Anchor(4, 4, 1),)

    return _Direction(rules, exceptions)


_ENGLISH_TO_RUSSIAN = _build_english_to_russian()
_RUSSIAN_TO_ENGLISH = _build_russian_to_english()


def _map(
    book_number: int,
    chapter: int,
    verse: int,
    direction: _Direction,
) -> ChapterVerse:
    if chapter <= 0 or verse <= 0:
        return ChapterVerse(chapter, verse)

    key = (book_number, chapter)
    rule = direction.rules.get(key)
    if rule is None:
        return ChapterVerse(chapter, verse)

    anchors: list[tuple[int, int, int]] = [
        (
            rule.first_verse,
            chapter + rule.chapter_delta,
            rule.first_verse + rule.verse_delta,
        )
    ]
    anchors.extend(
        (anchor.target_verse, anchor.source_chapter, anchor.source_verse)
        for anchor in direction.exceptions.get(key, ())
    )

    chosen: tuple[int, int, int] | None = None
    for anchor in anchors:
        if anchor[0] <= verse:
            chosen = anchor
    if chosen is None:
        return ChapterVerse(chapter, verse)

    target_verse, source_chapter, source_verse = chosen
    return ChapterVerse(
        source_chapter,
        source_verse + (verse - target_verse),
    )


class RussianNumbering:
    """Convert positions between English and Russian verse numbering."""

    def to_russian(self, book_number: int, chapter: int, verse: int) -> ChapterVerse:
        """Map an English-numbered position to Russian numbering."""
        return _map(int(book_number), int(chapter), int(verse), _ENGLISH_TO_RUSSIAN)

    def to_english(self, book_number: int, chapter: int, verse: int) -> ChapterVerse:
        """Map a Russian-numbered position to English numbering."""
        return _map(int(book_number), int(chapter), int(verse), _RUSSIAN_TO_ENGLISH)

    @staticmethod
    def has_different_numbering(book_number: int) -> bool:
        """Return True for the books whose verse divisions differ."""
        return int(book_number) in BOOKS_WITH_DIFFERENT_NUMBERING


_DEFAULT = RussianNumbering()


def to_russian_numbering(
    book_number: int, chapter: int, verse: int
) -> ChapterVerse:
    """Convenience wrapper for :meth:`RussianNumbering.to_russian`."""
    return _DEFAULT.to_russian(book_number, chapter, verse)


def to_english_numbering(
    book_number: int, chapter: int, verse: int
) -> ChapterVerse:
    """Convenience wrapper for :meth:`RussianNumbering.to_english`."""
    return _DEFAULT.to_english(book_number, chapter, verse)


def books_with_different_numbering() -> tuple[int, ...]:
    """Return the book numbers that have a numbering correspondence."""
    return tuple(sorted(BOOKS_WITH_DIFFERENT_NUMBERING))
