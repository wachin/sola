#!/usr/bin/env python3
"""Maintain the current Sola icon set without redrawing it.

This script does not generate icon artwork. It:

1. sets the intrinsic width/height of every light SVG (default 32 px),
2. derives the dark theme by replacing the light palette colors,
3. rebuilds the manifest, and
4. rebuilds light and dark contact sheets from the actual files.

The drawing grid stays at 24 x 24, which keeps the original geometry and lets
Qt render the same icon at 24, 28, 32, or 48 px.

Usage:
    python3 tools/icons/update_sola_icons.py
    python3 tools/icons/update_sola_icons.py --size 28
    python3 tools/icons/update_sola_icons.py \
        --dark-primary "#F2EFE6" --dark-accent "#E8710A"

The dark set is generated from ``light/``. Do not edit ``dark/`` by hand;
edit the light SVG and rerun this script.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT = REPO_ROOT / "src" / "sola_study_bible" / "resources" / "icons"
LIGHT_DIR = OUT / "light"
DARK_DIR = OUT / "dark"
DOCS_DIR = REPO_ROOT / "docs" / "assets" / "icons"

LIGHT_PRIMARY = "#2D3A52"
LIGHT_ACCENT = "#E8710A"
DEFAULT_DARK_PRIMARY = "#F2EFE6"
DEFAULT_DARK_ACCENT = "#E8710A"
DEFAULT_DARK_BACKGROUND = "#1B1F27"

SVG_TAG = re.compile(r"<svg\b[^>]*>", re.DOTALL)
WIDTH_ATTR = re.compile(r'\bwidth="[^"]*"')
HEIGHT_ATTR = re.compile(r'\bheight="[^"]*"')
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")

CATEGORY_MAP = {
    "workspace": {
        "bible",
        "bible_dot",
        "bible_star",
        "commentaries",
        "commentaries_dot",
        "dictionary",
        "dictionary_dot",
        "dictionary_star",
        "notes",
        "search",
        "search_all",
        "search_all_dot",
        "search_dictionary",
        "search_strong_3",
        "bookmarks_strip",
        "bookmarks_strip_dot",
        "bookmark_strip_add",
        "star",
        "star_dot",
        "star_filled",
        "star_filled_dot",
    },
    "navigation": {
        "arrow_back",
        "arrow_forward",
        "chevron_left",
        "chevron_right",
        "expand_less",
        "expand_more",
        "history",
        "more_vert",
        "close",
        "check",
    },
    "actions": {
        "add",
        "delete",
        "edit",
        "file_copy",
        "share",
        "refresh",
        "settings",
        "palette_dot",
        "language",
        "visibility",
        "volume_up",
        "memorize",
        "brain",
        "schedule",
        "today",
        "calendar_month",
    },
    "notes": {
        "format_bold",
        "format_italic",
        "format_underlined",
        "format_color_text",
        "format_list_bulleted",
        "format_list_numbered",
        "subheading",
        "subscript",
        "superscript",
        "spellcheck",
        "strikethrough",
        "heading",
        "code",
        "save",
        "undo",
        "redo",
        "clear_format",
    },
    "study": {
        "strongs",
        "footnote",
        "cross_reference",
        "paragraph",
        "font_size",
        "font_increase",
        "font_decrease",
        "quote",
        "link",
    },
}

CATEGORY_MAP["workspace"].update({"bookmark", "bookmark_filled", "module", "book"})
CATEGORY_MAP["navigation"].update(
    {"remove", "follow", "start_screen", "window_add", "window_add_active", "arrow_back_dot", "arrow_forward_dot"}
)
CATEGORY_MAP["actions"].update(
    {"swap", "plan", "play", "pause", "sun", "moon", "folder", "download", "info", "help"}
)

TITLE_OVERRIDES = {
    "window_add": "New Bible window",
    "window_add_active": "New Bible window (active)",
    "arrow_back_dot": "Back (long-press)",
    "arrow_forward_dot": "Forward (long-press)",
}


def hex_color(value: str) -> str:
    if not HEX_COLOR.fullmatch(value):
        raise argparse.ArgumentTypeError(f"expected #RRGGBB, got {value!r}")
    return value


def category_for(name: str) -> str:
    for category, names in CATEGORY_MAP.items():
        if name in names:
            return category
    return "other"


def title_for(name: str) -> str:
    if name in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[name]
    return name.replace("_", " ").title()


def set_intrinsic_size(path: Path, size: int) -> None:
    """Set the root width/height while leaving viewBox and artwork untouched."""
    text = path.read_text(encoding="utf-8")
    match = SVG_TAG.search(text)
    if not match:
        raise RuntimeError(f"{path}: no root <svg> element found")
    tag = match.group(0)
    new_tag = WIDTH_ATTR.sub(f'width="{size}"', tag, count=1)
    new_tag = HEIGHT_ATTR.sub(f'height="{size}"', new_tag, count=1)
    if 'width="' not in new_tag:
        new_tag = new_tag[:-1] + f' width="{size}">'
    if 'height="' not in new_tag:
        new_tag = new_tag[:-1] + f' height="{size}">'
    if new_tag != tag:
        path.write_text(text[: match.start()] + new_tag + text[match.end() :], encoding="utf-8")


def replace_theme_colors(text: str, primary: str, accent: str) -> str:
    text = re.sub(re.escape(LIGHT_PRIMARY), primary, text, flags=re.IGNORECASE)
    text = re.sub(re.escape(LIGHT_ACCENT), accent, text, flags=re.IGNORECASE)
    return text


def generate_dark_variants(paths: list[Path], primary: str, accent: str) -> list[Path]:
    DARK_DIR.mkdir(parents=True, exist_ok=True)
    for path in paths:
        source = path.read_text(encoding="utf-8")
        (DARK_DIR / path.name).write_text(
            replace_theme_colors(source, primary, accent), encoding="utf-8"
        )

    wanted = {path.name for path in paths}
    for stale in sorted(p.name for p in DARK_DIR.glob("*.svg") if p.name not in wanted):
        (DARK_DIR / stale).unlink()
    return sorted(DARK_DIR.glob("*.svg"))


def inner_svg(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"<svg\b[^>]*>(.*)</svg>\s*$", text, re.DOTALL)
    if not match:
        raise RuntimeError(f"{path}: could not extract SVG content")
    return match.group(1).strip()


def root_style(path: Path) -> str:
    """Copy the root presentation attributes into the contact-sheet group."""
    text = path.read_text(encoding="utf-8")
    match = SVG_TAG.search(text)
    if not match:
        raise RuntimeError(f"{path}: no root <svg> element found")
    tag = match.group(0)
    attrs = []
    for name in (
        "fill",
        "fill-opacity",
        "stroke",
        "stroke-width",
        "stroke-linecap",
        "stroke-linejoin",
    ):
        found = re.search(rf'\b{name}="([^"]*)"', tag)
        if found:
            attrs.append(f'{name}="{found.group(1)}"')
    return " ".join(attrs)


def build_manifest(
    paths: list[Path],
    size: int,
    dark_primary: str,
    dark_accent: str,
    dark_background: str,
) -> None:
    icons = []
    for path in paths:
        name = path.stem
        icons.append(
            {
                "name": name,
                "title": title_for(name),
                "category": category_for(name),
                "file": f"light/{path.name}",
                "dark_file": f"dark/{path.name}",
            }
        )
    categories: dict[str, list[str]] = {}
    for icon in icons:
        categories.setdefault(icon["category"], []).append(icon["name"])
    manifest = {
        "name": "Sola Study Bible icon set",
        "version": "1.7.0",
        "description": (
            "Modern two-color SVG icons for the Sola Study Bible desktop UI, "
            "with generated light and dark themes."
        ),
        "license": "GPLv3; artwork supplied for this repository",
        "viewBox": "0 0 24 24",
        "intrinsic_size": size,
        "stroke_width": 1.75,
        "palette": {
            "primary": LIGHT_PRIMARY,
            "accent": LIGHT_ACCENT,
            "fill_opacity": 0.14,
        },
        "themes": {
            "light": {
                "dir": "light",
                "primary": LIGHT_PRIMARY,
                "accent": LIGHT_ACCENT,
            },
            "dark": {
                "dir": "dark",
                "primary": dark_primary,
                "accent": dark_accent,
                "background": dark_background,
            },
        },
        "categories": categories,
        "icons": icons,
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def build_contact_sheet(
    paths: list[Path],
    stem: str,
    title: str,
    background: str,
    title_color: str,
    label_color: str,
) -> None:
    cols = 8
    cell_w, cell_h = 96, 108
    margin = 24
    header = 40
    rows = (len(paths) + cols - 1) // cols
    width = margin * 2 + cols * cell_w
    height = header + margin * 2 + rows * cell_h
    parts = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">'
        ),
        f'<rect width="100%" height="100%" fill="{background}"/>',
        (
            f'<text x="{margin}" y="26" font-family="DejaVu Sans, sans-serif" '
            f'font-size="15" fill="{title_color}">{escape(title)}</text>'
        ),
    ]
    scale = 32 / 24
    for index, path in enumerate(paths):
        row, col = divmod(index, cols)
        x = margin + col * cell_w
        y = header + margin + row * cell_h
        icon_x = x + (cell_w - 32) / 2
        icon_y = y + 8
        preview = inner_svg(path)
        style = root_style(path)
        parts.append(
            f'<g transform="translate({icon_x:.1f} {icon_y:.1f}) scale({scale:.4f})" '
            f'{style}>{preview}</g>'
        )
        parts.append(
            f'<text x="{x + cell_w / 2:.1f}" y="{y + cell_h - 12}" '
            f'text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
            f'font-size="8.5" fill="{label_color}">{escape(path.stem)}</text>'
        )
    parts.append("</svg>")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    svg_path = DOCS_DIR / f"{stem}.svg"
    svg_path.write_text("\n".join(parts) + "\n", encoding="utf-8")

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run(
            [rsvg, "-w", "1632", str(svg_path), "-o", str(DOCS_DIR / f"{stem}.png")],
            check=True,
        )
    else:
        print(f"rsvg-convert not found; {stem}.png was not regenerated")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--size",
        type=int,
        default=32,
        help="intrinsic SVG width/height in px (default: 32)",
    )
    parser.add_argument(
        "--dark-primary",
        type=hex_color,
        default=DEFAULT_DARK_PRIMARY,
        help=f"dark theme primary color (default: {DEFAULT_DARK_PRIMARY})",
    )
    parser.add_argument(
        "--dark-accent",
        type=hex_color,
        default=DEFAULT_DARK_ACCENT,
        help=f"dark theme accent color (default: {DEFAULT_DARK_ACCENT})",
    )
    parser.add_argument(
        "--dark-background",
        type=hex_color,
        default=DEFAULT_DARK_BACKGROUND,
        help=f"dark preview background (default: {DEFAULT_DARK_BACKGROUND})",
    )
    args = parser.parse_args()
    if not 16 <= args.size <= 128:
        parser.error("--size must be between 16 and 128")

    paths = sorted(LIGHT_DIR.glob("*.svg"))
    if not paths:
        raise SystemExit(f"No SVG files found in {LIGHT_DIR}")

    unknown = sorted({p.stem for p in paths} - set().union(*CATEGORY_MAP.values()))
    if unknown:
        print("Uncategorized icons (set to 'other'):", ", ".join(unknown))

    for path in paths:
        set_intrinsic_size(path, args.size)

    dark_paths = generate_dark_variants(
        paths, args.dark_primary, args.dark_accent
    )

    build_contact_sheet(
        paths,
        stem="contact-sheet",
        title=f"{len(paths)} Sola icons at {args.size} px (24 px drawing grid)",
        background="#FFFFFF",
        title_color="#111111",
        label_color="#111111",
    )
    build_contact_sheet(
        dark_paths,
        stem="contact-sheet-dark",
        title=(
            f"{len(dark_paths)} Sola icons at {args.size} px — dark theme "
            f"({args.dark_primary} on {args.dark_background})"
        ),
        background=args.dark_background,
        title_color=args.dark_primary,
        label_color="#C9CDD6",
    )
    build_manifest(
        paths,
        args.size,
        args.dark_primary,
        args.dark_accent,
        args.dark_background,
    )

    print(f"Updated {len(paths)} light icons to {args.size} px intrinsic size")
    print(f"Generated {len(dark_paths)} dark icons from the light set")
    print(f"Manifest: {OUT / 'manifest.json'}")
    print(f"Light contact sheet: {DOCS_DIR / 'contact-sheet.svg'}")
    print(f"Dark contact sheet: {DOCS_DIR / 'contact-sheet-dark.svg'}")


if __name__ == "__main__":
    main()
