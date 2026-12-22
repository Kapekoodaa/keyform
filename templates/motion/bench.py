"""Bounce. Run from a project copy, one brief per process."""

from motion import ARCS, CONTACTS, flight, response as curve
from pathlib import Path
import json

brief = json.loads(Path("brief.json").read_text())
import skia as s, cv2, numpy as np
from math import sin, cos, pi, exp, floor

cv2.setNumThreads(1)
fonts = {i: s.Typeface.MakeFromFile(str(i) + ".ttf") for i in [460, 610, 900]}


def E(a, b, t=None):
    p = max(0, min(1, ((T if t is None else t) - a) / (b - a)))
    return p * p * p * (10 + p * (-15 + 6 * p))


def L(a, b, p):
    return a + (b - a) * p


W = "ffffff"
K = "07070a"
G = "99999f"
B = "3568fa"
D = "18181b"


def ink(c=W, o=1, l=0):
    p = s.Paint(Color=int("ff" + c, 16), AntiAlias=True)
    p.setAlphaf(max(0, min(1, o)))
    if l:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(l)
        p.setStrokeCap(s.Paint.kRound_Cap)
        p.setStrokeJoin(s.Paint.kRound_Join)
    return p


def box(x, y, w, h, r, c, o=1, l=0):
    C.drawRoundRect(s.Rect.MakeXYWH(x, y, w, h), r, r, ink(c, o, l))


def dot(x, y, r, c=W, o=1, l=0):
    C.drawCircle(x, y, r, ink(c, o, l))


def line(pts, c=W, l=3, o=1):
    C.drawPoints(s.Canvas.kPolygon_PointMode, pts, ink(c, o, l))


def tx(a, x, y, z, f=460, c=W, o=1, align=0, k=0):
    F = s.Font(fonts[f], z)
    F.setSubpixel(True)
    F.setHinting(s.FontHinting.kNone)
    F.setLinearMetrics(True)
    widths = F.getWidths(F.textToGlyphs(a))
    w = sum(widths) + k * (len(a) - 1)
    x -= w * align
    if not k:
        C.drawString(a, x, y, F, ink(c, o))
    else:
        for ch, dx in zip(a, widths):
            C.drawString(ch, x, y, F, ink(c, o))
            x += dx + k
    return w


def group(x=0, y=0, z=1, rot=0):
    C.save()
    C.translate(x, y)
    C.rotate(rot)
    C.scale(z, z)


def end():
    C.restore()


def pointer(x, y, p=1):
    group(x, y, p, -12)
    path = s.Path()
    path.addPoly(
        [(0, 0), (0, 43), (11, 34), (18, 51), (26, 47), (19, 31), (34, 31)], True
    )
    C.drawPath(path, ink(K, 1, 5))
    C.drawPath(path, ink(W))
    end()


from functools import lru_cache

A = brief["accent"]
LABEL = bytes(round(0.66 * v + 0.34 * 255) for v in bytes.fromhex(A)).hex()
W = "fff9ed"
K = "1d1b20"
P = "f3eee4"


def make(a):
    return s.Image.fromarray(
        a.astype("uint8"), colorType=s.ColorType.kRGBA_8888_ColorType
    )


def stamp(im, x=0, y=0, z=1, o=1, sy=None):
    w = im.width() * z
    h = im.height() * (z if sy is None else sy)
    C.drawImageRect(
        im,
        s.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h),
        s.SamplingOptions(s.FilterMode.kLinear),
        ink(W, o),
    )


def color(k):
    return np.array(list(bytes.fromhex(k)), np.float32)


def sh(x, y, rx, ry, c=K, o=0.3):
    group(x, y)
    C.scale(rx, ry)
    p = ink(c, o)
    p.setShader(
        s.GradientShader.MakeRadial(
            (0, 0), 1, [int("ff" + c, 16), int("00" + c, 16)], [0, 1]
        )
    )
    C.drawCircle(0, 0, 1, p)
    end()


