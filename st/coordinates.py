"""Map a drag inside one Qt selector to a physical-pixel capture rectangle."""

from __future__ import annotations

import math


def physical_drag_rect(start, end, logical_size, native_bounds, *, scale=None, clip_bounds=None) -> tuple[int, int, int, int]:
    """Outward-rounded, half-open pixel bounds. Reject drags across monitors.

    The native bounds belong to the *selector client*, not the virtual desktop.
    Supply the live window's devicePixelRatioF as scale when available. Rounded
    logical screen widths must not stretch the scale for interior positions.
    clip_bounds confines a fullscreen selector's last rounded pixel to its monitor.
    """
    sx, sy = start
    ex, ey = end
    width, height = logical_size
    left, top, right, bottom = native_bounds
    if not all(math.isfinite(v) for v in (*start, *end, *logical_size, *native_bounds)):
        raise ValueError("화면 좌표가 올바르지 않습니다. 영역을 다시 지정하세요.")
    if width <= 0 or height <= 0 or right <= left or bottom <= top:
        raise ValueError("화면 영역의 크기가 올바르지 않습니다. 영역을 다시 지정하세요.")
    if not (0 <= sx <= width and 0 <= ex <= width and 0 <= sy <= height and 0 <= ey <= height):
        raise ValueError("영역은 한 모니터 안에서 지정하세요. 다른 모니터에서는 다시 드래그하세요.")
    if sx == ex or sy == ey:
        raise ValueError("넓이와 높이가 있는 영역을 드래그하세요.")
    if scale is not None and (not math.isfinite(scale) or scale <= 0):
        raise ValueError("화면 배율이 올바르지 않습니다. 영역을 다시 지정하세요.")
    scale_x, scale_y = ((right - left) / width, (bottom - top) / height) if scale is None else (scale, scale)
    x1 = left + math.floor(min(sx, ex) * scale_x)
    y1 = top + math.floor(min(sy, ey) * scale_y)
    x2 = min(right, left + math.ceil(max(sx, ex) * scale_x))
    y2 = min(bottom, top + math.ceil(max(sy, ey) * scale_y))
    if clip_bounds is not None:
        x1, y1 = max(x1, clip_bounds[0]), max(y1, clip_bounds[1])
        x2, y2 = min(x2, clip_bounds[2]), min(y2, clip_bounds[3])
    if x2 <= x1 or y2 <= y1:
        raise ValueError("선택한 영역이 모니터 밖에 있습니다. 영역을 다시 지정하세요.")
    return x1, y1, x2 - x1, y2 - y1
