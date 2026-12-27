"""Headless unit tests: config round-trip and the toggle state machine.

The real Win32 mouse/keyboard hooks are exercised separately by
tools/hook_selftest.py because they need an interactive desktop.
"""

from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reliclock import config as cfg  # noqa: E402
from reliclock import winapi  # noqa: E402
from reliclock.winapi import InputEngine  # noqa: E402


class ConfigTests(unittest.TestCase):
    def test_binding_labels(self) -> None:
        self.assertEqual(cfg.binding_label("mouse_x1"), "鼠标侧键 1")
        self.assertEqual(cfg.binding_label("mouse_x2"), "鼠标侧键 2")
        self.assertEqual(cfg.binding_label("mouse_left"), "鼠标左键")
        self.assertEqual(cfg.binding_label("key_118"), "F7")
        self.assertEqual(cfg.binding_label("key_65"), "A")
        self.assertEqual(cfg.binding_label("key_27"), "按键 27")

    def test_sanitize_clamps_bad_values(self) -> None:
        value = cfg.Config(
            binding="nonsense",
            delay=99.0,
            return_mode="bogus",
            target_norm_x=-3.0,
            target_norm_y=9.0,
        ).sanitize()
        self.assertEqual(value.binding, cfg.DEFAULT_BINDING)
        self.assertEqual(value.delay, 9.9)
        self.assertEqual(value.return_mode, cfg.RETURN_AUTO)
        self.assertEqual(value.target_norm_x, 0.0001)
        self.assertEqual(value.target_norm_y, 0.9999)

        bad_pair = cfg.Config(target_norm_x=0.25, target_norm_y="oops").sanitize()  # type: ignore[arg-type]
        self.assertEqual(bad_pair.target_norm_x, cfg.DEFAULT_NORM_X)
        self.assertEqual(bad_pair.target_norm_y, cfg.DEFAULT_NORM_Y)

    def test_roundtrip_with_one_decimal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            old = os.environ.get("RELICLOCK_CONFIG_DIR")
            os.environ["RELICLOCK_CONFIG_DIR"] = tmp
            try:
                original = cfg.Config(
                    binding="mouse_left",
                    master_binding="key_120",
                    delay=0.3,
                    return_mode=cfg.RETURN_MANUAL,
                    target_norm_x=0.25,
                    target_norm_y=0.75,
                    theme=cfg.THEME_DARK,
                )
                original.save()
                loaded = cfg.Config.load()
                self.assertEqual(loaded, original)
            finally:
                if old is None:
                    os.environ.pop("RELICLOCK_CONFIG_DIR", None)
                else:
                    os.environ["RELICLOCK_CONFIG_DIR"] = old

    def test_duplicate_bindings_are_separated(self) -> None:
        clash = cfg.Config(binding="key_120", master_binding="key_120").sanitize()
        self.assertNotEqual(clash.binding, clash.master_binding)

        default_clash = cfg.Config(binding="key_121", master_binding="key_121").sanitize()
        self.assertEqual(default_clash.master_binding, cfg.DEFAULT_MASTER_BINDING)
        self.assertNotEqual(default_clash.binding, default_clash.master_binding)

    def test_invalid_theme_falls_back_to_light(self) -> None:
        self.assertEqual(cfg.Config(theme="bogus").sanitize().theme, cfg.THEME_LIGHT)


class HookControlTests(unittest.TestCase):
    def test_toggle_master_flips_state_and_notifies(self) -> None:
        seen: list[bool] = []
        hook = winapi.InputHook(
            binding="mouse_x1",
            master_binding="key_121",
            on_trigger=lambda: None,
            on_master=seen.append,
        )
        self.assertTrue(hook.is_enabled())
        self.assertFalse(hook.toggle_master())
        self.assertFalse(hook.is_enabled())
        self.assertTrue(hook.toggle_master())
        self.assertTrue(hook.is_enabled())
        self.assertEqual(seen, [False, True])

        hook.set_enabled(False)
        self.assertFalse(hook.is_enabled())

    def test_bindings_can_be_changed_independently(self) -> None:
        hook = winapi.InputHook(
            binding="mouse_x1",
            master_binding="key_121",
            on_trigger=lambda: None,
        )
        hook.set_binding("mouse_x2")
        hook.set_master_binding("key_120")
        self.assertEqual(hook._binding, "mouse_x2")
        self.assertEqual(hook._master_binding, "key_120")


