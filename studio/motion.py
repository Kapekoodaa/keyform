"""Time-addressable scene primitives, RGB frames and transition operators."""

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageColor, ImageOps
from compose import STYLES, font
from timing import ease, text_window, bar_window, progress, boundary
import math

cv.setNumThreads(1)


def spring(t, settle=0.65):
    x = 5.83 * max(t, 0) / settle
    return 1 - (1 + x) * math.exp(-x)


def mix(a, b, u):
    return tuple(round(x + (y - x) * u) for x, y in zip(a, b))


def camera(img, zoom, angle=0, anchor=(0.5, 0.5)):
    h, w = img.shape[:2]
    m = cv.getRotationMatrix2D((anchor[0] * w, anchor[1] * h), angle, zoom)
    return cv.warpAffine(img, m, (w, h), borderMode=cv.BORDER_REFLECT_101)


def transition(a, b, p, kind):
    if p <= 0:
        return a
    if p >= 1 or kind == "cut":
        return b
    u = ease(p)
    h, w = a.shape[:2]
    if kind == "dissolve":
        return cv.addWeighted(a, 1 - u, b, u, 0)
    if kind == "push":
        x = w - round(boundary(kind, u, w, h, h/2))
        return np.concatenate([a[:, x:], b[:, :x]], axis=1)
    if kind == "iris":
        mask = np.zeros((h, w), np.uint8)
        cv.circle(
            mask,
            (w // 2, h // 2),
            round(math.hypot(w, h) * u * 0.5),
            255,
            -1,
            cv.LINE_AA,
        )
    else:
        mask = np.zeros((h, w), np.uint8)
        x = round(boundary(kind, u, w, h, 0))
        cv.fillConvexPoly(
            mask, np.int32([[0, 0], [x, 0], [x - h * 0.25, h], [0, h]]), 255, cv.LINE_AA
        )
    return cv.blendLinear(a, b, 1 - mask.astype("f") / 255, mask.astype("f") / 255)


def artwork(kind, w, h, t, bg, fg, accent):
    canvas = np.full((h, w, 3), bg, np.uint8)
    r = min(w, h) * 0.445
    center = np.array([w / 2, h / 2])
    if kind == "particles":
        for i in range(500):
            a = i * 2.39996 + 0.21 * t
            rad = r * math.sqrt(i / 500) * (0.86 + 0.12 * math.sin(5 * a + 2.2 * t))
            point = center + rad * np.array([math.cos(a), math.sin(a)])
            cv.circle(
                canvas,
                tuple(point.round().astype(int)),
                max(1, round(r * (0.007 + 0.009 * math.cos(3 * a + t) ** 2))),
                mix(fg, accent, i / 500),
                -1,
                cv.LINE_AA,
            )
    elif kind == "rings":
        for j in range(14):
            a = j * math.pi / 7 + 0.36 * t
            pts = np.array([[0.25, -0.06], [0.94, -0.06], [0.94, 0.06], [0.25, 0.06]])
            c, s = math.cos(a), math.sin(a)
            cv.fillConvexPoly(
                canvas,
                np.int32(
                    center
                    + pts
                    @ np.array([[c, s], [-s, c]])
                    * r
                    * (0.88 + 0.09 * math.sin(t * 2 + j))
                ),
                accent if j % 3 else fg,
                cv.LINE_AA,
            )
    else:
        a = np.linspace(0, 2 * np.pi, 320)
        for j in range(57):
            u = j / 56
            if kind == "shell":
                angle = a + u * 3.1 + t * 0.23
                radius = (0.16 + 0.68 * u) * (
                    1 + 0.12 * np.sin(4 * a + t * 0.77 + u * 1.6)
                )
                x = radius * np.cos(angle) + 0.08 * np.cos(t + u * 3)
                y = radius * np.sin(angle)
            else:
                x = a / np.pi - 1
                y = (u - 0.5) * 0.8 + np.cos(x * 1.5) ** 2 * (
                    0.35 * np.sin(4 * x - 4 * u + t * 1.5)
                    + 0.19 * np.sin(7 * x + u * 2 + t)
                )
            pts = np.int32(center + r * np.column_stack((x, y)))
            cv.polylines(
                canvas,
                [pts],
                kind == "shell",
                mix(fg, accent, u),
                max(1, round(r * 0.004)),
                cv.LINE_AA,
            )
    return canvas


class Film:
    def __init__(self, plan, base, scale):
        self.plan = plan
        self.scale = scale
        self.w, self.h = [round(plan[k] * scale) for k in ("width", "height")]
        bg, fg, accent, self.face, _, self.entry = STYLES[plan["style"]]
        self.bg, self.fg, self.accent = map(ImageColor.getrgb, (bg, fg, accent))
        self.images = {}
        for i, s in enumerate(plan["scenes"]):
            if "image" in s:
                x, y, r, b = self.rect(s["artBox"])
                with Image.open(base / s["image"]) as img:
                    self.images[i] = np.array(
                        ImageOps.fit(
                            ImageOps.exif_transpose(img).convert("RGB"), (r - x, b - y)
                        )
                    )

    def rect(self, values):
        return tuple(round(v * self.scale) for v in values)

    def shot(self, i, t):
        s = self.plan["scenes"][i]
        bg, fg, accent = self.bg, self.fg, self.accent
        im = Image.new("RGB", (self.w, self.h), bg)
        d = ImageDraw.Draw(im)
        x, y, r, b = self.rect(s["artBox"])
        w, h = r - x, b - y
        if "data" in s:
            data = s["data"]
            f = font("Inter", round(38 * self.scale))
            for j, (k, v) in enumerate(data.items()):
                top = y + round((j + 0.5) * h / len(data))
                p = progress(t, bar_window(j))
                d.text((x, top), k, fg, font=f, anchor="ls")
                d.text((r, top), str(round(v * p)), fg, font=f, anchor="rs")
                length = round(w * v * p / max(data.values()))
                if length:
                    d.rectangle(
                        (x, top + 6, x + length - 1, top + round(24 * self.scale)),
                        accent,
                    )
        else:
            layer = (
                self.images[i]
                if i in self.images
                else artwork(s["art"], w, h, t, bg, fg, accent)
            )
            drift = 0.055 * ease(t / s["seconds"])
            z = 1 + drift + (0.075 if i in self.images else 0.16) * (1 - spring(t))
            im.paste(Image.fromarray(camera(layer, z)), (x, y))
            if s["layout"] == "cover":
                # Opaque under the type, falling away toward the subject.
                wide = self.w > self.h
                edge = np.linspace(0, 1, self.w if wide else self.h)
                if s.get("reverse"):
                    edge = 1 - edge
                fade = np.clip((edge - 0.48) / 0.42, 0, 1)
                strip = np.uint8(255 * (1 - fade * fade * (3 - 2 * fade)))
                mask = Image.fromarray(
                    strip[None, :] if wide else strip[:, None]
                ).resize(im.size)
                im.paste(bg, (0, 0, self.w, self.h), mask)
        # Clip line entrances to the text region. Final poses use measured baselines.
        left, top, right, bottom = self.rect(s["textBox"])
        block = Image.new("RGB", (right - left, bottom - top), bg)
        draw = ImageDraw.Draw(block)
        for j, line in enumerate(s["lines"]):
            p = progress(t, text_window(s, j))
            dx = 0.32 * (1 - p) if self.entry == "slide" else 0
            dy = 0.48 * (1 - p) if self.entry == "rise" else 0
            ox, oy = self.rect(line["origin"])
            draw.text(
                (
                    ox - left + dx * s["size"] * self.scale,
                    oy - top + dy * s["size"] * self.scale,
                ),
                line["text"],
                mix(bg, fg, p),
                font=font(self.face, round(s["size"] * self.scale)),
                anchor="ls",
            )
        im.paste(block, (left, top))
        return np.array(im)

    def at(self, t):
        shots = self.plan["scenes"]
        i = max(j for j, s in enumerate(shots) if s["start"] <= max(0, t))
        s = shots[i]
        elapsed = max(0, t - s["start"])
        frame = self.shot(i, elapsed)
        if i and elapsed < s["delay"]:
            prior = self.shot(i - 1, t - shots[i - 1]["start"])
            return transition(prior, frame, elapsed / s["delay"], s["transition"])
        return frame

    def frame(self, t, fps, blur=False):
        frame = self.at(t)
        if blur and any(
            0 < t - s["start"] < s["delay"] + 0.8 for s in self.plan["scenes"]
        ):
            dt = 0.32 / fps
            side = cv.addWeighted(self.at(t - dt), 0.5, self.at(t + dt), 0.5, 0)
            frame = cv.addWeighted(side, 0.66, frame, 0.34, 0)
        return frame
