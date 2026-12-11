# Project structure

This is the target structure for Sola Study Bible. The application uses a Python
`src/` layout so that imports come from the package, not from the repository
root.

```text
sola/
├── .github/
│   └── workflows/tests.yml
├── src/
│   └── sola/
│       ├── __init__.py
│       ├── __main__.py              # python -m sola
│       ├── app.py                   # QApplication bootstrap
│       ├── compat.py                # platform/Python support policy
│       ├── config.py
│       ├── data/                    # SQLite/module parsing; no Qt imports
│       │   ├── discovery.py
│       │   ├── info.py
│       │   ├── bible.py
│       │   ├── dictionary.py
│       │   ├── commentary.py
│       │   ├── plan.py
│       │   └── normalization.py
│       ├── render/                  # pure tag/HTML rendering; no Qt imports
│       │   ├── verse_tags.py
│       │   ├── html.py
│       │   └── links.py
│       ├── services/                # use cases; no widget code
│       │   ├── navigation.py
│       │   ├── lookup.py
│       │   ├── notes.py
│       │   └── settings.py
│       ├── storage/                 # app database and migrations
│       │   ├── db.py
│       │   └── migrations.py
│       ├── ui/                      # PyQt6 widgets only
│       │   ├── main_window.py
│       │   ├── workspace.py
│       │   ├── icon_loader.py
│       │   ├── panes/
│       │   ├── widgets/
│       │   └── theme/
│       └── resources/               # package data shipped with the app
│           ├── icons/
│           │   ├── light/
│           │   │   └── *.svg
│           │   ├── dark/
│           │   │   └── *.svg
│           │   └── manifest.json
│           ├── themes/
│           └── fonts/
├── tests/
│   ├── unit/
│   │   ├── data/
│   │   ├── render/
│   │   ├── services/
│   │   └── ui/
│   ├── integration/
│   ├── fixtures/                    # small synthetic SQLite fixtures
│   ├── private_modules/             # opt-in corpus tests
│   └── test_repo_hygiene.py
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   ├── ASSETS.md
│   ├── PLATFORMS.md
│   ├── why-sola/                    # project rationale and its images
│   ├── assets/
│   │   ├── icons/                   # contact sheets and icon documentation
│   │   └── screenshots/
│   ├── design/                      # GUI mockups and design notes
│   └── reference/
│       └── mybible/                 # format docs and guidebook PDFs
├── tools/
│   └── icons/
│       └── update_sola_icons.py     # derives dark theme and metadata
├── packaging/
│   ├── windows/                     # Nuitka payload, ZIP, installer
│   ├── macos/                       # .app, signing, notarization, DMG
│   └── linux/                       # .deb and AppImage
├── public_modules/                  # public sample modules for development
├── private_modules/                 # ignored; local private corpus
├── pyproject.toml
├── pytest.ini
├── README.md
├── LICENSE
├── ROADMAP.md
└── .gitignore
```

## Why this layout

- `src/` prevents accidental imports from the repository root and makes the
  installed package behave like the development tree.
- `src/sola/resources/` is **package data**. The light and dark SVG
  sets ship with the application; they are not loaded from a repository-relative
  `resources/` directory at runtime.
- `docs/` contains previews, screenshots, design material, and reference PDFs.
  These are not runtime dependencies.
- `tools/` contains maintenance scripts such as the icon generator. They are not
  imported by the application.
- `tests/` mirrors the package layers and keeps private corpus tests separate.
- `packaging/` contains build recipes for the distribution formats.
- `public_modules/` is development/test data, not package data. The application
  reads user-selected modules from a configurable directory at runtime.
- `private_modules/` is a local-only mount point. Only its README is tracked.

## Runtime icon loading

The icon loader lives at `src/sola/ui/icon_loader.py` and resolves
icons relative to the package:

```python
from sola.ui.icon_loader import load_icon

button.setIcon(load_icon("bible", theme="dark"))
```

The SVG files stay under:

```text
src/sola/resources/icons/light/
src/sola/resources/icons/dark/
```

When the project gets its `pyproject.toml`, package data should be declared so
the SVGs and manifest are installed with the package:

```toml
[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
sola = [
    "resources/icons/light/*.svg",
    "resources/icons/dark/*.svg",
    "resources/icons/manifest.json",
]
```

## Migration status

Done:

- `src/sola/` package root created.
- Icon set moved to `src/sola/resources/icons/{light,dark}`.
- `manifest.json` moved into the package resources.
- Icon previews and documentation moved to `docs/assets/icons/`.
- Icon generator moved to `tools/icons/update_sola_icons.py`.
- `icon_loader.py` moved into `src/sola/ui/`.
- MyBible reference documents moved to `docs/reference/mybible/`.
- GUI mockups moved to `docs/design/`.
- Reference screenshots moved to `docs/assets/screenshots/`.
- `pyproject.toml` added with Python 3.11+, PyQt6, Markdown, package data, and dev dependencies.
- First data-layer slice added: module discovery, INFO parsing, read-only Bible access,
  and tests under `tests/data/`.

Still to migrate or create:

- `src/sola/__main__.py`, `app.py`, and the PyQt6 UI modules.
- Remaining data modules: `dictionary.py`, `commentary.py`, `plan.py`, and
  `normalization.py`.
- Create the `tests/unit/{data,render,services,ui}` layout and move existing
  tests into their matching folders when the application modules exist.
- Create the `packaging/` recipes.
