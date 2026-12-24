"""Plan normalized layouts, measure real type and repair only unlocked settings."""

from functools import lru_cache
from glyphs import check
from pathlib import Path
from PIL import ImageFont, ImageColor, Image, ImageDraw
import math
import copy
from score import CUES, build_sheet

FONTS = Path(__file__).resolve().parents[1] / "production/fonts"
# paper, ink, accent, typeface, transition duration, type entrance, tracking via native shaping
STYLES = {
    "tidal": ("#071e28", "#fcf0d7", "#fc8e58", "Serif", 0.70, "rise"),
    "signal": ("#ebece6", "#151522", "#3645ec", "Inter", 0.48, "slide"),
    "press": ("#fbe6bc", "#331913", "#a6230e", "Italic", 0.64, "rise"),
    "neon": ("#171327", "#e5ff75", "#bc93fd", "Inter", 0.42, "slide"),
    "gallery": ("#f9f8f2", "#182c26", "#24654d", "Serif", 0.85, "fade"),
}
RATIOS = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (1, 1), "4:5": (4, 5)}
ART = ("shell", "waves", "particles", "rings")
MOVES = ("iris", "push", "sweep", "dissolve", "cut")


@lru_cache(256)
def font(face, size):
    f = ImageFont.truetype(str(FONTS / (face + ".ttf")), size)
    if face == "Inter" and hasattr(f, "get_variation_axes"):
        axes = f.get_variation_axes()
        if axes:
            f.set_variation_by_axes(
                [700 if a["maximum"] >= 700 else a["default"] for a in axes]
            )
    return f


def contrast(c1, c2):
    def lum(c):
        rgb = [x / 255 for x in ImageColor.getrgb(c)]
        return 0.05 + sum(
            a * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
            for a, v in zip((0.2126, 0.7152, 0.0722), rgb)
        )

    a, b = lum(c1), lum(c2)
    return max(a, b) / min(a, b)


def boxes(w, h, reverse):
    if w > h:
        a, b = (0.065, 0.10, 0.465, 0.90), (0.505, 0.10, 0.935, 0.90)
    else:
        a, b = (0.08, 0.085, 0.92, 0.465), (0.08, 0.51, 0.92, 0.915)
    return [
        [round(x * w), round(y * h), round(r * w), round(s * h)]
        for x, y, r, s in ((b, a) if reverse else (a, b))
    ]


def layout(title, face, rect, size):
    x, y, r, b = rect
    x += 5
    r -= 5
    f = font(face, size)
    words = title.split()
    # Dynamic programming minimizes raggedness over all legal word breaks.
    best = {len(words): (0, [])}
    for i in reversed(range(len(words))):
        for j in range(i + 1, len(words) + 1):
            text = " ".join(words[i:j])
            l, t, u, v = f.getbbox(text, anchor="ls")
            if u - l > r - x:
                break
            if j not in best:
                continue
            cost = (r - x - (u - l)) ** 2 + best[j][0]
            if i not in best or cost < best[i][0]:
                best[i] = (cost, [(text, l, t, u, v)] + best[j][1])
    if not best.get(0):
        return
    lines = best[0][1]
    if len(lines) > 5:
        return
    step = max(
        round(1.09 * size), max(v - t for _, l, t, u, v in lines) + round(0.06 * size)
    )
    height = step * (len(lines) - 1) - lines[0][2] + lines[-1][-1]
    if height > b - y:
        return
    top = y + (b - y - height) // 2 - lines[0][2]
    result = []
    for i, (text, l, t, u, v) in enumerate(lines):
        baseline = top + i * step
        if result and baseline + t <= result[-1]["bounds"][3]:
            return
        result.append(
            dict(
                text=text,
                origin=[x - l, baseline],
                bounds=[x, baseline + t, x + u - l, baseline + v],
            )
        )
    # Render isolated lines into padded masks at both output scales. Hinting at
    # half size can push ink outside a box even when advance widths fit.
    for scale in (0.5, 1):
        previous = -1
        for line in result:
            ox, oy = [round(q * scale) for q in line["origin"]]
            mask = Image.new(
                "L", (round((r - x) * scale) + 48, round(size * scale * 2) + 48)
            )
            anchor = round(size * scale * 1.35) + 24
            ImageDraw.Draw(mask).text(
                (ox - round(x * scale) + 24, anchor),
                line["text"],
                255,
                font=font(face, round(size * scale)),
                anchor="ls",
            )
            bounds = mask.getbbox()
            if not bounds:
                return
            l, t, u, v = bounds
            if (
                l < 24
                or u > round(r * scale) - round(x * scale) + 24
                or oy + t - anchor < round(y * scale)
                or oy + v - anchor > round(b * scale)
                or oy + t - anchor <= previous
            ):
                return
            previous = oy + v - anchor
    return result


def require(test, reason):
    if not test:
        raise ValueError(reason)


