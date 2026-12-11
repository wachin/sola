"""Read-only SQLite connections for MyBible modules."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect_readonly(path: Path, timeout: float = 5.0) -> sqlite3.Connection:
    """Open a module without allowing any write operation."""
    uri = f"{path.resolve().as_uri()}?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=timeout)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only=ON")
    return connection
