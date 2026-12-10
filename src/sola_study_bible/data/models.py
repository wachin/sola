"""Shared domain models for the Sola data layer."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import MappingProxyType


class ModuleKind(str, Enum):
    BIBLE = "bible"
    DICTIONARY = "dictionary"
    COMMENTARIES = "commentaries"
    SUBHEADINGS = "subheadings"
    CROSS_REFERENCES = "crossreferences"
    PLAN = "plan"
    DEVOTIONS = "devotions"
    BUNDLE = "bundle"


@dataclass(frozen=True)
class Module:
    """A discovered MyBible module."""

    path: Path
    kind: ModuleKind
    abbreviation: str
    info: Mapping[str, str]

    @property
    def description(self) -> str:
        return self.info.get("description") or self.abbreviation

    @property
    def language(self) -> str | None:
        return self.info.get("language")

    def info_bool(self, key: str, default: bool = False) -> bool:
        value = self.info.get(key)
        if value is None:
            return default
        return value.strip().lower() in {"true", "1", "yes", "on"}


@dataclass(frozen=True)
class Book:
    number: int
    short_name: str
    long_name: str
    color: str | None = None
    is_present: bool = True
    sorting_order: int | None = None


@dataclass(frozen=True)
class Verse:
    book_number: int
    chapter: int
    verse: int
    text: str


@dataclass(frozen=True)
class ScanFailure:
    path: Path
    message: str


def freeze_info(info: Mapping[str, str]) -> Mapping[str, str]:
    return MappingProxyType(dict(info))
