from orbshacker import draw


def _px(frac):
    rows = draw.raster(40, 40, "#000000", draw.orbit(40, frac, "#333333", "#ffffff", "#00ff00"))
    return [r.split() for r in rows.strip("{}").split("} {")]


def test_orbit_fills_clockwise():
    # Points on the ring at 3 o'clock (x=36) and 9 o'clock (x=3).
    start, half, done = _px(0), _px(0.5), _px(1)
    assert start[20][35] == "#333333" and start[20][4] == "#333333"
    assert half[20][35] == "#00ff00" and half[20][4] == "#333333"
    assert done[20][35] == "#00ff00" and done[20][4] == "#00ff00"
    assert half[20][20] == "#ffffff"  # the orb


def test_every_icon_draws_something():
    for name in ("close", "swap", "star", "star-full"):
        assert "#ffffff" in draw.raster(20, 20, "#000000", draw.icon(name, 20, "#ffffff"))
