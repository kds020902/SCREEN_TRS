"""Small Windows helpers (ctypes): physical monitor rectangles and excluding a window from screen capture."""

from __future__ import annotations

import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
MONITOR_DEFAULTTONEAREST = 2
WDA_NONE, WDA_EXCLUDEFROMCAPTURE = 0x0, 0x11


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


def monitor_rect_of_window(hwnd: int) -> tuple[int, int, int, int]:
    """Physical (left, top, right, bottom) of the monitor the window is on."""
    mon = user32.MonitorFromWindow(wintypes.HWND(hwnd), MONITOR_DEFAULTTONEAREST)
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    user32.GetMonitorInfoW(mon, ctypes.byref(info))
    r = info.rcMonitor
    return r.left, r.top, r.right, r.bottom


def exclude_from_capture(hwnd: int, exclude: bool = True) -> bool:
    """Windows 10 2004+: the window is invisible to screen capture (so the overlay never reads its own subtitles)."""
    return bool(user32.SetWindowDisplayAffinity(wintypes.HWND(hwnd), WDA_EXCLUDEFROMCAPTURE if exclude else WDA_NONE))
