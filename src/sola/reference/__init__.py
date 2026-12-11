"""Reference data that is independent of MyBible's shipped database.

MyBible ships a small `ReferenceData.SQLite3` asset containing book names,
English/Russian verse-numbering correspondences, and a legacy search probe.
Sola deliberately does not ship or copy that database.  Instead this package:

* builds a book-name index from the user's own Bible modules plus a small
  canonical English fallback;
* encodes the known English/Russian numbering differences as compact,
  independently written rules; and
* provides Unicode-aware matching helpers for search.

See `docs/REFERENCE_DATA.md` for the design and the reverse-engineering notes.
"""

from .books import (
    BookName,
    BookNameIndex,
    build_book_name_index,
    normalize_book_name,
)
from .numbering import (
    ChapterVerse,
    RussianNumbering,
    books_with_different_numbering,
    to_english_numbering,
    to_russian_numbering,
)
from .search import casefold_text, contains_text, normalize_for_search

__all__ = [
    "BookName",
    "BookNameIndex",
    "ChapterVerse",
    "RussianNumbering",
    "books_with_different_numbering",
    "build_book_name_index",
    "casefold_text",
    "contains_text",
    "normalize_book_name",
    "normalize_for_search",
    "to_english_numbering",
    "to_russian_numbering",
]
