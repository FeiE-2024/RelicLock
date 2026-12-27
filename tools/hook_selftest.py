"""Interactive smoke test for the real Win32 hook + SendInput engine.

A temporary foreground window catches the synthetic events, so no other
application should receive the test clicks/keys. Run from a normal desktop
session:  python tools/hook_selftest.py
"""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QPoint, QRect, QTimer, Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from reliclock import winapi  # noqa: E402
from reliclock.winapi import InputEngine, InputHook  # noqa: E402

VK_F13 = 0x7C
VK_F14 = 0x7D


class ClickCatcher(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("RelicLock test window")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setStyleSheet("background: #202833; color: #d8e2ef;")
        self.setFixedSize(320, 180)
        self.setGeometry(520, 320, 320, 180)
        self.left_clicks = 0
        self.x_clicks = 0

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.left_clicks += 1
            self.update()
        event.accept()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.XButton1:
            self.x_clicks += 1
        event.accept()

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)


class SelfTest:
    def __init__(self, app: QApplication) -> None:
        self.app = app
        self.window = ClickCatcher()
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()
        self.original_cursor = winapi.get_cursor_pos()
        self.trigger_event = threading.Event()
        self.captured: list[str] = []
        self.master_states: list[bool] = []
        self.hook = InputHook(
            binding="key_124",  # F13
            master_binding="key_125",  # F14
            on_trigger=self.trigger_event.set,
            on_capture=self.captured.append,
            on_master=self.master_states.append,
            # The catcher acts as the app's own panel: it owns the foreground
            # while tests run, yet triggers at a cursor outside it still fire.
            overlay_hwnd_getter=lambda: int(self.window.winId()),
            allow_injected=True,
        )
        self.engine = InputEngine(target_getter=self.target_center)
        self.failures: list[str] = []
        self.successes: list[str] = []

    def pump(self, ms: int = 120) -> None:
        end = time.monotonic() + ms / 1000.0
        while time.monotonic() < end:
            self.app.processEvents()
            time.sleep(0.01)

    def wait_flag(self, event: threading.Event, timeout: float = 1.5) -> bool:
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            self.app.processEvents()
            if event.wait(0.01):
                return True
        return False

    def check(self, cond: bool, label: str, detail: str = "") -> None:
        if cond:
            self.successes.append(label)
            print("PASS", label)
        else:
            self.failures.append(label + (" :: " + detail if detail else ""))
            print("FAIL", label, detail)

    def target_center(self) -> tuple[int, int]:
        rect = winapi.wintypes.RECT()
        hwnd = int(self.window.winId())
        if not winapi.user32.GetWindowRect(hwnd, winapi.ctypes.byref(rect)):
            return (self.window.x() + 160, self.window.y() + 90)
        return ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)

    def run(self) -> None:
        # Start outside the catcher window so "cursor over our own UI" filtering
        # does not eat the trigger checks; the final cursor must come back here.
        center_x, center_y = self.target_center()
        winapi.set_cursor_pos(max(10, center_x - 500), center_y)
        self.start_cursor = winapi.get_cursor_pos()
        self.pump(200)

        if not self.hook.start():
            self.check(False, "hook.start", self.hook.error or "unknown")
            self.finish()
            return
        self.check(True, "hook.start")

        self.hook.set_binding("mouse_x1")
        self.trigger_event.clear()
        winapi.test_send_x_button(winapi.XBUTTON1)
        self.check(
            self.wait_flag(self.trigger_event),
            "mouse_x1 trigger",
        )

        self.hook.set_binding("key_124")
        self.trigger_event.clear()
        winapi.test_send_key(VK_F13)
        self.check(
            self.wait_flag(self.trigger_event),
            "key_124 trigger",
            "repeat suppression or capture interference",
        )

        self.captured.clear()
        self.hook.start_capture()
        self.pump(60)
        winapi.test_send_x_button(winapi.XBUTTON2)
        self.pump(180)
        self.check(self.captured == ["mouse_x2"], "capture mouse_x2", repr(self.captured))

        self.captured.clear()
        self.hook.start_capture()
        self.pump(60)
        winapi.test_send_key(VK_F13)
        self.pump(180)
        self.check(self.captured == ["key_124"], "capture key F13", repr(self.captured))

        self.captured.clear()
        self.hook.start_capture()
        self.pump(60)
        winapi.test_send_key(0x1B)  # Esc
        self.pump(180)
        self.check(self.captured == ["cancel"], "capture Esc cancel", repr(self.captured))

        # Left-button capture and trigger: the down is swallowed, and the paired
        # up must be swallowed too (no pending suppression left afterwards).
        self.captured.clear()
        self.hook.start_capture()
        self.pump(60)
        winapi.test_send_left_click()
        self.pump(180)
        self.check(self.captured == ["mouse_left"], "capture mouse_left", repr(self.captured))
        self.check(not self.hook._suppress_ups, "capture mouse_left up swallowed")

        self.hook.set_binding("mouse_left")
        self.trigger_event.clear()
        winapi.test_send_left_click()
        self.check(self.wait_flag(self.trigger_event), "mouse_left trigger")
        self.pump(100)
        self.check(not self.hook._suppress_ups, "mouse_left trigger up swallowed")

        self.hook.set_binding("mouse_x1")
        self.hook.cancel_capture()
        self.engine.configure(0.3, "auto")
        self.window.left_clicks = 0
        self.engine.handle_trigger()
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            self.app.processEvents()
            if self.engine.state == InputEngine.IDLE and self.engine.saved_pos is None:
                if time.monotonic() > deadline - 2.6:  # allow at least a moment to run
                    break
            time.sleep(0.02)
        self.pump(200)
        final_cursor = winapi.get_cursor_pos()
        self.check(self.engine.state == InputEngine.IDLE, "engine returns to idle", self.engine.state)
        self.check(self.window.left_clicks == 1, "synthetic left click reaches target window", str(self.window.left_clicks))
        self.check(final_cursor == self.start_cursor, "cursor restored", f"{final_cursor} != {self.start_cursor}")
        self.check(self.engine.saved_pos is None, "saved position cleared")

        self.engine.configure(0.2, "manual")
        self.window.left_clicks = 0
        self.engine.handle_trigger()
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline and self.engine.state != InputEngine.WAITING_MANUAL:
            self.app.processEvents()
            time.sleep(0.02)
        self.check(self.engine.state == InputEngine.WAITING_MANUAL, "manual mode reaches waiting state", self.engine.state)
        self.pump(250)
        self.check(self.engine.state == InputEngine.WAITING_MANUAL, "manual mode stays waiting")
        self.engine.handle_trigger()
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline and self.engine.state != InputEngine.IDLE:
            self.app.processEvents()
            time.sleep(0.02)
        self.pump(150)
        self.check(self.engine.state == InputEngine.IDLE, "manual second press returns", self.engine.state)
        self.check(self.window.left_clicks == 1, "manual click count", str(self.window.left_clicks))
        self.check(winapi.get_cursor_pos() == self.start_cursor, "manual cursor restored")

        # Master switch: F14 pauses the trigger, F14 again resumes it.
        self.hook.set_binding("mouse_x1")
        self.hook.set_enabled(True)
        self.master_states.clear()
        winapi.test_send_key(VK_F14)
        self.pump(220)
        self.check(self.master_states == [False], "master switch pauses", repr(self.master_states))
        self.check(not self.hook.is_enabled(), "hook reports paused")
        self.trigger_event.clear()
        winapi.test_send_x_button(winapi.XBUTTON1)
        self.pump(220)
        self.check(not self.trigger_event.is_set(), "paused trigger stays silent")
        winapi.test_send_key(VK_F14)
        self.pump(220)
        self.check(self.master_states == [False, True], "master switch resumes", repr(self.master_states))
        self.check(self.hook.is_enabled(), "hook reports resumed")
        self.trigger_event.clear()
        winapi.test_send_x_button(winapi.XBUTTON1)
        self.check(self.wait_flag(self.trigger_event), "trigger works after resume")

        self.finish()

    def finish(self) -> None:
        try:
            self.engine.emergency_shutdown()
        except Exception:
            pass
        try:
            self.hook.cancel_capture()
            self.hook.stop()
        except Exception:
            pass
        try:
            winapi.set_cursor_pos(*self.original_cursor)
        except Exception:
            pass
        self.window.close()
        print(
            f"\nRESULT: {len(self.successes)} passed, {len(self.failures)} failed",
            flush=True,
        )
        for failure in self.failures:
            print(" -", failure)
        QTimer.singleShot(50, self.app.quit)


def main() -> int:
    app = QApplication(sys.argv)
    winapi.enable_dpi_awareness()
    test = SelfTest(app)
    QTimer.singleShot(100, test.run)
    app.exec()
    return 1 if test.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
