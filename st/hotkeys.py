"""Global Windows hotkeys via RegisterHotKey + PyQt6 native event filter.

Works even when another window (browser, manga viewer, video player) has focus.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from typing import Callable

from PyQt6.QtCore import QAbstractNativeEventFilter, QCoreApplication

WM_HOTKEY = 0x0312
MOD_NOREPEAT = 0x4000

# Common virtual-key codes for function keys
VK_MAP: dict[str, int] = {
    "F1": 0x70,
    "F2": 0x71,
    "F3": 0x72,
    "F4": 0x73,
    "F5": 0x74,
    "F6": 0x75,
    "F7": 0x76,
    "F8": 0x77,
    "F9": 0x78,
    "F10": 0x79,
    "F11": 0x7A,
    "F12": 0x7B,
}

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
_user32.RegisterHotKey.restype = wintypes.BOOL
_user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
_user32.UnregisterHotKey.restype = wintypes.BOOL


class GlobalHotkeys(QAbstractNativeEventFilter):
    """Registers system-wide hotkeys on Windows and dispatches callbacks on the Qt main thread."""

    def __init__(self, hwnd: int | None = None):
        super().__init__()
        self._hwnd = hwnd
        self._callbacks: dict[int, Callable[[], None]] = {}
        self._names: dict[int, str] = {}
        self._next_id = 100
        self._installed = False

    def install(self) -> None:
        if not self._installed:
            app = QCoreApplication.instance()
            if app is not None:
                app.installNativeEventFilter(self)
                self._installed = True

    def register(self, key_name: str, callback: Callable[[], None], modifiers: int = 0) -> bool:
        """Register a hotkey like 'F8'. Returns False if already taken or blocked by OS."""
        vk = VK_MAP.get(key_name.upper())
        if vk is None:
            raise ValueError(f"Unsupported hotkey: {key_name}")
        self.install()
        hk_id = self._next_id
        self._next_id += 1
        ok = bool(_user32.RegisterHotKey(self._hwnd, hk_id, modifiers | MOD_NOREPEAT, vk))
        if ok:
            self._callbacks[hk_id] = callback
            self._names[hk_id] = key_name.upper()
        return ok

    def unregister_all(self) -> None:
        for hk_id in list(self._callbacks.keys()):
            _user32.UnregisterHotKey(self._hwnd, hk_id)
        self._callbacks.clear()
        self._names.clear()
        if self._installed:
            app = QCoreApplication.instance()
            if app is not None:
                app.removeNativeEventFilter(self)
            self._installed = False

    @property
    def registered_keys(self) -> list[str]:
        return list(self._names.values())

    def nativeEventFilter(self, eventType, message):
        if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY:
                cb = self._callbacks.get(int(msg.wParam))
                if cb is not None:
                    cb()
                    return True, 0
        return False, 0
