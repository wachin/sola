# Reference data

Sola needs three kinds of reference data that MyBible keeps in its shipped
`ReferenceData.SQLite3`:

1. localized book names for recognizing Bible references;
2. the English/Russian verse-numbering correspondence for the four books whose
   verse divisions differ; and
3. Unicode-aware text matching for search.

Sola does **not** ship, copy, or import MyBible's database. This document
explains the independent implementation in [`src/sola/reference/`](../src/sola/reference).
The reverse-engineering record for MyBible itself is kept outside the public
source tree at `8vo/MyBible-decoded/REFERENCEDATA_ANALYSIS.md`.

## Book names

[`src/sola/reference/books.py`](../src/sola/reference/books.py) builds a
`BookNameIndex` from two sources:

- a small canonical English fallback (standard names and abbreviations);
- the long and short names in every installed Bible module.

This has two advantages over a bundled localized table: names match the
user's own modules, and Sola does not redistribute a third-party database.
Names are normalized with NFKC, case folding, punctuation removal, Roman
numeral conversion (`I John` → `1 John`), and whitespace collapsing.

```python
from pathlib import Path
from sola.data import ModuleRegistry
from sola.reference import build_book_name_index

registry = ModuleRegistry.scan(Path("public_modules"))
index = build_book_name_index(registry)

index.resolve("Gen")            # 10
index.resolve("1 Cor.")         # 530
index.resolve("Génesis")        # 10, when a Spanish module is installed
index.resolve("ambiguous name") # None
```

A name that maps to more than one book returns `None` rather than guessing.
Callers that need the candidates can use `index.candidates(name, language=...)`.
The optional language filter prefers a localized match and falls back to all
matches when that language is absent.

## English/Russian numbering

[`src/sola/reference/numbering.py`](../src/sola/reference/numbering.py)
covers Job, Psalms, Song of Solomon, and Daniel. It encodes the correspondence
as a compact base rule per chapter plus a handful of exception anchors, rather
than copying MyBible's 404 rows.

```python
from sola.reference import ChapterVerse, to_english_numbering, to_russian_numbering

to_russian_numbering(230, 3, 2)   # ChapterVerse(chapter=3, verse=1)
to_english_numbering(230, 10, 1)  # ChapterVerse(chapter=9, verse=22)
to_russian_numbering(230, 115, 1) # ChapterVerse(chapter=116, verse=10)
```

The mapping uses the same "last anchor at or before the verse" rule as
MyBible: a chapter whose English text carries a title in verse 1 maps English
verse 2 to Russian verse 1, and the rest of the chapter shifts by the same
offset. Positions in chapters without a rule are returned unchanged. Inputs
with a non-positive chapter or verse are also returned unchanged; callers
should validate positions against the module's actual verse counts.

The implementation reproduces every non-zero anchor in the observed
correspondence table while remaining an independent rule set. It is not a
claim of complete versification coverage: it covers the four books that
MyBible treats specially, not arbitrary Bible editions.

## Search

[`src/sola/reference/search.py`](../src/sola/reference/search.py) provides
`casefold_text`, `normalize_for_search`, and `contains_text`. Python's
`str.casefold()` folds Cyrillic, Greek, and other scripts correctly, so Sola
does not need MyBible's `case_insensitive_search_test` probe table.

```python
from sola.reference import contains_text

contains_text("Тестовая строка с Именем", "именем")  # True
contains_text("Die Straße", "STRASSE")               # True
```

## Public APK availability

MyBible publishes its Android APKs publicly at:

<https://mybible.zone/android/download/>

For example, the "With pre-installed Ukrainian and Russian modules" build used
for this research is available as `MyBible-5.8.7-uk-ru-pack`:

<https://dl.dropbox.com/scl/fi/ehihl7qv97qvegvol9stk/MyBible-5.8.7-uk-ru-pack.apk?rlkey=3wdb8f73124xtir80q1wgf4x0>

On Linux, right-click the downloaded `.apk` and choose **Extract here**. The
reference database is inside at:

```text
MyBible-5.8.7-uk-ru-pack/assets/data/ReferenceData.SQLite3
```

This is for interoperability research only. Sola does not ship, copy, or
redistribute that file.

## Data provenance

- No MyBible database file, SQL row dump, or source code is included.
- The canonical English book names and abbreviations are standard public
  reference data.
- Installed module names remain the property of their modules and are only
  read at runtime in memory.
- The numbering rules were independently written from the public fact that
  the Russian Synodal Psalter, Job, Song of Solomon, and Daniel use different
  verse divisions. They were validated against the observed behavior during
  interoperability research, but the table itself is not shipped.

## Tests

The reference layer is covered by `tests/reference/`. The full suite currently
passes with `217 passed` on Python 3.13.
