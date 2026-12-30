"""
draw.py – small smooth-edged shapes for the interface.

Tk's canvas has no anti-aliasing, so dots, toggles, icons and the orbit ring are
rasterised here from distance functions and shown as images.
A layer is (distance function in pixels, "#rrggbb"); later layers sit on top.
"""

from __future__ import annotations

import math


def _rgb(c: str) -> tuple[int, int, int]:
    return int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)


def raster(w: int, h: int, bg: str, layers: list) -> str:
    """Pixel rows in the format tk.PhotoImage.put() takes."""
    base = _rgb(bg)
    layers = [(sdf, _rgb(col)) for sdf, col in layers]
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            c = base
            for sdf, col in layers:
                k = min(1.0, max(0.0, 0.5 - sdf(x + 0.5, y + 0.5)))
                if k:
                    c = tuple(round(a + (b - a) * k) for a, b in zip(c, col))
            row.append("#%02x%02x%02x" % c)
        rows.append("{" + " ".join(row) + "}")
    return " ".join(rows)


def disc(cx: float, cy: float, r: float):
    return lambda x, y: math.hypot(x - cx, y - cy) - r


def line(ax: float, ay: float, bx: float, by: float, width: float):
    """Round-capped line."""
    dx, dy = bx - ax, by - ay
    n = dx * dx + dy * dy or 1.0

    def d(x, y):
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / n))
        return math.hypot(x - ax - t * dx, y - ay - t * dy) - width / 2
    return d


def polygon(pts: list):
    """Filled polygon."""
    edges = list(zip(pts, pts[1:] + pts[:1]))
    lines = [line(*a, *b, 0) for a, b in edges]

    def d(x, y):
        inside = False
        for (ax, ay), (bx, by) in edges:
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                inside = not inside
        dist = min(f(x, y) for f in lines)
        return -dist if inside else dist
    return d


def arc(cx: float, cy: float, r: float, frac: float, width: float):
    """Arc clockwise from 12 o'clock covering *frac* of the circle."""
    sweep = math.tau * frac
    ends = [disc(cx + r * math.sin(a), cy - r * math.cos(a), width / 2) for a in (0, sweep)]

    def d(x, y):
        if math.atan2(x - cx, cy - y) % math.tau <= sweep:
            return abs(math.hypot(x - cx, y - cy) - r) - width / 2
        return min(e(x, y) for e in ends)
    return d


def orbit(size: int, frac: float, track: str, orb: str, accent: str) -> list:
    """The app icon as a timer: a dot travels round the orb and leaves a filled ring."""
    c, r, w = size / 2, size * 0.40, size * 0.055
    a = math.tau * frac
    return [
        (arc(c, c, r, 1, w), track),
        (arc(c, c, r, frac, w), accent),
        (disc(c, c, size * 0.17), orb),
        (disc(c + r * math.sin(a), c - r * math.cos(a), size * 0.085), accent),
    ]


def toggle(w: int, h: int, on: bool, track: str, knob: str) -> list:
    r = h / 2
    return [(line(r, r, w - r, r, h), track), (disc(w - r if on else r, r, r * 0.62), knob)]


_STAR = [(8 + rad * math.sin(i * math.pi / 5), 8.6 - rad * math.cos(i * math.pi / 5))
         for i, rad in enumerate([6.8, 3.0] * 5)]
_ICONS = {  # strokes on a 16 unit grid
    "close": [(4, 4, 12, 12), (12, 4, 4, 12)],
    "swap": [(2.5, 5, 13.5, 5), (11, 2.5, 13.5, 5), (11, 7.5, 13.5, 5),
             (13.5, 11, 2.5, 11), (5, 8.5, 2.5, 11), (5, 13.5, 2.5, 11)],
    "star": [(*a, *b) for a, b in zip(_STAR, _STAR[1:] + _STAR[:1])],
}


def icon(name: str, size: int, color: str) -> list:
    k = size / 16
    layers = [(line(*(v * k for v in s), 1.5 * k), color) for s in _ICONS[name.removesuffix("-full")]]
    if name == "star-full":
        layers.append((polygon([(x * k, y * k) for x, y in _STAR]), color))
    return layers
