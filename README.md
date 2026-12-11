<div align="center">

<img src="docs/assets/screenshots/sola-banner.png" alt="Sola Study Bible — a desktop workspace for MyBible modules" width="100%" />

# Sola Study Bible

**A calm, touch-first desktop workspace for MyBible modules.**

Bibles · Dictionaries · Commentaries · Notes

[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-E8710A?style=flat-square)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![PyQt6](https://img.shields.io/badge/PyQt6-6.x-41CD52?style=flat-square&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Platform: Windows | macOS | Linux](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-4B5563?style=flat-square)](#platform-support)
[![Status: early development](https://img.shields.io/badge/Status-early%20development-E8710A?style=flat-square)](#project-status)
[![Tests](https://github.com/wachin/sola/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/wachin/sola/actions/workflows/tests.yml)
[![Lint: ruff clean](https://img.shields.io/badge/Lint-ruff%20clean-261230?style=flat-square)](pyproject.toml)

</div>

---

## Why Sola?

MyBible is a capable Android Bible-study app with a rich ecosystem of SQLite
modules. There is no native desktop version, and moving a study library to a
new format is unnecessary work.

**Sola Study Bible is an independent desktop companion for those modules.** It
opens MyBible `.SQLite3` files directly, keeps them read-only, and is being built
around one focused study window:

- **Bibles** in the main reading pane.
- **Commentaries** beside the text.
- **Dictionaries** for words, Strong's numbers, and topics.
- **Notes** in a Markdown workspace that stays with the passage.

The goal is simple: a fast, legible, keyboard-and-touch-friendly study desk for
Windows, macOS, and Linux, without converting your library or locking it into a
new format.

> Sola Study Bible is not affiliated with or endorsed by the MyBible project.
> It reads the public MyBible module format and ships no MyBible code or icons.

[Read the full project rationale →](docs/why-sola/WHY_SOLA.md)

## Project status

> **Early development.** The read-only data layer is working and tested. The
> PyQt6 interface is the next milestone. Star or watch the repository to follow
> progress.

| | |
| --- | --- |
| **Current focus** | Desktop UI and verse-tag rendering |
| **Data layer** | Bible discovery, INFO metadata, books, chapters, verses |
| **Module support** | Bible modules first; dictionaries/commentaries next |
| **Platforms** | Windows 10/11, macOS 12+, Linux |
| **License** | GPL-3.0 |

### Working today

- [x] Read-only discovery and classification of MyBible modules.
- [x] `INFO` metadata parsing with strict booleans.
- [x] Bible books, chapters, verse ranges, counts, and lookups.
- [x] Safe handling of `books_all` and `books` schema variants.
- [x] 94 original SVG icons with light and dark themes.
- [x] Module-derived book-name index, English/Russian verse numbering, and Unicode search keys.
- [x] 217 tests and a clean `ruff` run, with CI on Windows, macOS, and Linux.

### Next

- [ ] Render MyBible verse tags (`<S>`, `<f>`, `<n>`, `<e>`, and friends).
- [ ] Dictionary and commentary access.
- [ ] Four-pane PyQt6 workspace.
- [ ] Search and derived reference indexes.
- [ ] Notes, reading plans, and settings.
- [ ] Windows installer, macOS DMG, and Linux packaging.

See the [roadmap](ROADMAP.md) for the full milestone plan.

## Platform support

Sola is designed as a **first-class desktop application on Windows, macOS, and
Linux**; none of the three is a secondary port.

| Platform | Python | Status | Planned distribution |
| --- | --- | --- | --- |
| **Windows 10/11** | 3.11–3.12 | First-class target | Portable ZIP and signed installer |
| **macOS 12+** | 3.11–3.13 | First-class target | Signed and notarized `.app` in a DMG |
| **Linux** | 3.11–3.14 | First-class target | `.deb` and AppImage |

> **Windows Python cap:** Windows is supported and tested on Python 3.11 and
> 3.12. Python 3.13+ is intentionally blocked on Windows until a dedicated
> compatibility pass is completed. Linux may use Python 3.14; macOS uses 3.13 for now.

The UI adapts to platform conventions: Windows and Linux use the in-window
toolbar and frameless layout, while macOS uses the native title bar and
application menu for standard app commands. The same module format, data model,
and four-pane workflow are used everywhere.

See [docs/PLATFORMS.md](docs/PLATFORMS.md) for the support matrix, data paths,
window chrome, signing, and packaging details.

## Quick start

### Requirements

- Python 3.11 or newer, with these platform limits:
  - Windows: 3.11–3.12 only for now
  - macOS: 3.11–3.13
  - Linux: 3.11–3.14
- PyQt6
- SQLite (included with Python)
- Windows 10/11 (64-bit), macOS 12+, or Linux (x86_64)

### Install for development

```bash
git clone https://github.com/wachin/sola.git
cd sola

python3 -m venv .venv          # Linux / macOS

# Windows: create the environment with Python 3.12
# py -3.12 -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"
```

### Run the checks

```bash
pytest
ruff check src tests tools
```

The public sample modules in `public_modules/` are used by the integration
tests. They are development fixtures and are not part of a release binary.

For an optional full-corpus run against a private module repository, see
[private_modules/README.md](private_modules/README.md).

## Try the data layer

The first usable slice is the read-only module API:

```python
from pathlib import Path

from sola.data import BibleRepository, ModuleRegistry

registry = ModuleRegistry.scan(Path("public_modules"))
module = registry.find("KJV+")

if module is not None:
    bible = BibleRepository(module)
    verses = bible.chapter(10, 1)  # Genesis 1
    print(verses[0].text)
```

Verse text still contains MyBible inline tags such as `<S>` and `<f>`; rendering
those tags is the next layer.

## Architecture

```text
src/sola/
├── data/                  # MyBible SQLite access; no Qt imports
├── reference/             # Book names, verse numbering, search keys
├── render/                # Verse-tag and HTML rendering (next)
├── services/              # Navigation, lookup, notes, settings (next)
├── storage/               # Application database and migrations (next)
├── ui/                    # PyQt6 widgets and icon loader
└── resources/icons/       # Runtime SVG icon package data

tests/                     # Data-layer and repository tests
docs/                      # Design, provenance, module reference
tools/                     # Maintenance scripts
```

The runtime icons are package data, not repository-relative assets. The design
notes, screenshots, and MyBible reference material live under [`docs/`](docs).
Reference data is built from installed modules and compact public
versification rules; MyBible's `ReferenceData.SQLite3` is not shipped. See
[docs/REFERENCE_DATA.md](docs/REFERENCE_DATA.md) and
[docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) for the full target
layout.

## Design language

Sola uses a deliberately small visual vocabulary:

- **Primary** `#2D3A52` on light, `#F2EFE6` on dark.
- **Accent** `#E8710A` for active states and long-press affordances.
- **24 px** icon grid, **1.75 px** strokes, rounded caps and joins.
- Touch targets of **44–48 px**, with a four-pane layout built for both mouse
  and touch.

The full set, provenance, and contact sheets are in
[docs/assets/icons/README.md](docs/assets/icons/README.md) and
[docs/ASSETS.md](docs/ASSETS.md).

## Contributing

Contributions are welcome, especially around:

- MyBible schema edge cases and fixture modules.
- Verse-tag rendering and reference resolution.
- PyQt6 accessibility, touch behavior, and Windows/macOS testing.
- Packaging and CI.

Before opening a pull request:

1. Run `pytest` and `ruff check src tests tools`.
2. Keep private modules and personal data out of commits.
3. Preserve the asset provenance rules in [docs/ASSETS.md](docs/ASSETS.md).

If you are unsure where a change belongs, open an issue with the passage or
module format that motivated it.

## License

Sola Study Bible is free software under the **GNU General Public License v3.0**.
See [LICENSE](LICENSE).

The icon artwork is original to this project. MyBible is a separate freeware
application; its custom icons are not redistributed here. See
[docs/ASSETS.md](docs/ASSETS.md) for the provenance record.

## Documentation

- [Why Sola Study Bible?](docs/why-sola/WHY_SOLA.md)
- [Reference data](docs/REFERENCE_DATA.md)
- [Project structure](docs/PROJECT_STRUCTURE.md)
- [Roadmap](ROADMAP.md)
- [Asset provenance](docs/ASSETS.md)
- [MyBible module format reference](<docs/reference/mybible/MyBible Modules Format.md>)

---

<div align="center">

**Built for careful reading, with your library kept yours.**

If this project is useful to you, a ⭐ helps other Bible-software developers find it.

</div>
