"""Small Windows helpers (ctypes): physical monitor rectangles and excluding a window from screen capture."""

from __future__ import annotations

import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
MONITOR_DEFAULTTONEAREST = 2
WDA_NONE, WDA_EXCLUDEFROMCAPTURE = 0x0, 0x11


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


# ctypes defaults to a 32-bit integer return value. HWND/HMONITOR are pointer-sized
# on 64-bit Windows, so always declare both argument and return types.
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.MonitorFromWindow.restype = wintypes.HMONITOR
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
user32.GetMonitorInfoW.restype = wintypes.BOOL
user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClientRect.restype = wintypes.BOOL
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.ClientToScreen.restype = wintypes.BOOL
user32.SetWindowDisplayAffinity.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.SetWindowDisplayAffinity.restype = wintypes.BOOL


def _check(result, name: str):
    if not result:
        code = ctypes.get_last_error()
        raise OSError(code, f"{name}: {ctypes.FormatError(code).strip()}")
    return result


def monitor_rect_of_window(hwnd: int) -> tuple[int, int, int, int]:
    """Physical (left, top, right, bottom) of the monitor the window is on."""
    mon = _check(user32.MonitorFromWindow(wintypes.HWND(hwnd), MONITOR_DEFAULTTONEAREST), "MonitorFromWindow")
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    _check(user32.GetMonitorInfoW(mon, ctypes.byref(info)), "GetMonitorInfoW")
    r = info.rcMonitor
    return r.left, r.top, r.right, r.bottom


def client_rect_on_screen(hwnd: int) -> tuple[int, int, int, int]:
    """Native client bounds (left, top, right, bottom) in physical screen pixels.

    Called on Qt's GUI thread, which is per-monitor DPI aware. Using the actual
    client origin/size avoids assuming Qt's logical desktop has no monitor gaps.
    """
    handle = wintypes.HWND(hwnd)
    rect = wintypes.RECT()
    _check(user32.GetClientRect(handle, ctypes.byref(rect)), "GetClientRect")
    start, end = wintypes.POINT(rect.left, rect.top), wintypes.POINT(rect.right, rect.bottom)
    _check(user32.ClientToScreen(handle, ctypes.byref(start)), "ClientToScreen")
    _check(user32.ClientToScreen(handle, ctypes.byref(end)), "ClientToScreen")
    if end.x <= start.x or end.y <= start.y:
        raise ValueError("화면 영역의 크기가 올바르지 않습니다. 영역을 다시 지정하세요.")
    return start.x, start.y, end.x, end.y


def exclude_from_capture(hwnd: int, exclude: bool = True) -> bool:
    """Windows 10 2004+: the window is invisible to screen capture (so the overlay never reads its own subtitles)."""
    return bool(user32.SetWindowDisplayAffinity(wintypes.HWND(hwnd), WDA_EXCLUDEFROMCAPTURE if exclude else WDA_NONE))
