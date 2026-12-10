"""Tests for module discovery and metadata."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from sola_study_bible.data.connection import connect_readonly
from sola_study_bible.data.discovery import (
    ModuleRegistry,
    classify_module,
    is_runtime_artifact,
    module_abbreviation,
)
from sola_study_bible.data.models import ModuleKind

REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLIC_MODULES = REPO_ROOT / "public_modules"


@pytest.mark.parametrize(
    ("filename", "kind"),
    [
        ("KJV+.SQLite3", ModuleKind.BIBLE),
        ("Strong.dictionary.SQLite3", ModuleKind.DICTIONARY),
        ("DV-c.commentaries.SQLite3", ModuleKind.COMMENTARIES),
        ("KJV-s.subheadings.SQLite3", ModuleKind.SUBHEADINGS),
        ("OBX.crossreferences.SQLite3", ModuleKind.CROSS_REFERENCES),
        ("BRP-1y.plan.SQLite3", ModuleKind.PLAN),
        ("DBEE-d.devotions.SQLite3", ModuleKind.DEVOTIONS),
        ("Pack.bundle.zip", ModuleKind.BUNDLE),
    ],
)
def test_classify_module(filename: str, kind: ModuleKind) -> None:
    assert classify_module(Path(filename)) is kind


@pytest.mark.parametrize(
    ("filename", "abbreviation"),
    [
        ("KJV+.SQLite3", "KJV+"),
        ("KJV1611.SQLite3", "KJV1611"),
        ("Strong.dictionary.SQLite3", "Strong"),
        ("DV-c.commentaries.SQLite3", "DV-c"),
        ("OBX.crossreferences.SQLite3", "OBX"),
        ("BRP-1y.plan.SQLite3", "BRP-1y"),
    ],
)
def test_module_abbreviation(filename: str, abbreviation: str) -> None:
    assert module_abbreviation(Path(filename)) == abbreviation


@pytest.mark.parametrize(
    "filename",
    [
        "-downloads.cache.SQLite3",
        "-book-chapter-verse-count.cache.SQLite3",
        "ReferenceData.SQLite3",
        "KJV+.SQLite3.search",
        "dictionaries_lookup.SQLite3.new",
        "KJV+.SQLite3-journal",
        "KJV+.SQLite3-wal",
        "KJV+.SQLite3-shm",
    ],
)
def test_runtime_artifacts_are_ignored(filename: str) -> None:
    assert is_runtime_artifact(Path(filename))


def test_scan_public_modules() -> None:
    registry = ModuleRegistry.scan(PUBLIC_MODULES)

    assert registry.failures == []
    assert {module.abbreviation for module in registry} == {"KJV+", "KJV1611"}
    assert all(module.kind is ModuleKind.BIBLE for module in registry)


def test_public_module_info() -> None:
    registry = ModuleRegistry.scan(PUBLIC_MODULES)
    kjv_plus = registry.find("kjv+")
    kjv_old = registry.find("KJV1611")

    assert kjv_plus is not None
    assert kjv_old is not None
    assert kjv_plus.description == "King James Version"
    assert kjv_old.description == "Bible King James 1611"
    assert kjv_plus.language == "en"
    assert kjv_plus.info_bool("strong_numbers") is True
    assert kjv_old.info_bool("strong_numbers") is False


def test_connection_is_read_only() -> None:
    module = ModuleRegistry.scan(PUBLIC_MODULES).find("KJV+")
    assert module is not None

    before = module.path.stat().st_mtime_ns
    with closing(connect_readonly(module.path)) as connection:
        with pytest.raises(sqlite3.OperationalError):
            connection.execute("CREATE TABLE _sola_write_probe (id INTEGER)")
        with pytest.raises(sqlite3.OperationalError):
            connection.execute("DELETE FROM verses")

    assert module.path.stat().st_mtime_ns == before


def test_broken_module_is_reported(tmp_path: Path) -> None:
    (tmp_path / "broken.SQLite3").write_text("not sqlite", encoding="utf-8")

    registry = ModuleRegistry.scan(tmp_path)

    assert registry.modules == []
    assert len(registry.failures) == 1
    assert registry.failures[0].path.name == "broken.SQLite3"