def gloss(mask, c, bevel, orb=False):
    h, w = mask.shape
    yy, xx = np.mgrid[-1 : 1 : complex(h), -1 : 1 : complex(w)].astype("float32")
    if orb:
        X, Y = xx, yy
        d = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1))
    else:
        z = cv2.GaussianBlur(
            cv2.distanceTransform(mask, cv2.DIST_L2, 5), (0, 0), bevel * 0.12
        )
        d = 1 - np.exp(-z / bevel)
        Y, X = np.gradient(-d * bevel * 2)
        X += xx * 0.19
        Y += yy * 0.23
        norm = np.sqrt(1 + X * X + Y * Y)
        X /= norm
        Y /= norm
        d = 1 / norm

    def spot(x, y, a, b):
        return np.exp(-(((X - x) / a) ** 2) - ((Y - y) / b) ** 2)

    base = color(c)
    hlt = (
        spot(-0.36, -0.57, 0.28, 0.085)
        + spot(-0.52, -0.4, 0.05, 0.15)
        + 0.85 * spot(0.63, -0.45, 0.055, 0.21)
        + 0.53 * spot(0.24, 0.79, 0.43, 0.048)
    )
    ambient = (
        0.83 - 0.28 * Y + 0.13 * np.sin(yy * 4 + xx * 3) + 0.19 * spot(0, -0.8, 1, 0.24)
    )
    if c == A:
        ambient = 0.99 - 0.12 * Y + 0.11 * yy
    if c == W:
        ambient = (
            0.94
            - 0.13 * Y
            + 0.08 * np.cos(yy * 4 + xx * 2)
            - 0.32 * spot(0, 0.32, 1, 0.1)
        )
    rgb = ambient[:, :, None] * base
    rgb += (
        (1 - d) ** 2 * 115
        + hlt * (181 if c == K else 258)
        + spot(-0.22, -0.57, 0.55, 0.3) * 42
    )[:, :, None]
    rgb += (
        spot(0.1, 0.66, 0.68, 0.18)[:, :, None]
        * color("ffae49")
        * (0.45 if c == A else 0.07)
    )
    return make(np.dstack((np.clip(rgb, 0, 255), mask)))


@lru_cache(None)
def glyph(ch, c):
    f = s.Font(fonts[900], 330)
    f.setHinting(s.FontHinting.kNone)
    sf = s.Surface(440, 440)
    cn = sf.getCanvas()
    cn.clear(0)
    cn.drawString(ch, 220 - f.measureText(ch) * 0.5, 340, f, ink())
    mask = sf.makeImageSnapshot().toarray()[:, :, 3].copy()
    return gloss(mask, c, 21)


def sphere(c):
    y, x = np.mgrid[-1:1:512j, -1:1:512j]
    return gloss(
        np.clip((1 - x * x - y * y) * 32000, 0, 255).astype("uint8"), c, 0, True
    )


marble = sphere(A)
pearl = sphere(W)


def ball(x, y, r, stretch=1, im=marble, o=1):
    stamp(im, x, y, r * stretch / 256, o, r / stretch / 256)


def bgimg(light):
    y, x = np.mgrid[-1:1:540j, -1:1:960j].astype(np.float32)
    if light:
        a = color(P) - ((x * x + y * y) * 5)[:, :, None]
    else:
        a = color("232326") + (0.5 + 0.5 * np.cos((y + 0.86) * 1.75 + x * 0.22))[
            :, :, None
        ] * color("86827a")
        a += np.exp(-(((x + 0.08) / 0.65) ** 2) - ((y - 1.08) / 0.39) ** 2)[
            :, :, None
        ] * color(A)
        a -= ((x * x + y * y) * 10)[:, :, None]
    return make(np.dstack((np.clip(a, 0, 255), np.full(x.shape, 255))))


dark = bgimg(False)
light = bgimg(True)


def back(im):
    stamp(im, 0, 0, 2.01)


def clip(x, y, w, h, r=0):
    C.clipRRect(s.RRect.MakeRectXY(s.Rect.MakeXYWH(x, y, w, h), r, r), True)


