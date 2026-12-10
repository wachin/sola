"""Load Sola SVG icons into PyQt6, with optional theme color overrides.

The icons live inside the package so they can be shipped with the application:

    src/sola_study_bible/resources/icons/light/*.svg
    src/sola_study_bible/resources/icons/dark/*.svg

Typical use:

    from sola_study_bible.ui.icon_loader import load_icon

    button.setIcon(load_icon("bible", theme="light"))
    button.setIcon(load_icon("bible", theme="dark"))
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QByteArray, Qt
from PyQt6.QtGui import QIcon, QImage, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

ICON_ROOT = Path(__file__).resolve().parents[1] / "resources" / "icons"
LIGHT_PRIMARY = "#2D3A52"
DARK_PRIMARY = "#F2EFE6"
DEFAULT_ACCENT = "#E8710A"


def load_icon(
    name: str,
    theme: str = "light",
    primary: str | None = None,
    accent: str | None = None,
    size: int = 64,
) -> QIcon:
    """Render one SVG icon to a QIcon.

    ``theme`` selects ``light`` or ``dark``. Passing ``primary`` or ``accent``
    overrides the stored theme colors without editing the SVG files.
    """
    if theme not in {"light", "dark"}:
        raise ValueError(f"unknown icon theme: {theme!r}")

    svg_path = ICON_ROOT / theme / f"{name}.svg"
    if not svg_path.is_file():
        raise FileNotFoundError(f"icon not found: {svg_path}")

    svg = svg_path.read_text(encoding="utf-8")
    if primary is not None:
        svg = svg.replace(LIGHT_PRIMARY, primary).replace(DARK_PRIMARY, primary)
    if accent is not None:
        svg = svg.replace(DEFAULT_ACCENT, accent)

    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    return QIcon(QPixmap.fromImage(image))
