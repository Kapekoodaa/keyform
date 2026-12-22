"""An 11.3-second A/V sync study. Run with the Studio dependencies and FFmpeg."""

import argparse
import json
import subprocess
import sys
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).resolve().parents[2]
SOUND = ROOT / "sound"
sys.path.insert(0, str(ROOT))
from sound import prepare, render  # noqa: E402
from sound.engine import save_json  # noqa: E402
from sound.review import inspect_file  # noqa: E402

W, H, FPS = 1920, 1080, 60
INK, PAPER, LIME, MOSS = "#181b18", "#f3f2ea", "#d1ff57", "#465539"
CX, CY = W / 2, H / 2


def ease(x):
    x = max(0, min(1, x))
    return x**3 * (10 + x * (6 * x - 15))


def lerp(a, b, u):
    return a + (b - a) * u


def blend(a, b, u):
    return tuple(round(lerp(int(a[i : i + 2], 16), int(b[i : i + 2], 16), u)) for i in [1, 3, 5])


@lru_cache(None)
def font(size):
    face = ImageFont.truetype(str(ROOT / "templates/forma/Inter.ttf"), size)
    face.set_variation_by_axes(
        [690 if a["maximum"] >= 700 else a["default"] for a in face.get_variation_axes()]
    )
    return face


def ellipse(draw, x, y, rx, ry, color):
    draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=color)


def pointer(draw, x, y, scale):
    for k, color in [(1, PAPER), (0.87, INK)]:
        path = [(0, 0), (12, 90), (31, 68), (48, 103), (64, 96), (47, 62), (76, 60)]
        draw.polygon(
            [
                (x + (i * k + 28 * (1 - k)) * scale, y + (j * k + 54 * (1 - k)) * scale)
                for i, j in path
            ],
            color,
        )


def panel(t):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    opening = ease((t - 0.46) / 0.48)
    first = sin(pi * min(1, max(0, (t - 0.276) / 0.146)))
    switch = ease((t - 1.6) / 0.29)
    press = sin(pi * min(1, max(0, (t - 1.54) / 0.156)))
    left = 548 - 77 * opening
    right = lerp(840, W - left, opening)
    pad = 7 * first
    rect = (left + pad, CY - 146 + pad, right - pad, CY + 146 - pad)
    d.rounded_rectangle(rect, 146 - pad, INK)
    # Reveal the controls through the expanding housing.
    contents = Image.new("RGB", (W, H), INK)
    surface = ImageDraw.Draw(contents)
    surface.text((763, CY - 3), "Sound", font=font(92), anchor="lm", fill=PAPER)
    surface.rounded_rectangle((1105, CY - 84, 1385, CY + 84), 84, blend("#4c5049", LIME, switch))
    tx = 1190 + switch * 110
    r = 65 - 7 * press
    ellipse(surface, tx, CY, r, r, blend(PAPER, INK, switch))
    for left_edge, right_edge, delay in [(758, 1050, 0.69), (1100, 1390, 0.82)]:
        opacity = ease((t - delay) / 0.12)
        if opacity:
            crop = contents.crop((left_edge, 440, right_edge, 640))
            label = Image.blend(Image.new("RGB", crop.size, INK), crop, opacity)
            im.paste(label, (left_edge, 440))
    x = lerp(694, 617, opening)
    hit = ease((t - 2.04) / 0.28)
    for i, h in enumerate([20, 42, 66, 34, 52]):
        length = lerp(12, h * (1 + 0.27 * sin(t * 16 + i * 1.76) * exp(-max(0, t - 2.34) * 2)), hit)
        bar_x = x + (i - 2) * 26
        d.rounded_rectangle(
            (bar_x - 8, CY - length, bar_x + 8, CY + length), 8, blend(PAPER, LIME, hit)
        )
    enter = ease(t / 0.3)
    travel = ease((t - 0.81) / 0.75)
    leave = ease((t - 1.82) / 0.62)
    pointer(
        d,
        lerp(510, 694, enter) + 496 * travel + 318 * leave,
        lerp(824, 540, enter) - 81 * sin(pi * travel) + 570 * leave,
        1 - 0.16 * (first + press),
    )
    return im


