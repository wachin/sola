"""INFO table parsing and typed helpers."""

from __future__ import annotations

import sqlite3
import warnings

from .errors import SchemaError


def read_info(connection: sqlite3.Connection) -> dict[str, str]:
    """Read the module INFO table.

    SQLite table names are case-insensitive, so ``INFO`` and ``info`` are the
    same table. Duplicate names follow the documented "last row wins" policy.
    """
    try:
        rows = connection.execute("SELECT name, value FROM info").fetchall()
    except sqlite3.OperationalError as exc:
        raise SchemaError("module has no INFO table") from exc

    info: dict[str, str] = {}
    for row in rows:
        name = str(row[0]).strip()
        if not name:
            continue
        value = row[1]
        if name in info:
            warnings.warn(
                f"duplicate INFO key {name!r}; using the last value",
                RuntimeWarning,
                stacklevel=2,
            )
        info[name] = "" if value is None else str(value)

    if not info:
        raise SchemaError("module INFO table is empty")
    return info


def parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"true", "1", "yes", "on"}
