"""The DeepL key entered in the app, kept next to the app and encrypted with Windows DPAPI (CryptProtectData): only the
same Windows user on the same PC can decrypt it. Never written in plain text, never part of a release archive."""

from __future__ import annotations

import ctypes
from ctypes import wintypes

from .config import ROOT

KEY_FILE = ROOT / "deepl_key.bin"
_crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class _Blob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


_crypt32.CryptProtectData.argtypes = [ctypes.POINTER(_Blob), wintypes.LPCWSTR, ctypes.POINTER(_Blob), ctypes.c_void_p,
                                      ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_Blob)]
_crypt32.CryptProtectData.restype = wintypes.BOOL
_crypt32.CryptUnprotectData.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p, ctypes.POINTER(_Blob), ctypes.c_void_p,
                                        ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_Blob)]
_crypt32.CryptUnprotectData.restype = wintypes.BOOL
_kernel32.LocalFree.argtypes = [ctypes.c_void_p]
CRYPTPROTECT_UI_FORBIDDEN = 0x1


def _call(fn, data: bytes) -> bytes:
    buf = ctypes.create_string_buffer(data, len(data))
    src = _Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    out = _Blob()
    args = (ctypes.byref(src), "ScreenTranslator", None, None, None, CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(out)) \
        if fn is _crypt32.CryptProtectData else (ctypes.byref(src), None, None, None, None, CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(out))
    if not fn(*args):
        raise OSError(ctypes.get_last_error(), "DPAPI 실패")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        _kernel32.LocalFree(out.pbData)


def save_key(key: str) -> None:
    KEY_FILE.write_bytes(_call(_crypt32.CryptProtectData, key.strip().encode("utf-8")))


def load_key() -> str:
    if not KEY_FILE.exists():
        return ""
    try:
        return _call(_crypt32.CryptUnprotectData, KEY_FILE.read_bytes()).decode("utf-8")
    except OSError:
        return ""          # made by another Windows user / PC: ask again


def delete_key() -> None:
    KEY_FILE.unlink(missing_ok=True)
