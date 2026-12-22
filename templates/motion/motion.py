"""Small deterministic building blocks. Time in seconds, geometry in source pixels."""

from dataclasses import dataclass
from math import exp, log, sin, pi


def ease(t, start, stop):
    if stop <= start:
        raise ValueError("A move needs positive duration")
    x = max(0, min(1, (t - start) / (stop - start)))
    return x * x * x * (10 + x * (-15 + 6 * x))


def mix(a, b, u):
    return a + (b - a) * u


@dataclass(frozen=True)
class View:
    x: float
    y: float
    zoom: float

    def project(self, x, y):
        return (960 + (x - self.x) * self.zoom, 540 + (y - self.y) * self.zoom)

    def apply(self, canvas):
        canvas.translate(960, 540)
        canvas.scale(self.zoom, self.zoom)
        canvas.translate(-self.x, -self.y)


def fit(rect, size, fill=0.72, limit=4):
    """Bound the crop to a 16:9 board, even with edge controls."""
    x, y, w, h = rect
    W, H = size
    if not (0 <= x < x + w <= W and 0 <= y < y + h <= H):
        raise ValueError(f"Outside the {W} x {H} source: {rect}")
    z = max(1920 / W, min(1920 / w * fill, 1080 / h * fill, limit * 1920 / W))

    def clamp(v, bound, half):
        return min(bound - half, max(half, v))

    return View(clamp(x + w / 2, W, 960 / z), clamp(y + h / 2, H, 540 / z), z)


def travel(a, b, u, arc=0):
    """Interpolate centers in source space and magnification in log space."""
    return View(
        mix(a.x, b.x, u),
        mix(a.y, b.y, u) + arc * sin(pi * u),
        exp(mix(log(a.zoom), log(b.zoom), u)),
    )


def flight(u, x0, x1, floor, height):
    return mix(x0, x1, u), floor - 4 * height * u * (1 - u)


def response(u, p):
    """One cubic for both the drawn graph and the moving object."""
    return (
        3 * (1 - u) ** 2 * u * mix(1 / 3, 1.61, p)
        + 3 * (1 - u) * u * u * mix(2 / 3, 1.07, p)
        + u**3
    )


ARCS = [
    (2.55, 3.05, -464, -28, 476),
    (3.05, 3.46, -28, 308, 294),
    (3.46, 3.75, 308, 533, 149),
    (3.75, 3.95, 533, 641, 58),
]
CONTACTS = [a[0] for a in ARCS] + [ARCS[-1][1]]
PRESS = 2.15


def focus_state(t, size, target, result):
    home = fit((0, 0, *size), size)
    close = fit(target, size, 0.55, 3.6)
    proof = fit(result, size, 0.86)
    approach = ease(t, 0.28, 1.62)
    reveal = ease(t, PRESS, PRESS + 0.36)
    move = ease(t, PRESS + 0.2, 3.65)
    release = ease(t, 4.35, 5.65)
    view = travel(travel(travel(home, close, approach), proof, move), home, release)
    x, y, w, h = target
    u = ease(t, 0.83, 1.93)
    pointer = (
        mix(size[0] * 0.45, x + w * 0.79, u),
        mix(size[1] * 0.77, y + h * 0.61, u) - 0.08 * size[1] * sin(pi * u),
    )
    return view, pointer, reveal
