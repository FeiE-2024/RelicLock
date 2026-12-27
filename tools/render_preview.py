"""Render panel previews without starting the input hook.

The Windows platform plugin is used (for real fonts); WA_DontShowOnScreen keeps
the preview window off the desktop while widget.grab() still paints it.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from reliclock.config import Config  # noqa: E402
from reliclock.widgets import make_font  # noqa: E402
from reliclock.window import RelicLockWindow  # noqa: E402


def _settle(app: QApplication) -> None:
    for _ in range(4):
        app.processEvents()


def main() -> int:
    out_dir = ROOT / "docs" / "screenshots"
    out_dir.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)
    app.setFont(make_font(13))

    window = RelicLockWindow(Config())
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    window.show()
    _settle(app)
    window.grab().save(str(out_dir / "panel_compact.png"))

    window._set_expanded(True, animate=False)
    _settle(app)
    window.grab().save(str(out_dir / "panel_expanded.png"))

    window._set_expanded(False, animate=False)
    window._on_master_toggled(False)
    window._notice_timer.stop()
    window._refresh_copy()
    _settle(app)
    window.grab().save(str(out_dir / "panel_master_off.png"))
    window._on_master_toggled(True)
    window._notice_timer.stop()
    window._refresh_copy()

    window._toggle_theme()
    window._notice_timer.stop()
    window._refresh_copy()
    _settle(app)
    window.grab().save(str(out_dir / "panel_dark.png"))

    window._set_expanded(True, animate=False)
    _settle(app)
    window.grab().save(str(out_dir / "panel_dark_expanded.png"))
    window.close()
    print("saved previews to", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
