"""Off-screen widget tests for the v1.0.1 UI behaviours.

These use the real Windows Qt platform plugin (for fonts) with
``WA_DontShowOnScreen`` so nothing flashes on the desktop.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from reliclock import config as cfg  # noqa: E402
from reliclock.window import RelicLockWindow  # noqa: E402


class FakeHook:
    def __init__(self) -> None:
        self.capture_started = 0
        self.binding = None
        self.master_binding = None
        self.stopped = False

    def start_capture(self) -> None:
        self.capture_started += 1

    def cancel_capture(self) -> None:
        pass

    def set_binding(self, value: str) -> None:
        self.binding = value

    def set_master_binding(self, value: str) -> None:
        self.master_binding = value

    def stop(self) -> None:
        self.stopped = True


class UiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def setUp(self) -> None:
        self.save_patcher = mock.patch.object(cfg.Config, "save")
        self.save_patcher.start()
        self.window = RelicLockWindow(cfg.Config())
        self.window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        self.window.show()
        self.app.processEvents()

    def tearDown(self) -> None:
        self.window.shutdown()
        self.window.close()
        self.app.processEvents()
        self.save_patcher.stop()

    def test_master_switch_updates_status_and_resumes(self) -> None:
        self.window._on_master_toggled(False)
        self.assertFalse(self.window._master_enabled)
        self.assertEqual(self.window.status_pill._mode, "off")
        self.assertFalse(self.window._closed)
        self.window._notice_timer.stop()
        self.window._refresh_copy()
        self.assertEqual(self.window.status_pill._mode, "off")
        self.assertIn("总开关已关闭", self.window.subtitle_label.text())

        self.window._on_master_toggled(True)
        self.assertTrue(self.window._master_enabled)
        self.assertEqual(self.window.status_pill._mode, "ready")

    def test_duplicate_binding_guards(self) -> None:
        before_trigger = self.window.config.binding
        before_master = self.window.config.master_binding
        self.window._on_master_preset_selected(before_trigger)
        self.assertEqual(self.window.config.master_binding, before_master)
        self.window._on_preset_selected(before_master)
        self.assertEqual(self.window.config.binding, before_trigger)
        self.assertIn("已用于", self.window.subtitle_label.text())

        self.window._on_master_preset_selected("key_120")
        self.assertEqual(self.window.config.master_binding, "key_120")
        self.window._on_preset_selected(before_master)
        self.assertEqual(self.window.config.binding, before_master)

    def test_theme_toggle_switches_light_and_dark(self) -> None:
        self.assertEqual(self.window.config.theme, cfg.THEME_LIGHT)
        self.assertIn("夜间", self.window.theme_button.toolTip())

        self.window._toggle_theme()
        self.assertEqual(self.window.config.theme, cfg.THEME_DARK)
        self.assertIn("白色", self.window.theme_button.toolTip())

        self.window._toggle_theme()
        self.assertEqual(self.window.config.theme, cfg.THEME_LIGHT)
        self.assertIn("夜间", self.window.theme_button.toolTip())

    def test_master_capture_records_and_rejects_duplicate(self) -> None:
        hook = FakeHook()
        self.window._hook = hook
        self.window._listening = True

        self.window._start_capture("master_binding")
        self.assertEqual(hook.capture_started, 1)
        self.assertTrue(self.window._capture_active)
        self.assertEqual(self.window.master_record_button.text(), "按键…")
        self.assertFalse(self.window.picker.isEnabled())
        self.assertTrue(self.window.master_record_button.isEnabled())
        self.assertFalse(self.window.record_button.isEnabled())

        # mouse_x1 is already the trigger binding -> rejected, controls restored
        self.window._on_captured("mouse_x1")
        self.assertEqual(self.window.config.master_binding, cfg.DEFAULT_MASTER_BINDING)
        self.assertEqual(self.window.master_picker._binding, cfg.DEFAULT_MASTER_BINDING)
        self.assertFalse(self.window._capture_active)
        self.assertTrue(self.window.picker.isEnabled())

        self.window._start_capture("master_binding")
        self.window._on_captured("key_120")
        self.assertEqual(self.window.config.master_binding, "key_120")
        self.assertEqual(hook.master_binding, "key_120")
        self.assertEqual(self.window.master_picker._binding, "key_120")
        self.assertEqual(self.window.master_record_button.text(), "录入")

    def test_trigger_capture_records_through_hook(self) -> None:
        hook = FakeHook()
        self.window._hook = hook
        self.window._listening = True
        self.window._on_master_preset_selected("key_120")
        self.window._start_capture("binding")
        self.window._on_captured("key_121")
        self.assertEqual(self.window.config.binding, "key_121")
        self.assertEqual(hook.binding, "key_121")
        self.assertEqual(self.window.picker._binding, "key_121")


if __name__ == "__main__":
    unittest.main(verbosity=2)
