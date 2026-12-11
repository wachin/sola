"""Tests for the independent English/Russian numbering map."""

from __future__ import annotations

import pytest

from sola.reference.numbering import (
    DANIEL,
    JOB,
    PSALMS,
    SONG_OF_SOLOMON,
    ChapterVerse,
    RussianNumbering,
    books_with_different_numbering,
)

NUMBERING = RussianNumbering()


@pytest.mark.parametrize(
    ("book", "chapter", "verse", "expected"),
    [
        (PSALMS, 3, 2, ChapterVerse(3, 1)),
        (PSALMS, 9, 22, ChapterVerse(10, 1)),
        (PSALMS, 10, 1, ChapterVerse(11, 1)),
        (PSALMS, 50, 3, ChapterVerse(51, 1)),
        (PSALMS, 86, 2, ChapterVerse(87, 2)),
        (PSALMS, 113, 9, ChapterVerse(115, 1)),
        (PSALMS, 114, 1, ChapterVerse(116, 1)),
        (PSALMS, 115, 1, ChapterVerse(116, 10)),
        (PSALMS, 139, 2, ChapterVerse(140, 1)),
        (PSALMS, 147, 1, ChapterVerse(147, 12)),
        (JOB, 39, 31, ChapterVerse(40, 1)),
        (JOB, 40, 1, ChapterVerse(40, 6)),
        (JOB, 41, 1, ChapterVerse(41, 9)),
        (SONG_OF_SOLOMON, 1, 1, ChapterVerse(1, 2)),
        (SONG_OF_SOLOMON, 7, 1, ChapterVerse(6, 13)),
        (DANIEL, 3, 31, ChapterVerse(4, 1)),
        (DANIEL, 4, 1, ChapterVerse(4, 4)),
    ],
)
def test_to_russian(book: int, chapter: int, verse: int, expected: ChapterVerse) -> None:
    assert NUMBERING.to_russian(book, chapter, verse) == expected


@pytest.mark.parametrize(
    ("book", "chapter", "verse", "expected"),
    [
        (PSALMS, 3, 1, ChapterVerse(3, 2)),
        (PSALMS, 10, 1, ChapterVerse(9, 22)),
        (PSALMS, 51, 1, ChapterVerse(50, 3)),
        (PSALMS, 52, 1, ChapterVerse(51, 3)),
        (PSALMS, 87, 2, ChapterVerse(86, 2)),
        (PSALMS, 90, 5, ChapterVerse(89, 6)),
        (PSALMS, 115, 1, ChapterVerse(113, 9)),
        (PSALMS, 116, 10, ChapterVerse(115, 1)),
        (PSALMS, 140, 1, ChapterVerse(139, 2)),
        (PSALMS, 147, 12, ChapterVerse(147, 1)),
        (JOB, 40, 1, ChapterVerse(39, 31)),
        (JOB, 40, 6, ChapterVerse(40, 1)),
        (JOB, 41, 9, ChapterVerse(41, 1)),
        (SONG_OF_SOLOMON, 1, 2, ChapterVerse(1, 1)),
        (SONG_OF_SOLOMON, 6, 13, ChapterVerse(7, 1)),
        (DANIEL, 4, 1, ChapterVerse(3, 31)),
        (DANIEL, 4, 4, ChapterVerse(4, 1)),
    ],
)
def test_to_english(book: int, chapter: int, verse: int, expected: ChapterVerse) -> None:
    assert NUMBERING.to_english(book, chapter, verse) == expected


@pytest.mark.parametrize("book", [10, 20, 500, 730])
def test_books_without_differences_are_unchanged(book: int) -> None:
    assert NUMBERING.to_russian(book, 3, 2) == ChapterVerse(3, 2)
    assert NUMBERING.to_english(book, 3, 2) == ChapterVerse(3, 2)


@pytest.mark.parametrize(
    ("book", "chapter", "verse"),
    [
        (PSALMS, 1, 1),
        (PSALMS, 148, 1),
        (PSALMS, 150, 6),
        (PSALMS, 0, 0),
        (PSALMS, -1, 2),
    ],
)
def test_unmapped_positions_are_unchanged(
    book: int, chapter: int, verse: int
) -> None:
    assert NUMBERING.to_russian(book, chapter, verse) == ChapterVerse(chapter, verse)
    assert NUMBERING.to_english(book, chapter, verse) == ChapterVerse(chapter, verse)


def test_books_with_different_numbering() -> None:
    assert books_with_different_numbering() == (220, 230, 260, 340)
    assert NUMBERING.has_different_numbering(PSALMS)
    assert not NUMBERING.has_different_numbering(10)
