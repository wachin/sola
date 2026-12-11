"""Discover MyBible modules and read their INFO metadata."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path

from .connection import connect_readonly
from .errors import ModuleError, UnsupportedModuleError
from .info import read_info
from .models import Module, ModuleKind, ScanFailure, freeze_info

EXCLUDED_DIRS = {
    ".git",
    ".pytest_cache",
    ".venv",
    "__pycache__",
    "runtime",
    "user",
}

# Longest suffixes first so classification is deterministic.
SUFFIX_KINDS: tuple[tuple[str, ModuleKind], ...] = (
    (".crossreferences", ModuleKind.CROSS_REFERENCES),
    (".commentaries", ModuleKind.COMMENTARIES),
    (".subheadings", ModuleKind.SUBHEADINGS),
    (".dictionary", ModuleKind.DICTIONARY),
    (".devotions", ModuleKind.DEVOTIONS),
    (".bundle", ModuleKind.BUNDLE),
    (".plan", ModuleKind.PLAN),
)


def is_runtime_artifact(path: Path) -> bool:
    """Return True for generated files that are never modules."""
    name = path.name
    lower = name.lower()
    return (
        name.startswith("-")
        or lower == "referencedata.sqlite3"
        or lower.endswith(
            (".search", ".new", "-journal", "-wal", "-shm", ".cache.sqlite3")
        )
    )


def _module_stem(path: Path) -> str:
    name = path.name
    lower = name.lower()
    if lower.endswith(".bundle.zip"):
        return name[: -len(".bundle.zip")]
    if lower.endswith(".sqlite3"):
        return name[: -len(".sqlite3")]
    raise UnsupportedModuleError(f"not a MyBible module: {name}")


def classify_module(path: Path) -> ModuleKind:
    lower = path.name.lower()
    if lower.endswith(".bundle.zip"):
        return ModuleKind.BUNDLE
    if not lower.endswith(".sqlite3"):
        raise UnsupportedModuleError(f"not a MyBible module: {path.name}")

    stem = _module_stem(path).lower()
    for suffix, kind in SUFFIX_KINDS:
        if stem.endswith(suffix):
            return kind
    return ModuleKind.BIBLE


def module_abbreviation(path: Path) -> str:
    stem = _module_stem(path)
    lower = stem.lower()
    for suffix, _kind in SUFFIX_KINDS:
        if lower.endswith(suffix):
            return stem[: -len(suffix)]
    return stem


def iter_module_paths(root: Path) -> list[Path]:
    """Return module candidates below *root*, excluding sidecars and user data."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ModuleError(f"module directory does not exist: {root}")

    paths: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            name
            for name in dirnames
            if name not in EXCLUDED_DIRS and not name.startswith(".")
        )
        for filename in sorted(filenames):
            path = Path(dirpath) / filename
            lower = filename.lower()
            if not lower.endswith((".sqlite3", ".bundle.zip")):
                continue
            if is_runtime_artifact(path):
                continue
            paths.append(path)
    return paths


def load_module(path: Path) -> Module:
    """Load one module and read its INFO metadata."""
    path = path.expanduser().resolve()
    kind = classify_module(path)
    if kind is ModuleKind.BUNDLE:
        return Module(
            path=path,
            kind=kind,
            abbreviation=module_abbreviation(path),
            info=freeze_info({}),
        )

    with closing(connect_readonly(path)) as connection:
        info = read_info(connection)

    return Module(
        path=path,
        kind=kind,
        abbreviation=module_abbreviation(path),
        info=freeze_info(info),
    )


@dataclass
class ModuleRegistry:
    """A scanned directory of modules with typed failures."""

    root: Path
    modules: list[Module] = field(default_factory=list)
    failures: list[ScanFailure] = field(default_factory=list)

    @classmethod
    def scan(cls, root: Path) -> ModuleRegistry:
        registry = cls(Path(root).expanduser().resolve())
        registry.refresh()
        return registry

    def refresh(self) -> None:
        self.modules.clear()
        self.failures.clear()
        for path in iter_module_paths(self.root):
            try:
                self.modules.append(load_module(path))
            except (ModuleError, sqlite3.Error, OSError) as exc:
                self.failures.append(ScanFailure(path=path, message=str(exc)))
        self.modules.sort(key=lambda module: module.abbreviation.casefold())
        self.failures.sort(key=lambda failure: str(failure.path))

    def by_kind(self, kind: ModuleKind) -> list[Module]:
        return [module for module in self.modules if module.kind is kind]

    def find(self, abbreviation: str) -> Module | None:
        wanted = abbreviation.casefold()
        for module in self.modules:
            if module.abbreviation.casefold() == wanted:
                return module
        return None

    def __iter__(self):
        return iter(self.modules)

    def __len__(self) -> int:
        return len(self.modules)


def scan_modules(root: Path) -> ModuleRegistry:
    return ModuleRegistry.scan(root)
