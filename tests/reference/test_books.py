"""Tests for the module-derived book-name index."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from sola.data.bible import BibleRepository
from sola.data.discovery import ModuleRegistry
from sola.data.models import Module, ModuleKind, freeze_info
from sola.reference.books import (
    BookNameIndex,
    build_book_name_index,
    normalize_book_name,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLIC_MODULES = REPO_ROOT / "public_modules"


@pytest.fixture(scope="module")
def registry() -> ModuleRegistry:
    return ModuleRegistry.scan(PUBLIC_MODULES)


@pytest.mark.parametrize(
    ("name", "book_number"),
    [
        ("Genesis", 10),
        ("gen.", 10),
        ("1 Cor.", 530),
        ("I John", 690),
        ("Song of Songs", 260),
        ("Psalms", 230),
        ("Ps", 230),
        ("Revelation", 730),
    ],
)
def test_canonical_names_resolve(name: str, book_number: int) -> None:
    index = BookNameIndex.canonical()

    assert index.resolve(name) == book_number


def test_unknown_name_does_not_resolve() -> None:
    index = BookNameIndex.canonical()

    assert index.resolve("not a Bible book") is None


def test_ambiguous_name_does_not_resolve() -> None:
    index = BookNameIndex.canonical()
    index.add("Shared", 10)
    index.add("Shared", 20)

    assert index.resolve("shared") is None
    assert {entry.book_number for entry in index.candidates("shared")} == {10, 20}


def test_language_filter_disambiguates() -> None:
    index = BookNameIndex.canonical()
    index.add("Juan", 500, language="es")
    index.add("Juan", 690, language="pt")

    assert index.resolve("Juan") is None
    assert index.resolve("Juan", language="es") == 500
    assert index.resolve("Juan", language="pt") == 690


def test_book_names_come_from_modules(registry: ModuleRegistry) -> None:
    index = build_book_name_index(registry)

    assert index.resolve("Genesis") == 10
    assert index.resolve("Gen") == 10
    assert index.resolve("Psalms") == 230
    assert index.resolve("Ps") == 230
    assert "en" in index.languages()


def test_localized_names_come_from_a_module(tmp_path: Path) -> None:
    path = tmp_path / "Biblia.SQLite3"
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE info (name TEXT, value TEXT);
        INSERT INTO info VALUES ('description', 'Biblia de prueba');
        INSERT INTO info VALUES ('language', 'es');
        CREATE TABLE books (
            book_number INTEGER,
            short_name TEXT,
            long_name TEXT
        );
        INSERT INTO books VALUES (10, 'Gén', 'Génesis');
        INSERT INTO books VALUES (230, 'Sal', 'Salmos');
        """
    )
    connection.commit()
    connection.close()

    module = Module(
        path=path,
        kind=ModuleKind.BIBLE,
        abbreviation="Biblia",
        info=freeze_info({"language": "es"}),
    )
    index = BookNameIndex.canonical()
    index.add_bible(BibleRepository(module))

    assert index.resolve("Génesis") == 10
    assert index.resolve("Genesis") == 10
    assert index.resolve("Salmos") == 230
    assert "es" in index.languages()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  Genesis  ", "genesis"),
        ("1. John", "1 john"),
        ("1John", "1 john"),
        ("I John", "1 john"),
        ("II Kings", "2 kings"),
        ("SALMOS", "salmos"),
        ("1-Cor", "1 cor"),
    ],
)
def test_normalize_book_name(raw: str, expected: str) -> None:
    assert normalize_book_name(raw) == expected