def puck(t, path, events):
    im = Image.new("RGB", (W, H), LIME)
    d = ImageDraw.Draw(im)
    radius = 93
    x, y = map(float, path(min(t, path.x[-1])))
    x, y = x * W, y * H
    floor = 0.78 * H + radius
    hit, bounce, stop, resolve = [e["at"] for e in events]
    # Position is the same normalized trajectory that drives stereo and brightness.
    squash = sum(
        a * exp(-(((t - at) / 0.043) ** 2))
        for at, a in [(hit, 0.21), (bounce, 0.13), (stop, 0.055)]
    )
    ry = radius * (1 - squash)
    rx = radius**2 / ry
    y += radius - ry
    d.rectangle((0, floor, W, H), INK)
    shadow = 1 - min(1, max(0, (floor - y - radius) / H) * 2)
    ellipse(d, x, floor - 3, 72 + shadow * 67, 5 + shadow * 6, blend("#bded4d", MOSS, shadow))
    for k in range(2):
        u = (t - resolve - 0.085 * k) / 0.73
        if 0 < u < 1:
            r = radius + 245 * (1 - (1 - u) ** 3)
            d.arc((x - r, y - r, x + r, y + r), 180, 360, fill=blend(INK, LIME, u), width=6)
    ellipse(d, x, y, rx, ry, INK)
    u = ease((t - resolve) / 0.18)
    if u:
        ellipse(d, x, y, 28 * u, 28 * u, LIME)
    return im


def mark(d, x, y, size, angle, color):
    for i in range(6):
        a = i * pi / 6 + angle
        c, s = cos(a), sin(a)
        d.polygon(
            [
                (x + size * (u * c - v * s), y + size * (u * s + v * c))
                for u, v in [(-1, -0.137), (1, -0.137), (1, 0.137), (-1, 0.137)]
            ],
            color,
        )


def reveal(t):
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    lead = ease((t - 0.18) / 0.637)
    close = ease((t - 1.25) / 0.45)
    land = ease((t - 1.7) / 0.38)
    lock = ease((t - 1.7) / 0.64)
    x = lerp(-125, 1072, lead) - 112 * close
    word = font(213)
    width = word.getlength("Keyform")
    x = lerp(x, CX - width * 0.5 - 108, lock)
    if t < 1.7:
        r = lerp(49, 87, lead) * (1 - 0.66 * close)
        ellipse(d, x, CY, r, r, LIME)
        hole = ease((t - 49 / 60) / 0.16)
        if hole:
            ellipse(d, x, CY, r * 0.52 * hole, r * 0.52 * hole, INK)
    else:
        size = 34 + 62 * land + 14 * sin(pi * land)
        mark(d, x, CY, size, pi / 3 * (1 - lock), LIME)
        # One moving mask, then a small tracking settle at the edge of the mark.
        mask = int(width * lock) + 2
        if mask > 2:
            text = Image.new("RGB", (mask, 340), INK)
            ImageDraw.Draw(text).text(
                (-39 * (1 - lock), 143), "Keyform", font=word, anchor="lm", fill=PAPER
            )
            im.paste(text, (round(x + 132), round(CY - 145)))
    return im


def make_study(out):
    scenes = []
    start = 0
    cues = []
    for name in ["hybrid", "track", "reveal"]:
        source = json.loads((SOUND / f"{name}.json").read_text(encoding="utf-8"))
        sheet = prepare(source, SOUND)
        for c in sheet["cues"]:
            c["id"] = name + "/" + c["id"]
            c["at"] += start
            c["gain_db"] = (
                c.get("gain_db", 0)
                + sheet["mix"].get(c["stem"], 0)
                + (3 if name == "hybrid" else 0)
            )
            cues.append(c)
        if name == "track":
            track = source["tracks"][0]
            points = track["points"]
            path = PchipInterpolator(
                [p[0] for p in points], [p[1:] for p in points], extrapolate=False
            )
        scenes.append((name, round(sheet["seconds"] * FPS)))
        start += sheet["seconds"]
    report = render(dict(seconds=start, fps=FPS, cues=cues), out, SOUND)
    if report["warnings"]:
        print(report["warnings"])
    movie = out / "sound.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(out / "score.wav"),
        "-vf",
        "scale=1280:720:flags=lanczos",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "15",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(movie),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for name, count in scenes:
            for i in range(count):
                t = i / FPS
                if name == "track":
                    image = puck(t, path, track["events"])
                else:
                    image = (panel if name == "hybrid" else reveal)(t)
                pipe.stdin.write(image.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("Movie encode failed")
    stats = inspect_file(movie, out / "score.wav")
    save_json(out / "encoded.json", stats)
    print(movie, stats["alignment"], stats["ebu"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    make_study(cli.parse_args().output)