def lettering(word, width):
    f = s.Font(fonts[900], 330)
    widths = f.getWidths(f.textToGlyphs(word))
    full = sum(widths)
    advance = -full / 2
    xs = []
    for w in widths:
        xs.append(advance + w / 2)
        advance += w
    return xs, min(1, width / full)


word = brief["opening"]
xs, scale = lettering(word, 1440)
hero = word.index("O")
if word == "BOUNCE":
    xs, scale = [-558, -338, -103, 126, 356, 565], 1


def title():
    a = E(-0.19, 0.87)
    b = E(1.13, 1.98)
    group(
        -xs[hero] * scale * b + 860 * (1 - a),
        -60 * (1 - a),
        (1.02 + 0.8 * (1 - a) + 0.74 * b - (T - 0.85) * 0.12) * scale,
        12 * (a - 1),
    )
    for i, (l, x) in enumerate(zip(word, xs)):
        k = E(-0.26 + i * 0.065, 0.56 + i * 0.062)
        out = E(1.21 + 0.047 * abs(i - hero), 1.72 + 0.05 * abs(i - hero))
        y = (1 - k) * (-1) ** i * 580
        f = s.Font(fonts[900], 330)
        C.drawString(
            l,
            x - f.measureText(l) * 0.5,
            120,
            f,
            ink(W, 0.24 * (1 - E(1.52, 2.14)) * k, 1.2),
        )
        if i == hero:
            continue
        group(
            x,
            y + sin(pi * k) * 75 + out * (i - hero) * 35,
            1,
            (-1) ** i * (1 - k) * 66 + out * 48,
        )
        C.scale(max(0.001, (1 - out) * k), 1 - out * 0.8)
        stamp(glyph(l, W), 0, 0, 1, k * (1 - out))
        end()
    end()
    u = E(1.22, 1.89)
    v = E(1.79, 2.24)
    x = (
        xs[hero] * scale * (1.02 + 0.8 * (1 - a) - (T - 0.85) * 0.12) + 860 * (1 - a)
    ) * (1 - u) - 464 * v
    y = -56 * v
    z = (
        1.02
        + 0.81 * (1 - a)
        - 0.12 * (T - 0.85)
        + 0.68 * u
        - 0.76 * v
        + 5.43 * (1 - E(-0.08, 0.56))
    )
    z *= L(scale, 1, u)
    stamp(glyph("O", W), x, y, z, 1 - E(1.35, 1.56))
    stamp(glyph("O", A), x, y, z, E(1.32, 1.55) * (1 - E(1.98, 2.22)))
    ball(x, y, 98 * v, 1, marble, v)


def pos():
    if T < 2.55:
        v = max(0, (T - 2.24) / 0.31)
        return -464, -56 + 255 * v * v, 1 - 0.16 * v
    for a, b, x, m, H in ARCS:
        if T < b:
            u = (T - a) / (b - a)
            return *flight(u, x, m, 199, H), 1 - 0.1 * (2 * u - 1) ** 2
    return 641 - 1105 * curve(E(5.04, 5.94), 1), 199, 1


def stage():
    if T < 2.24:
        title()
    if T < 1.88:
        return
    u = E(1.88, 2.39)
    e = E(4.7, 5.14)
    m = E(5.63, 6.18)
    x, y, z = pos()
    line([(-815 * u, 297), (815 * u, 297)], W, 2, u * (1 - m) * 0.77)
    if T > 2.24:
        for a, b, l, r, H in ARCS:
            for j in range(1, 32):
                v = j / 32
                if T > a + v * (b - a):
                    dot(*flight(v, l, r, 199, H), 3.7, W, 0.76 * (1 - e))
        for hit in CONTACTS:
            f = (T - hit) / 0.095
            if -0.23 < f < 1.3:
                z = L(z, 1.39, exp(-7 * f * f))
        y = min(y, 297 - 98 / z) + max(0, 98 - 98 / z) * exp(-(((y - 199) / 65) ** 2))
        sh(x, 290, 220, 27, "100905", 0.54 * max(0, 1 - abs(y - 199) / 530) * (1 - m))
        if m:
            box(-585, 78, 242 + 424 * m, 242, 121, "ffffff", 0.21 * m)
            box(-585, 78, 242 + 424 * m, 242, 121, W, 0.72 * m, 3)
        ball(x, y, 98, z)
    p = E(2.31, 2.77) * (1 - m)
    if p:
        tx("Squash", -53, 414, 71, 610, W, p * (1 - e), 1)
        tx("&", 0, 414, 71, 460, W, p * (1 - e), 0.5)
        tx("stretch", 50, 414, 71, 610, LABEL, p * (1 - e))
        tx("Ease out", 0, 414, 75, 610, W, p * e, 0.5)


