"""Read-only access to Bible module tables."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager

from .connection import connect_readonly
from .errors import SchemaError, UnsupportedModuleError
from .models import Book, Module, ModuleKind, Verse


def _table_names(connection: sqlite3.Connection) -> set[str]:
    return {
        row[0].lower()
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }


def _column_names(connection: sqlite3.Connection, table: str) -> set[str]:
    return {
        row[1].lower()
        for row in connection.execute(f'PRAGMA table_info("{table}")')
    }


def _as_bool(value: object, default: bool = True) -> bool:
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes", "on"}
    return bool(value)


class BibleRepository:
    """A typed, read-only view of one Bible module."""

    def __init__(self, module: Module) -> None:
        if module.kind is not ModuleKind.BIBLE:
            raise UnsupportedModuleError(
                f"{module.path.name} is not a Bible module"
            )
        self.module = module

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        with closing(connect_readonly(self.module.path)) as connection:
            yield connection

    def _book_table(self, connection: sqlite3.Connection) -> str:
        tables = _table_names(connection)
        if "books_all" in tables:
            return "books_all"
        if "books" in tables:
            return "books"
        raise SchemaError("Bible module has no BOOKS or BOOKS_ALL table")

    def books(self) -> list[Book]:
        with self._connection() as connection:
            table = self._book_table(connection)
            columns = _column_names(connection, table)
            missing = {"book_number", "short_name"} - columns
            if missing:
                raise SchemaError(
                    f"{table} is missing columns: {', '.join(sorted(missing))}"
                )
            if "long_name" not in columns and "title" not in columns:
                raise SchemaError(
                    f"{table} needs a long_name or title column"
                )

            selected = [
                name
                for name in (
                    "book_number",
                    "short_name",
                    "long_name",
                    "title",
                    "book_color",
                    "is_present",
                    "sorting_order",
                )
                if name in columns
            ]
            rows = connection.execute(
                f"SELECT {', '.join(selected)} FROM {table}"
            ).fetchall()

        books = []
        for row in rows:
            data = dict(row)
            short_name = str(data.get("short_name") or "")
            long_name = str(
                data.get("title")
                or data.get("long_name")
                or short_name
            )
            books.append(
                Book(
                    number=int(data["book_number"]),
                    short_name=short_name,
                    long_name=long_name,
                    color=(
                        str(data["book_color"])
                        if data.get("book_color") is not None
                        else None
                    ),
                    is_present=_as_bool(data.get("is_present")),
                    sorting_order=(
                        int(data["sorting_order"])
                        if data.get("sorting_order") is not None
                        else None
                    ),
                )
            )

        books.sort(
            key=lambda book: (
                book.sorting_order if book.sorting_order is not None else book.number,
                book.number,
            )
        )
        return books

    def book(self, book_number: int) -> Book | None:
        return next(
            (book for book in self.books() if book.number == book_number),
            None,
        )

    def book_by_short_name(self, short_name: str) -> Book | None:
        wanted = short_name.casefold()
        return next(
            (book for book in self.books() if book.short_name.casefold() == wanted),
            None,
        )

    def verses(
        self,
        book_number: int,
        chapter: int,
        start_verse: int | None = None,
        end_verse: int | None = None,
    ) -> list[Verse]:
        clauses = ["book_number = ?", "chapter = ?"]
        parameters: list[int] = [book_number, chapter]
        if start_verse is not None:
            clauses.append("verse >= ?")
            parameters.append(start_verse)
        if end_verse is not None:
            clauses.append("verse <= ?")
            parameters.append(end_verse)

        with self._connection() as connection:
            rows = connection.execute(
                "SELECT book_number, chapter, verse, text FROM verses "
                f"WHERE {' AND '.join(clauses)} ORDER BY verse",
                parameters,
            ).fetchall()

        return [
            Verse(
                book_number=int(row["book_number"]),
                chapter=int(row["chapter"]),
                verse=int(row["verse"]),
                text=str(row["text"] or ""),
            )
            for row in rows
        ]

    def chapter(self, book_number: int, chapter: int) -> list[Verse]:
        return self.verses(book_number, chapter)

    def verse(self, book_number: int, chapter: int, verse: int) -> Verse | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT book_number, chapter, verse, text FROM verses "
                "WHERE book_number = ? AND chapter = ? AND verse = ?",
                (book_number, chapter, verse),
            ).fetchone()
        if row is None:
            return None
        return Verse(
            book_number=int(row["book_number"]),
            chapter=int(row["chapter"]),
            verse=int(row["verse"]),
            text=str(row["text"] or ""),
        )

    def chapter_count(self, book_number: int) -> int:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT MAX(chapter) FROM verses WHERE book_number = ?",
                (book_number,),
            ).fetchone()
        return int(row[0] or 0)

    def last_chapter(self, book_number: int) -> int:
        return self.chapter_count(book_number)

    def last_verse(self, book_number: int, chapter: int) -> int:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT MAX(verse) FROM verses WHERE book_number = ? AND chapter = ?",
                (book_number, chapter),
            ).fetchone()
        return int(row[0] or 0)

    def verse_count(self, book_number: int, chapter: int) -> int:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM verses WHERE book_number = ? AND chapter = ?",
                (book_number, chapter),
            ).fetchone()
        return int(row[0] or 0)

    def verse_count_for_book(self, book_number: int) -> int:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM verses WHERE book_number = ?",
                (book_number,),
            ).fetchone()
        return int(row[0] or 0)
