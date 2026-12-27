"""Generate assets/reliclock.png and assets/reliclock.ico from the in-app icon."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from reliclock.widgets import AppIcon  # noqa: E402


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    size = 512
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    icon = AppIcon(None, size)
    icon.render(painter, QPoint(0, 0))
    painter.end()
    png_path = assets / "reliclock.png"
    if not pixmap.save(str(png_path)):
        raise RuntimeError("failed to save PNG icon")

    image = Image.open(png_path).convert("RGBA")
    image.save(
        assets / "reliclock.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print("wrote", png_path)
    print("wrote", assets / "reliclock.ico")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