def editor():
    a = E(3.54, 4.27)
    b = E(5.43, 6.21)
    z = 1 - 0.409 * a + 0.82 * b + 0.024 * sin(T * 6) * a * (1 - b)
    if a:
        box(-960, -540, 1920, 1080, 0, "373639")
        sh(0, -550, 1510, 960, "948d83", 0.91)
        for i in range(-19, 20):
            for j in range(-10, 11):
                dot(i * 56, j * 56, 1.5, W, 0.18)
    group(
        (464 - 212 * E(5.79, 6.21)) * b * z,
        -156 * a * (1 - b) - 199 * b * z,
        z,
        2.4 * sin(pi * b),
    )
    if a:
        for i in range(13):
            box(
                -972 - 3 * i,
                -634 - 3 * i,
                1944 + 6 * i,
                1720 + 6 * i,
                37 + 3 * i,
                "070408",
                0.039,
            )
        box(-972, -658, 1944, 1722, 32, "212125")
        tx(brief["brand"], -874, -587, 46, 610, W)
        dot(-916, -603, 14, A)
        tx("Preview", 0, -586, 39, 460, W, 0.78, 0.5)
        tx("Export", 884, -585, 38, 610, W, 1, 1)
        box(-960, 552, 1920, 490, 25, "17171a")
        tx("Position X", -891, 660, 43, 610, W)
        tx("Bezier", -891, 735, 39, 460, LABEL)
        tx("Velocity", -891, 804, 37, 460, G)
        p = E(4.36, 5.01)
        j = E(5.04, 5.94)
        for i in range(6):
            line([(-455, 984 - i * 70), (897, 984 - i * 70)], W, 1, 0.13)
        for i in range(11):
            line([(-455 + i * 135, 600), (-455 + i * 135, 984)], W, 1, 0.13)

        def pt(u):
            return -455 + 1350 * u, 984 - 233 * curve(u, p)

        h = (-5, 984 - 233 * L(1 / 3, 1.61, p))
        for l, r in [(pt(0), h), (pt(1), (445, 984 - 233 * L(2 / 3, 1.07, p)))]:
            line([l, r], A, 3)
            dot(*r, 11, A)
        line([pt(i * 0.01) for i in range(101)], W, 6)
        x, y = pt(j)
        line([(x, 590), (x, 1008)], A, 4)
        dot(x, y, 15, W)
        for u in [0, 1]:
            dot(*pt(u), 11, W)
        v = E(4.04, 4.53)
        pointer(h[0] + 380 * (1 - v), h[1] + 98 * (1 - v), 1.71 * v * (1 - E(5, 5.4)))
    C.save()
    clip(-960, -540, 1920, 1080, 9 * a)
    back(dark)
    if T > 5.57:
        end()
        end()
        stamp(dark, 0, 0, 2.01, E(5.57, 6.08))
        group(
            (464 - 212 * E(5.79, 6.21)) * b * z,
            -156 * a * (1 - b) - 199 * b * z,
            z,
            2.4 * sin(pi * b),
        )
        C.save()
    sh(-300 + 350 * sin(T * 3), -350, 1280, 1170, "ffcc86", 0.115 * (1 - b))
    if T < 2.6:
        for i in range(45):
            x = 980 * sin(i * 123 + T * 0.32)
            y = ((87 * i - T * (54 + i * 4)) % 1180) - 590
            dot(x, y, 1 + i % 4, W, 0.59 * E(0.16, 0.83) * (1 - E(1.7, 2.42)))
    stage()
    end()
    end()