class EngineHarness(unittest.TestCase):
    def setUp(self) -> None:
        self.saved_pos = (111, 222)
        self.cursor = self.saved_pos
        self.events: list[tuple[str, dict]] = []
        self.errors: list[str] = []
        self.moves: list[tuple[int, int]] = []
        self.clicks = 0
        self.states: dict[str, threading.Event] = {
            state: threading.Event()
            for state in (
                InputEngine.IDLE,
                InputEngine.MOVING,
                InputEngine.WAITING_AUTO,
                InputEngine.WAITING_MANUAL,
                InputEngine.RETURNING,
            )
        }
        self.idle = threading.Event()
        self.moved = threading.Event()

        def fake_get_cursor() -> tuple[int, int]:
            return self.cursor

        def fake_set_cursor(x: int, y: int) -> None:
            self.cursor = (x, y)
            self.moves.append((x, y))
            if len(self.moves) >= 1:
                self.moved.set()

        def fake_click() -> None:
            self.clicks += 1

        def on_state(state: str, info: dict) -> None:
            self.events.append((state, dict(info)))
            if state in self.states:
                self.states[state].set()
            if state == InputEngine.IDLE:
                self.idle.set()

        self.patchers = [
            mock.patch.object(winapi, "get_cursor_pos", fake_get_cursor),
            mock.patch.object(winapi, "set_cursor_pos", fake_set_cursor),
            mock.patch.object(winapi, "click_left", fake_click),
            mock.patch.object(winapi, "PRE_MOVE_DELAY", 0.01),
            mock.patch.object(winapi, "PRE_CLICK_DELAY", 0.01),
            mock.patch.object(winapi, "POST_CLICK_DELAY", 0.01),
        ]
        for patcher in self.patchers:
            patcher.start()
        self.engine = InputEngine(
            target_getter=lambda: (500, 600),
            on_state=on_state,
            on_error=self.errors.append,
        )

    def tearDown(self) -> None:
        self.engine.emergency_shutdown()
        for patcher in reversed(self.patchers):
            patcher.stop()

    def test_auto_cycle_moves_clicks_and_restores(self) -> None:
        self.engine.configure(0.2, "auto")
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0), "engine did not return to idle")
        self.assertEqual(self.moves, [(500, 600), (111, 222)])
        self.assertEqual(self.clicks, 1)
        self.assertEqual(
            [state for state, _ in self.events],
            [
                InputEngine.MOVING,
                InputEngine.WAITING_AUTO,
                InputEngine.RETURNING,
                InputEngine.IDLE,
            ],
        )
        self.assertEqual(self.events[0][1], {})
        self.assertAlmostEqual(self.events[1][1]["delay"], 0.2)
        self.assertIsNone(self.engine.saved_pos)

    def test_second_press_returns_early_in_auto_mode(self) -> None:
        self.idle.clear()
        self.engine.configure(5.0, "auto")
        started = time.monotonic()
        self.engine.handle_trigger()
        self.assertTrue(self.states[InputEngine.WAITING_AUTO].wait(2.0))
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0))
        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 1.5, "second press did not shorten the wait")
        self.assertEqual(self.clicks, 1)

    def test_manual_mode_waits_for_second_press(self) -> None:
        self.engine.configure(0.1, "manual")
        self.engine.handle_trigger()
        self.assertTrue(self.states[InputEngine.WAITING_MANUAL].wait(2.0))
        time.sleep(0.3)
        self.assertFalse(self.idle.is_set(), "manual mode returned without a press")
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.moves, [(500, 600), (111, 222)])
        self.assertEqual(self.clicks, 1)

    def test_click_error_reports_and_still_restores(self) -> None:
        def failing_click() -> None:
            raise OSError("SendInput failed (synthetic)")

        with mock.patch.object(winapi, "click_left", failing_click):
            self.engine.configure(0.1, "auto")
            self.engine.handle_trigger()
            self.assertTrue(self.idle.wait(2.0))
        self.assertTrue(self.errors)
        self.assertIn("SendInput failed", self.errors[0])
        self.assertEqual(self.moves[-1], (111, 222))

    def test_handle_trigger_reentrant_is_ignored_while_busy(self) -> None:
        self.engine.configure(0.2, "auto")
        self.engine.handle_trigger()
        self.engine.handle_trigger()  # second press arrives early -> waiting return
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.clicks, 1)

    def test_cancel_during_wait_restores_and_allows_next_cycle(self) -> None:
        self.engine.configure(5.0, "auto")
        self.engine.handle_trigger()
        self.assertTrue(self.states[InputEngine.WAITING_AUTO].wait(2.0))
        self.engine.cancel()
        self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.moves, [(500, 600), (111, 222)])
        self.assertEqual(self.clicks, 1)

        self.idle.clear()
        self.states[InputEngine.WAITING_AUTO].clear()
        self.engine.configure(0.1, "auto")
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.clicks, 2)

    def test_cancel_before_click_leaves_no_queued_click(self) -> None:
        with mock.patch.object(winapi, "PRE_MOVE_DELAY", 0.3):
            self.engine.configure(0.1, "auto")
            self.engine.handle_trigger()
            self.engine.cancel()
            self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.clicks, 0)
        self.assertNotIn((500, 600), self.moves)
        self.assertEqual(self.moves[-1], (111, 222))

        self.idle.clear()
        self.moves.clear()
        self.engine.configure(0.1, "auto")
        self.engine.handle_trigger()
        self.assertTrue(self.idle.wait(2.0))
        self.assertEqual(self.clicks, 1)
        self.assertEqual(self.moves, [(500, 600), (111, 222)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
