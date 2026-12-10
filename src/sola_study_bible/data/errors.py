"""Typed errors for the data layer."""

from __future__ import annotations


class SolaError(Exception):
    """Base class for application errors."""


class ModuleError(SolaError):
    """A module could not be opened or understood."""


class SchemaError(ModuleError):
    """A module is missing a required table or column."""


class UnsupportedModuleError(ModuleError):
    """A file is not a supported MyBible module."""