def plan(source, base):
    require(isinstance(source, dict), "Expected a JSON object")
    doc = copy.deepcopy(source)
    require(
        not set(doc) - {"style", "ratio", "scenes", "sound", "locked", "palette", "mix", "seed"},
        "Unknown project option",
    )
    require(
        doc.get("style") in STYLES and doc.get("ratio") in RATIOS,
        "Choose a listed ratio and style",
    )
    require(
        type(doc.get("sound")) is bool and type(doc.get("locked", False)) is bool,
        "Set sound and locked as booleans",
    )
    require(
        isinstance(doc.get("scenes"), list) and doc["scenes"],
        "Supply at least one scene",
    )
    a, b = RATIOS[doc["ratio"]]
    unit = 272 if (a, b) == (4, 5) else 1080 // min(a, b)
    w, h = a * unit, b * unit
    paper, ink, accent, face, travel, entry = STYLES[doc["style"]]
    require(contrast(paper, ink) >= 4.5, "Insufficient text contrast")
    start = 0
    repairs = []
    notes = []
    for i, s in enumerate(doc["scenes"]):
        tag = f"Shot {i+1}"
        require(
            isinstance(s, dict)
            and not set(s)
            - {
                "title",
                "seconds",
                "art",
                "image",
                "data",
                "transition",
                "cue",
                "effects",
                "reverse",
                "size",
                "layout",
            },
            tag + " unknown shot option",
        )
        title = s.get("title")
        require(
            isinstance(title, str)
            and title.strip()
            and len(title) <= 200
            and title.isprintable(),
            tag + " needs a short printable title",
        )
        require(
            type(s.get("seconds")) in (int, float)
            and math.isfinite(s["seconds"])
            and s["seconds"] > 0,
            tag + " invalid length",
        )
        check(FONTS / (face + ".ttf"), title, tag)
        require(type(s.get("reverse", False)) is bool, tag + " reverse must be boolean")
        require(
            sum(k in s for k in ("art", "image", "data")) == 1,
            tag + " choose one art, data or image",
        )
        if "art" in s:
            require(s["art"] in ART, tag + " unknown artwork")
        if "image" in s:
            require(isinstance(s["image"], str), tag + " invalid image filename")
            path = (base / s["image"]).resolve()
            require(
                path.is_file() and path.is_relative_to(base.resolve()),
                tag + " missing or nonlocal image",
            )
        s.setdefault("transition", "dissolve")
        require(isinstance(s.get("effects", []), list), tag + " effects must be a list")
        s.setdefault("cue", "none" if "effects" in s else "auto")
        require(
            s["transition"] in MOVES and s["cue"] in CUES,
            tag + " unknown transition or cue",
        )
        text, art = boxes(w, h, s.get("reverse"))
        s.setdefault("layout", "split")
        require(s["layout"] in ("split", "cover", "stack"), tag + " invalid layout")
        if s["layout"] == "stack":
            text = [
                round(w * 0.075),
                round(h * 0.07),
                round(w * 0.925),
                round(h * 0.43),
            ]
            art = [round(w * 0.075), round(h * 0.48), round(w * 0.925), round(h * 0.93)]
            if s.get("reverse"):
                text, art = art, text
        if s["layout"] == "cover":
            require("image" in s, tag + " cover needs a photograph")
            art = [0, 0, w, h]
        require(
            s["layout"] == "cover"
            or text[2] <= art[0]
            or art[2] <= text[0]
            or text[3] <= art[1]
            or art[3] <= text[1],
            tag + " regions collide",
        )
        if "data" in s:
            data = s["data"]
            require(
                isinstance(data, dict)
                and 1 <= len(data) <= 5
                and all(type(v) is int and 0 <= v <= 999999 for v in data.values())
                and max(data.values()) > 0,
                tag
                + " requires 1–5 nonnegative integer values with a positive maximum",
            )
            for k, v in data.items():
                check(FONTS / "Inter.ttf", k, tag)
                require(
                    k.strip()
                    and k.isprintable()
                    and font("Inter", 38).getlength(k + "    " + str(v))
                    < art[2] - art[0] - 12,
                    tag + " chart label collision",
                )
        wanted = s.get("size", 170 if face != "Inter" else 138)
        require(
            type(wanted) is int and 54 <= wanted <= 320, tag + " size outside 54–320"
        )
        size = wanted
        while size >= 54:
            lines = layout(title, face, text, size)
            if lines:
                break
            size -= 1
        require(lines, tag + " cannot fit copy at minimum size. Split the shot.")
        if size != wanted:
            repairs.append(f"{tag} size {wanted} to {size}")
        delay = travel if i and s["transition"] != "cut" else 0
        hold = max(0.96, len(title.split()) / 3.3, 0.46 * len(s.get("data", {})))
        minimum = math.ceil((delay + 0.58 + 0.075 * (len(lines) - 1) + hold) * 30) / 30
        seconds = round(max(minimum, s["seconds"]) * 30) / 30
        if abs(seconds - s["seconds"]) > 0.00001:
            repairs.append(f"{tag} time {s['seconds']} to {seconds:.3f}")
        if i and title == doc["scenes"][i - 1]["title"]:
            notes.append(tag + " repeated copy")
        if len(title.split()) == 1 and title.endswith("."):
            notes.append(tag + " check slogan")
        s.update(
            size=size,
            seconds=seconds,
            start=start,
            lines=lines,
            textBox=text,
            artBox=art,
            delay=delay,
        )
        start = round((start + seconds) * 30) / 30
    require(
        not doc.get("locked") or not repairs,
        "Locked brief requires review: " + str(repairs),
    )
    doc.update(width=w, height=h, seconds=start, repairs=repairs, review=notes)
    if doc["sound"]:
        doc["score"] = build_sheet(doc, base)
    return doc