def bloom(x, y, z, open=1):
    group(x, y, z, 38 * T)
    for i in range(14):
        group(0, 0, 1, i * 360 / 14)
        C.scale(1, 1.04 + 0.095 * sin(4 * T + 0.72 * i))
        stamp(marble, 0, -94 * open, 0.154 * open, 1, 0.346 * open)
        end()
    ball(0, 0, 58 * open, 1, pearl)
    end()


def toggle():
    p = E(6.26, 6.76)
    q = E(6.74, 7.36)
    r = E(7.01, 7.35)
    back(dark)
    stamp(light, 0, 0, 2.01, r)
    group(-299 - 61 * p + 360 * q, 0, 1.411 + 0.29 * p - 0.38 * q)
    w = 666 - 424 * q
    box(-121, -121, w, 242, 121, "ffffff", 0.21 * (1 - q))
    box(-121, -121, w, 242, 121, W, 0.72 * (1 - q), 3)
    box(-121, -121, w, 242, 121, A, p * (1 - q))
    x = 424 * p * (1 - q)
    group(x, 0, 1)
    if q:
        bloom(0, 0, 1, q)
    ball(0, 0, 98 - 40 * q, 1 + 0.16 * sin(pi * p), marble, 1 - p)
    ball(0, 0, 98 - 40 * q, 1, pearl, p * (1 - q))
    end()
    end()
    tx("Morph", 0, 355, 69, 610, W, E(6.17, 6.49) * (1 - E(6.77, 7.1)), 0.5)


def cube(t):
    pts = []
    for i in range(8):
        x, y, z = [88 if i >> j & 1 else -88 for j in range(3)]
        a = t * 2
        b = 0.45 + 0.21 * cos(t * 4)
        x, z = x * cos(a) - z * sin(a), x * sin(a) + z * cos(a)
        y, z = y * cos(b) - z * sin(b), y * sin(b) + z * cos(b)
        pts.append((x, y, z))
    faces = [
        [0, 1, 5, 4],
        [2, 3, 7, 6],
        [1, 3, 7, 5],
        [0, 2, 6, 4],
        [0, 1, 3, 2],
        [4, 5, 7, 6],
    ]
    for i in sorted(range(6), key=lambda j: sum(pts[k][2] for k in faces[j]))[3:]:
        path = s.Path()
        path.addPoly([pts[j][:2] for j in faces[i]], True)
        C.drawPath(path, ink([A, A, W, W, "d0cabe", "d0cabe"][i]))
        C.drawPath(path, ink(K, 1, 4))


