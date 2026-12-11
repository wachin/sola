"""Platform and Python-version support policy."""

from __future__ import annotations

import sys

WINDOWS_MAX_PYTHON = (3, 12)


def python_support_error(
    platform: str | None = None,
    version: tuple[int, int] | None = None,
) -> str | None:
    """Return a user-facing error when the runtime is outside the policy."""
    platform = sys.platform if platform is None else platform
    version = tuple(version or sys.version_info[:2])[:2]

    if platform == "win32" and version > WINDOWS_MAX_PYTHON:
        return (
            "Sola Study Bible for Windows currently supports Python 3.11 and "
            "3.12. Python 3.13+ has not been validated on Windows yet; use "
            "Python 3.12 for now. Linux and macOS may use Python 3.13."
        )
    return None


def require_supported_python(
    platform: str | None = None,
    version: tuple[int, int] | None = None,
) -> None:
    """Raise RuntimeError when the current Windows Python is unsupported."""
    message = python_support_error(platform=platform, version=version)
    if message is not None:
        raise RuntimeError(message)
