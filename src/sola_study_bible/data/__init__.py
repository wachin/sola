"""Read-only MyBible module access."""

from .bible import BibleRepository
from .discovery import (
    ModuleRegistry,
    classify_module,
    is_runtime_artifact,
    iter_module_paths,
    load_module,
    module_abbreviation,
    scan_modules,
)
from .errors import ModuleError, SchemaError, SolaError, UnsupportedModuleError
from .models import Book, Module, ModuleKind, ScanFailure, Verse

__all__ = [
    "BibleRepository",
    "Book",
    "Module",
    "ModuleError",
    "ModuleKind",
    "ModuleRegistry",
    "ScanFailure",
    "SchemaError",
    "SolaError",
    "UnsupportedModuleError",
    "Verse",
    "classify_module",
    "is_runtime_artifact",
    "iter_module_paths",
    "load_module",
    "module_abbreviation",
    "scan_modules",
]
