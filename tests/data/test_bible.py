"""Tests for Bible module access."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from sola_study_bible.data.bible import BibleRepository
from sola_study_bible.data.discovery import ModuleRegistry
from sola_study_bible.data.models import Module, ModuleKind, freeze_info

REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLIC_MODULES = REPO_ROOT / "public_modules"


@pytest.fixture(scope="module")
def registry() -> ModuleRegistry:
    return ModuleRegistry.scan(PUBLIC_MODULES)


@pytest.fixture(scope="module", params=["KJV+", "KJV1611"])
def bible(request: pytest.FixtureRequest, registry: ModuleRegistry) -> BibleRepository:
    module = registry.find(request.param)
    assert isinstance(module, Module)
    return BibleRepository(module)


def test_books_are_complete(bible: BibleRepository) -> None:
    books = bible.books()

    assert len(books) == 66
    genesis = bible.book_by_short_name("Gen")
    psalms = bible.book(230)
    assert genesis is not None
    assert genesis.long_name == "Genesis"
    assert psalms is not None
    assert psalms.short_name in {"Ps", "Psa"}
    assert "Psalm" in psalms.long_name


def test_genesis_first_chapter(bible: BibleRepository) -> None:
    verses = bible.chapter(10, 1)

    assert len(verses) == 31
    assert verses[0].book_number == 10
    assert verses[0].chapter == 1
    assert verses[0].verse == 1
    assert "beginning" in verses[0].text.lower()
    assert [verse.verse for verse in verses] == list(range(1, 32))


def test_chapter_and_verse_counts(bible: BibleRepository) -> None:
    assert bible.chapter_count(10) == 50
    assert bible.last_chapter(10) == 50
    assert bible.verse_count(10, 1) == 31
    assert bible.last_verse(10, 1) == 31
    assert bible.verse_count_for_book(10) == 1533

    psalms = bible.book(230)
    assert psalms is not None
    assert bible.chapter_count(psalms.number) == 150
    assert bible.verse_count(psalms.number, 119) == 176


def test_verse_lookup(bible: BibleRepository) -> None:
    verse = bible.verse(10, 1, 1)
    missing = bible.verse(10, 1, 999)
    empty_chapter = bible.chapter(10, 999)

    assert verse is not None
    assert verse.verse == 1
    assert missing is None
    assert empty_chapter == []


def test_verse_range(bible: BibleRepository) -> None:
    verses = bible.verses(10, 1, start_verse=3, end_verse=5)

    assert [verse.verse for verse in verses] == [3, 4, 5]


def test_title_fallback_and_empty_verse(tmp_path: Path) -> None:
    path = tmp_path / "TitleBible.SQLite3"
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE info (name TEXT, value TEXT);
        INSERT INTO info VALUES ('description', 'Title Bible');
        CREATE TABLE books (
            book_number INTEGER,
            short_name TEXT,
            long_name TEXT,
            title TEXT
        );
        INSERT INTO books VALUES (10, 'Gen', '', 'Genesis');
        CREATE TABLE verses (
            book_number INTEGER,
            chapter INTEGER,
            verse INTEGER,
            text TEXT
        );
        INSERT INTO verses VALUES (10, 1, 1, '');
        """
    )
    connection.commit()
    connection.close()

    module = Module(
        path=path,
        kind=ModuleKind.BIBLE,
        abbreviation="TitleBible",
        info=freeze_info({"description": "Title Bible"}),
    )
    bible = BibleRepository(module)

    assert bible.books()[0].long_name == "Genesis"
    verses = bible.chapter(10, 1)
    assert len(verses) == 1
    assert verses[0].text == ""
