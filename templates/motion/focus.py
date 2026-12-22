"""A single interaction across two registered app states."""

from motion import PRESS, ease, focus_state
import skia as s
import numpy as np
import cv2


def paint(color, alpha=1, width=0):
    p = s.Paint(Color=color, AntiAlias=True)
    p.setAlphaf(alpha)
    if width:
        p.setStrokeWidth(width)
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeJoin(s.Paint.kRound_Join)
    return p


def read(name):
    a = cv2.imread(name)
    if a is None:
        raise ValueError(f"Cannot read capture {name}")
    return a


class Focus:
    def __init__(self, brief):
        a, b = [read(brief[k]) for k in ("before", "after")]
        if a.shape != b.shape:
            raise ValueError("Both states need the same dimensions")
        h, w = a.shape[:2]
        if w * 9 != h * 16:
            raise ValueError("Capture the same 16:9 viewport in both states")
        self.size = (w, h)
        self.target = brief["target"]
        self.result = brief["result"]
        view, pointer, _ = self.state(PRESS)
        x, y, rw, rh = self.target
        if min(rw * view.zoom, rh * view.zoom) < 68:
            raise ValueError("Control is too small at contact. Capture a tighter pair.")
        x, y, rw, rh = self.result
        change = np.max(cv2.absdiff(a, b)[y : y + rh, x : x + rw], axis=2) > 12
        self.fraction = float(change.mean())
        if self.fraction < 0.01:
            raise ValueError(
                "Under 1% of result pixels visibly change. Check states and tighten result."
            )
        self.plates = [
            s.Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGBA)) for im in (a, b)
        ]

    def state(self, t):
        return focus_state(t, self.size, self.target, self.result)

    def frame(self, t, w):
        view, (px, py), change = self.state(t)
        out = np.empty((w * 9 // 16, w, 4), np.uint8)
        surface = s.Surface(out, colorType=s.ColorType.kBGRA_8888_ColorType)
        c = surface.getCanvas()
        c.clear(0xFF17171B)
        c.scale(w / 1920, w / 1920)
        c.save()
        view.apply(c)

        def draw(i, opacity=1):
            c.drawImage(
                self.plates[i],
                0,
                0,
                s.SamplingOptions(s.FilterMode.kLinear),
                paint(0xFFFFFFFF, opacity),
            )

        if change < 1:
            draw(0)
        if change > 0:
            # Immediate control response. The result stays pending until framed.
            draw(1, change)
            reveal = ease(t, PRESS + 0.94, 3.98)
            if reveal < 1:
                c.save()
                c.clipRect(s.Rect.MakeXYWH(*self.result))
                draw(0, 1 - reveal)
                c.restore()
        # Quiet any partially visible controls while the result is in focus.
        emphasis = ease(t, 2.85, 3.54) * (1 - ease(t, 4.35, 5.3))
        if emphasis:
            c.clipRect(s.Rect.MakeXYWH(*self.result), s.ClipOp.kDifference)
            c.drawPaint(paint(0xFF141419, 0.87 * emphasis))
        c.restore()
        vis = ease(t, 0.75, 1.08) * (1 - ease(t, PRESS + 0.19, PRESS + 0.5))
        if vis:
            c.translate(*view.project(px, py))
            down = ease(t, PRESS - 0.1, PRESS) - ease(t, PRESS, PRESS + 0.17)
            scale = 1.6 - 0.42 * down
            c.scale(scale, scale)
            c.rotate(-14)
            cursor = s.Path()
            cursor.addPoly(
                [(0, 0), (0, 46), (12, 36), (21, 55), (30, 51), (21, 32), (36, 32)],
                True,
            )
            c.drawPath(cursor, paint(0xFF101018, vis, 5))
            c.drawPath(cursor, paint(0xFFFFFFFF, vis))
        return out


def cues():
    return dict(
        seconds=6,
        fps=60,
        palette="product",
        cues=[
            dict(effect="slide", at=0.56, gain_db=-6, pan_end=0.28),
            dict(effect="mouse", take="b", at=PRESS, gain_db=-2),
            dict(effect="cloth", at=2.63, gain_db=-5),
            dict(effect="dock", at=3.82, gain_db=-2),
            dict(effect="slide", take="b", at=4.7, gain_db=-6),
        ],
    )


def progress_meter(brief):
    """Project the changed pixels back onto the before-to-after color difference."""
    a, b = [read(brief[k]) for k in ("before", "after")]
    h, w = a.shape[:2]
    x, y, rw, rh = brief["result"]

    def thumb(im):
        return cv2.resize(im, (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32)

    start = thumb(a[y : y + rh, x : x + rw])
    delta = thumb(b[y : y + rh, x : x + rw]) - start
    energy = float(np.sum(delta * delta))
    if energy < 1:
        raise ValueError("Result is indistinguishable after downsampling")

    def measure(t, img):
        view, _, _ = focus_state(t, (w, h), brief["target"], brief["result"])

        def point(px, py):
            return tuple(round(v * img.shape[1] / 1920) for v in view.project(px, py))

        l, top = point(x, y)
        r, bottom = point(x + rw, y + rh)
        if not (0 <= l < r <= img.shape[1] and 0 <= top < bottom <= img.shape[0]):
            raise ValueError(f"Result outside frame at {t:.2f}s")
        seen = thumb(img[top:bottom, l:r])
        return round(float(np.sum((seen - start) * delta)) / energy, 3)

    return measure
