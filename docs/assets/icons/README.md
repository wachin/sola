# Sola icon set

Modern two-color SVG icons for Sola Study Bible, with generated light and dark themes.

## Current set

This is the maintainer's modern replacement for the earlier generated set. It contains **94 icons** in two themes:

- `src/sola_study_bible/resources/icons/light/` — light theme: dark blue `#2D3A52` + orange `#E8710A`.
- `src/sola_study_bible/resources/icons/dark/` — dark theme: warm off-white `#F2EFE6` + the same orange `#E8710A`.

The dark set is generated from the light set by replacing only the primary color. The orange accent and all artwork geometry stay identical.

| Category | Count | Purpose |
| --- | ---: | --- |
| workspace | 25 | Bible, commentary, dictionary, notes, search, bookmarks, favorites, modules |
| navigation | 17 | Back/forward (normal and long-press), chevrons, history, overflow, close, confirm, remove, follow, start screen, new window (normal/active) |
| actions | 26 | Add, edit, delete, copy, share, refresh, settings, theme, language, media, plans, folder, help |
| notes | 17 | Markdown formatting, lists, headings, code, save, undo/redo, sub/superscript |
| study | 9 | Strong's, footnote, cross-reference, paragraph, font size, quote, link |

## Themes

| Theme | Directory | Primary | Accent | Preview |
| --- | --- | --- | --- | --- |
| Light | [`light/`](../../../src/sola_study_bible/resources/icons/light) | `#2D3A52` | `#E8710A` | [`contact-sheet.png`](contact-sheet.png) |
| Dark | [`dark/`](../../../src/sola_study_bible/resources/icons/dark) | `#F2EFE6` | `#E8710A` | [`contact-sheet-dark.png`](contact-sheet-dark.png) |

The dark preview uses a dark blue-gray background `#1B1F27`; the SVG files themselves are transparent. The off-white is intentionally not pure white: it reduces glare and keeps the warm, paper-like feel of the interface.

## Size

- **Drawing grid:** `viewBox="0 0 24 24"`.
- **Intrinsic size:** `width="32" height="32"` (the default in this repository).
- **Recommended display size:** 28–32 px inside a 44–48 px touch button.
- **Dense secondary actions:** 24–28 px is acceptable.
- **Large empty states or splash art:** 48–64 px.

The `viewBox` is not the display size. The same file can be rendered at 24, 28, 32, or 48 px without redrawing. The intrinsic size is 32 px because 24 px looks cramped in a large, touch-first four-pane window.

## Design

- Outline icons with a 1.75 px stroke, rounded caps and joins.
- Light palette: primary `#2D3A52`, accent `#E8710A`, translucent fills at 14 %.
- Dark palette: primary `#F2EFE6`, accent `#E8710A`, translucent fills at 14 %.
- Filled/selected variants: `star_filled`, `star_filled_dot`, `star_dot`, `bookmark_filled`, and the `*_dot` variants.
- No fonts or text glyphs inside the icons.
- A single visual vocabulary across the four panes.

The icons do **not** use `currentColor`. Each theme carries fixed colors. This makes Qt rendering predictable and avoids a custom palette-aware SVG loader.

## Contents

| Path | Purpose |
| --- | --- |
| [`light/`](../../../src/sola_study_bible/resources/icons/light) | 94 light-theme SVG icons |
| [`dark/`](../../../src/sola_study_bible/resources/icons/dark) | 94 generated dark-theme SVG icons |
| [`manifest.json`](../../../src/sola_study_bible/resources/icons/manifest.json) | Names, categories, theme directories, palettes, intrinsic size |
| [`contact-sheet.svg`](contact-sheet.svg) | Light-theme visual index |
| [`contact-sheet-dark.svg`](contact-sheet-dark.svg) | Dark-theme visual index |
| [`update_sola_icons.py`](../../../tools/icons/update_sola_icons.py) | Maintenance script; does not redraw artwork |

## Using the icons in PyQt6

Choose the directory from the active theme:

```python
from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QToolButton
from sola_study_bible.ui.icon_loader import load_icon

button = QToolButton()
button.setIcon(load_icon("bible", theme="light"))  # or theme="dark"
button.setIconSize(QSize(32, 32))
button.setMinimumSize(44, 44)
```

`QIcon` loads the SVG through Qt's SVG plugin and can render it at the requested size.

## Regenerating the themes

The maintenance script only changes intrinsic width/height, derives the dark set, and rebuilds metadata. It never regenerates or overwrites the artwork.

```bash
python3 tools/icons/update_sola_icons.py
```

Optional overrides:

```bash
python3 tools/icons/update_sola_icons.py \
  --size 32 \
  --dark-primary "#F2EFE6" \
  --dark-accent "#E8710A" \
  --dark-background "#1B1F27"
```

`dark/` is generated from `light/`. Edit the light SVG and rerun the script; do not hand-edit the dark copy.

If `rsvg-convert` is installed, the script also regenerates both contact-sheet PNGs. The SVG files, SVG contact sheets, and manifest are always written.

## License and provenance

The current artwork was supplied by the project maintainer as the modern replacement set, with additions drawn in the same style for Sola's remaining functions. It is distributed under the project's GPLv3 license.

MyBible is freeware and its custom icons are not licensed for reuse. The current set must remain the maintainer's own drawing; if any icon was traced or adapted from MyBible, replace it with an original drawing before release. See [docs/ASSETS.md](../../ASSETS.md) for the provenance record.
