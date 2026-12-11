"""Tests for Unicode-aware search helpers."""

from __future__ import annotations

from sola.reference.search import casefold_text, contains_text, normalize_for_search


def test_casefold_handles_cyrillic() -> None:
    assert casefold_text("Тестовая Строка") == "тестовая строка"
    assert contains_text("Тестовая строка с Именем", "именем")


def test_casefold_handles_german_sharp_s() -> None:
    assert casefold_text("Straße") == "strasse"
    assert contains_text("Die Straße", "STRASSE")


def test_normalize_for_search_collapses_whitespace() -> None:
    assert normalize_for_search("  Multiple\n spaces\t ") == "multiple spaces"


def test_empty_needle_matches() -> None:
    assert contains_text("anything", "")
    assert not contains_text("anything", "missing")
