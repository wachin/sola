"""Tests for the platform Python support policy."""

from __future__ import annotations

import pytest

from sola.compat import python_support_error, require_supported_python


@pytest.mark.parametrize(
    ("platform", "version", "blocked"),
    [
        ("win32", (3, 11), False),
        ("win32", (3, 12), False),
        ("win32", (3, 13), True),
        ("win32", (3, 14), True),
        ("linux", (3, 13), False),
        ("linux", (3, 14), False),
        ("darwin", (3, 13), False),
    ],
)
def test_python_support_policy(
    platform: str, version: tuple[int, int], blocked: bool
) -> None:
    message = python_support_error(platform=platform, version=version)
    assert (message is not None) is blocked


def test_unsupported_windows_python_raises() -> None:
    with pytest.raises(RuntimeError, match="Python 3.13"):
        require_supported_python(platform="win32", version=(3, 13))


def test_supported_windows_python_does_not_raise() -> None:
    require_supported_python(platform="win32", version=(3, 12))
