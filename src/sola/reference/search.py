"""Unicode-aware search helpers.

SQLite's built-in `LIKE` and `NOCASE` only fold ASCII letters, which is why
MyBible ships a small Russian test table to probe the behavior.  Sola does not
need a probe table: Python's `str.casefold()` folds Cyrillic, Greek, and other
scripts correctly, so searching can be done in application code.
"""

from __future__ import annotations

import unicodedata


def casefold_text(value: str) -> str:
    """Normalize compatibility characters and case-fold *value*."""
    return unicodedata.normalize("NFKC", value).casefold()


def normalize_for_search(value: str) -> str:
    """Collapse whitespace and case-fold *value* for comparisons."""
    return " ".join(casefold_text(value).split())


def contains_text(haystack: str, needle: str) -> bool:
    """Return True when *needle* occurs in *haystack* ignoring case."""
    if not needle:
        return True
    return normalize_for_search(needle) in normalize_for_search(haystack)
