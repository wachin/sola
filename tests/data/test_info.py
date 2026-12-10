"""Tests for INFO parsing."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from sola_study_bible.data.connection import connect_readonly
from sola_study_bible.data.info import parse_bool, read_info


def test_duplicate_info_last_value_wins(tmp_path: Path) -> None:
    path = tmp_path / "Duplicate.SQLite3"
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE info (name TEXT, value TEXT);
        INSERT INTO info VALUES ('description', 'first');
        INSERT INTO info VALUES ('description', 'second');
        INSERT INTO info VALUES ('strong_numbers', 'true');
        """
    )
    connection.commit()
    connection.close()

    with (
        closing(connect_readonly(path)) as connection,
        pytest.warns(RuntimeWarning, match="duplicate INFO key"),
    ):
        info = read_info(connection)

    assert info["description"] == "second"
    assert info["strong_numbers"] == "true"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("true", True),
        ("TRUE", True),
        ("1", True),
        ("yes", True),
        ("false", False),
        ("0", False),
        ("garbage", False),
        (None, False),
    ],
)
def test_parse_bool(value: str | None, expected: bool) -> None:
    assert parse_bool(value) is expected