def gallery():
    back(light)
    a = E(7.35, 7.96)
    b = E(7.89, 8.64)
    c = E(8.61, 9.42)
    d = E(9.43, 10.15)
    f = E(10.27, 10.87)
    # focus follows the study grid
    x = -548 * b + 1096 * c - 548 * d
    y = -196 + 392 * b - 196 * d
    z = 1.321 + 1.80 * a + 0.12 * b - 0.11 * c - 2.03 * d + 2.7 * f
    group(
        -x * z,
        -y * z - 2370 * f,
        z,
        -10 * sin(pi * a) + 8 * sin(pi * b) - 6 * sin(pi * c) + 4 * sin(pi * d),
    )
    for i, name in enumerate(
        ["Kinetic type", "Radial repeat", "Rotation", "Rhythm", "Springs", "Paths"]
    ):
        group((i % 3 - 1) * 548, -196 if i < 3 else 196)
        if i != 1 and T < 7.96:
            h = E(7.35, 7.88)
            C.scale(h, h)
        if i != 1 or a > 0:
            tx(name, -214, -147, 33, 610, K, a * (0.0 + 0.99 * d))
        if i == 0:
            for j, ch in enumerate("Type"):
                group(
                    -157 + 106 * j, 41 + 21 * sin(T * 7 - j), 0.64, 8 * cos(T * 6 - j)
                )
                stamp(glyph(ch, K))
                end()
        if i == 1:
            bloom(0, 24 * a * d, 1 - 0.32 * a)
        if i == 2:
            group(0, 22)
            cube(T)
            end()
        if i == 3:
            for k in range(13):
                h = 48 + 170 * (0.5 + 0.5 * cos(k * 0.85 + T * 9)) * abs(
                    cos(k * 0.27 + T * 3)
                )
                box(-216 + k * 34, 134 - h, 25, h, 12, A if k in [3, 4, 9] else K)
                box(-211 + k * 34, 140 - h, 14, 4, 2, W, 0.5)
        if i == 4:
            sh(0, 155, 289, 45, K, 0.28)
            box(-221, -111, 442, 267, 37, A)
            box(-207, -103, 412, 3, 2, W, 0.5)
            for j in range(3):
                t = (T * 1.52 - j * 0.18) % 1
                ball(
                    (j - 1) * 116,
                    89 - 146 * sin(pi * t),
                    41,
                    1 + 0.24 * exp(-50 * t * t),
                    pearl,
                )
        if i == 5:

            def path(u):
                return 438 * u - 219, 15 + 83 * sin(2 * pi * u + T * 3)

            line([path(j / 120) for j in range(121)], K, 5)
            ball(*path(0.5 + 0.48 * sin(T * 4)), 29)
        end()
    end()


rate = 60


def final():
    p = E(10.37, 10.88)
    q = E(12.12, 12.76)
    group(
        0,
        1120 * (1 - p) - 1180 * q,
        1.63 - 0.77 * p + 0.55 * q - 0.089 * E(11.13, 12.29),
        -7 * (1 - p),
    )
    C.save()
    clip(-1010, -160, 1240, 320)
    for j, endnum in enumerate(map(int, str(rate * 14))):
        v = E(10.27, 11.38 + 0.17 * j)
        n = (endnum + 10) - (1 - v) * (9 + 4 * j)
        for k in range(floor(n), floor(n) + 2):
            off = k - n
            stamp(
                glyph(str(k % 10), K if j < 2 else A),
                -544 + 262 * j,
                off * 318,
                1.12,
                1 - 0.82 * abs(off),
            )
    end()
    tx("frames", 245, 1, 127, 610, K, 1, 0, -4)
    tx(f"{rate} per second", 250, 91, 62, 460, K, E(11.34, 11.88) * 0.64)
    end()
    if T > 12.15:
        group(0, 730 * (1 - q), 0.8 - 0.103 * E(12.43, 13.97))
        f = s.Font(fonts[900], 330)
        word = brief["brand"]
        ww = f.getWidths(f.textToGlyphs(word))
        span = sum(ww) - 9 * (len(ww) - 1)
        xx = -span * 0.5
        fit = min(1, 1960 / span)
        C.scale(fit, fit)
        for i, ch in enumerate(word):
            u = E(
                12.15 + i * 0.282 / (len(word) - 1), 12.69 + i * 0.282 / (len(word) - 1)
            )
            group(xx + ww[i] / 2, 750 * (1 - u), 1, 19 * (1 - u))
            C.scale(1, u + 0.001)
            stamp(glyph(ch, A if i == 0 else K))
            end()
            xx += ww[i] - 9
        end()


def frame(t, w=960):
    global C, T
    T = t
    h = w * 9 // 16
    buf = np.empty((h, w, 4), np.uint8)
    surf = s.Surface(buf, colorType=s.ColorType.kBGRA_8888_ColorType)
    C = surf.getCanvas()
    C.scale(w / 1920, w / 1920)
    C.translate(960, 540)
    if t < 6.21:
        editor()
    elif t < 7.35:
        toggle()
    elif t < 10.87:
        gallery()
    else:
        back(light)
    if t > 10.33:
        final()
    if t > 13.62:
        box(-960, -540, 1920, 1080, 0, "151416", E(13.62, 14))
    return buf
