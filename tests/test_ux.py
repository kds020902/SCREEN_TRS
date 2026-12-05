"""Smoke and unit tests for overlay UX, history window, and global hotkeys."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication

from st.config import Settings
from st.history import HistoryWindow
from st.hotkeys import GlobalHotkeys
from st.overlay import Overlay


def test_overlay_and_history_and_hotkeys():
    app = QApplication.instance() or QApplication([])

    # Use an in-memory Settings instance that doesn't overwrite user's settings.json
    s = Settings()
    s.save = lambda: None

    ov = Overlay(s)
    hist = HistoryWindow(max_entries=10)
    ov.line_added.connect(hist.add_line)

    ov.show()
    app.processEvents()

    # Initial unlocked state shows edit hint & size grip
    assert not ov._locked
    assert not ov.edit_hint.isHidden()
    assert not ov.grip.isHidden()

    # Show line propagates to overlay & history
    ov.show_line("おはようございます", "좋은 아침이에요")
    assert ov.original.text() == "おはようございます"
    assert ov.translation.text() == "좋은 아침이에요"
    assert len(hist.entries) == 1
    assert hist.entries[0][1:] == ("おはようございます", "좋은 아침이에요")

    # Lock hides edit hint & grip; unlock restores them
    ov.set_locked(True)
    app.processEvents()
    assert ov._locked
    assert ov.edit_hint.isHidden()
    assert ov.grip.isHidden()

    ov.set_locked(False)
    app.processEvents()
    assert not ov._locked
    assert not ov.edit_hint.isHidden()
    assert not ov.grip.isHidden()

    # Opacity and font size clamping
    ov.set_opacity(0.05)
    assert s.opacity == 0.15
    ov.set_opacity(1.5)
    assert s.opacity == 0.98
    ov.set_font_size(80)
    assert s.font_size == 48
    ov.set_font_size(2)
    assert s.font_size == 10

    # Clear line hides empty original label
    ov.clear_line()
    assert ov.translation.text() == ""
    assert ov.original.isHidden()

    # History max_entries cap & clear
    for i in range(15):
        hist.add_line(f"orig {i}", f"trans {i}")
    assert len(hist.entries) == 10
    assert hist.list_widget.count() == 10
    hist.clear()
    assert len(hist.entries) == 0
    assert hist.list_widget.count() == 0

    # GlobalHotkeys register/unregister cleanly
    hk = GlobalHotkeys()
    ok = hk.register("F12", lambda: None)
    # Even if F12 is taken by OS/debugger on some machines, unregister_all must never crash
    hk.unregister_all()
    assert hk.registered_keys == []

    ov.close()
    hist.close()
    print(f"UX_TEST_OK (F12_registered={ok})")


def test_panel_ui_and_signals():
    from st.app import Panel

    app = QApplication.instance() or QApplication([])
    p = Panel()
    p.s.save = lambda: None
    p.show()
    app.processEvents()

    # Verify LANGS preserved (ja, en, ru)
    assert p.lang.count() == 3

    # Verify picker.failed signal displays error
    p.picker.failed.emit("다른 모니터로 넘어갔습니다")
    app.processEvents()
    assert "다른 모니터로 넘어갔습니다" in p.state.text()

    # Verify capture_exclude_failed shows warning banner
    assert p.warn.isHidden()
    p.overlay.capture_exclude_failed.emit()
    app.processEvents()
    assert not p.warn.isHidden()
    assert "캡처 제외" in p.warn.text()

    # Verify subtitle line flows into history window
    p.overlay.show_line("Привет", "안녕")
    assert len(p.history_win.entries) == 1

    # Verify hide/show toggle (F11)
    p._toggle_overlay()
    assert p._overlay_hidden
    assert p.overlay.isHidden()
    p._toggle_overlay()
    assert not p._overlay_hidden
    assert not p.overlay.isHidden()

    # Verify opacity & font controls
    p.op_slider.setValue(60)
    assert p.s.opacity == 0.6
    before_font = p.s.font_size
    p._step_font(2)
    assert p.s.font_size == min(48, before_font + 2)

    p.close()
    app.processEvents()
    print("PANEL_UI_TEST_OK")


if __name__ == "__main__":
    test_overlay_and_history_and_hotkeys()
    test_panel_ui_and_signals()
