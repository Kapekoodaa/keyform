"""Objective failures and advisory diagnostics are deliberately separate."""

import re, json, math, subprocess, base64
import numpy as np
import cv2 as cv
from studio.inspect_video import probe
from .contract import ROOT, need


def signature(frame):
    gray = cv.cvtColor(cv.resize(frame, (48, 27)), cv.COLOR_BGR2GRAY)
    return np.packbits(gray[:, 1:] > gray[:, :-1]).tobytes().hex()


def fingerprints(path):
    cap = cv.VideoCapture(str(path))
    out = []
    for f in np.linspace(0.05, 0.95, 12):
        cap.set(cv.CAP_PROP_POS_FRAMES, int(cap.get(cv.CAP_PROP_FRAME_COUNT) * f))
        ok, im = cap.read()
        if ok:
            out.append(signature(im))
    cap.release()
    return out


def originality(d, prints=None):
    text = json.dumps(d["storyboard"], ensure_ascii=False).lower()
    layers = d["timeline"]["layers"]
    alltext = json.dumps(layers, ensure_ascii=False).lower()
    flags = []
    for name, groups in {
        "Tide": [
            r"ocean|sea of light",
            r"music|audio.reactiv",
            r"bass|slider",
            r"orbit|planet",
        ],
        "Bounce": [
            "letter|glyph",
            "ball|sphere|bounce",
            "curve|graph",
            "grid|studies",
            "frame count|counter",
        ],
        "Forma": [
            "prompt|type request",
            "code|terminal",
            "site|website",
            "revision|second prompt",
            "night|sunset",
        ],
        "Focus": [
            "zoom|push in",
            "press|click",
            "poster|palette",
            "pull back|pullback",
        ],
    }.items():
        matches = [re.search(pattern, text) for pattern in groups]
        if all(matches) and sorted(m.start() for m in matches) == [
            m.start() for m in matches
        ]:
            flags.append(
                f"{name} beat order resembles a study. Verify the product-specific action and framing."
            )
    need(
        not re.search(
            r"demo-before\.png|dunes0\.png|three nights of sound in the desert|made in forma|six studies of motion",
            alltext,
        ),
        "Sample content found. Supply project-specific assets and copy.",
    )
    for layer in layers:
        if layer.get("kind") == "field":
            if layer.get("glow") and layer.get("bloom"):
                flags.append(
                    f"{layer['id']}: overlapping light effects. Check the brightest frame for lost detail."
                )
            if (
                layer.get("form") != "dust"
                and layer.get("count", 52) > 100
                and isinstance(layer.get("stroke"), (float, int))
                and layer["stroke"] > 3
            ):
                flags.append(
                    f"{layer['id']}: dense strands. Inspect motion at phone size for solid patches or flicker."
                )
    if prints:
        for name, ref in json.loads((ROOT / "fingerprints.json").read_text()).items():
            matches = sum(
                (int(a, 16) ^ int(b, 16)).bit_count() < 100
                for a, b in zip(prints, ref)
                if int(b, 16).bit_count() > 55
            )
            need(
                matches < 8,
                f"{name}: {matches}/12 matching compositions at matching times. Redesign the sequence.",
            )
    return flags


def luminance(rgb):
    x = np.array(rgb) / 255
    return np.dot(
        np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4),
        [0.2126, 0.7152, 0.0722],
    )


def inspect_layout(d, frames):
    b = d["brief"]
    w, h = b["width"], b["height"]
    layers = {l["id"]: l for l in d["timeline"]["layers"]}
    warnings = {}
    errors = {}
    fixes = {}
    visible = {}

    def note(store, k, msg):
        store.setdefault(k, f"{t:.3f}s {msg}")

    prev = {}
    last_cam = None
    for t, frame in frames:
        if "cam" in frame:
            cam = frame["cam"]
            if (
                last_cam
                and max(
                    abs(cam["x"] - last_cam["x"]) / w,
                    abs(cam["y"] - last_cam["y"]) / h,
                    abs(cam["zoom"] - last_cam["zoom"]),
                )
                > 0.45
            ):
                note(
                    warnings, "camera", "Abrupt camera change. Confirm deliberate cut."
                )
            last_cam = cam
        texts = []
        image = (
            cv.imdecode(
                np.frombuffer(base64.b64decode(frame["image"]), dtype=np.uint8), 1
            )
            if "image" in frame
            else None
        )
        now = {}
        for box in frame["boxes"]:
            id = box["id"]
            l = layers[id]
            x, y, r, u = box["rect"]
            if l.get("role") == "decoration" or box["opacity"] < 0.65:
                continue
            now[id] = np.array([(x + r) / 2 / w, (y + u) / 2 / h])
            if id in prev and np.linalg.norm(now[id] - prev[id]) > 0.35:
                note(
                    warnings,
                    id + "jump",
                    id + " rapid displacement, inspect continuity",
                )
            if l["kind"] != "text" and l.get("role") not in (
                "control",
                "hero",
                "result",
            ):
                continue
            if not l.get("intentionalCrop") and (
                x < -0.5 or y < -0.5 or r > w + 0.5 or u > h + 0.5
            ):
                note(
                    errors,
                    id + "crop",
                    id + " outside frame. Reposition or mark intentionalCrop",
                )
                if (
                    l["kind"] == "text"
                    and not l.get("locked")
                    and not any(k in l for k in ("parent", "rotate", "align"))
                    and isinstance(l.get("size", 80), (int, float))
                ):
                    cx, cy = (x + r) / 2, (y + u) / 2
                    f = min(
                        2 * min(cx, w - cx) / max(1, r - x),
                        2 * min(cy, h - cy) / max(1, u - y),
                    )
                    if 0.2 < f < 1:
                        fixes[id] = min(fixes.get(id, 1), f * 0.94)
            elif min(x / w, y / h, 1 - r / w, 1 - u / h) < 0.025 and not l.get(
                "intentionalCrop"
            ):
                note(warnings, id + "safe", id + " near edge")
            if l["kind"] != "text":
                continue
            visible.setdefault((id, box["text"]), []).append(t)
            if (u - y) * 390 / w < 10:
                note(warnings, id + "small", id + " below 10px ink at phone width")
            for other, (a, g, j, k) in texts:
                overlap = max(0, min(r, j) - max(x, a)) * max(0, min(u, k) - max(y, g))
                if overlap > 0.1 * min((r - x) * (u - y), (j - a) * (k - g)):
                    note(warnings, id + other, f"{id} overlaps {other}")
            texts.append((id, box["rect"]))
            if image is not None and 0 <= x < r <= w and 0 <= y < u <= h:
                patch = image[
                    int(y / h * len(image)) : math.ceil(u / h * len(image)),
                    int(x / w * image.shape[1]) : math.ceil(r / w * image.shape[1]),
                ]
                paper = luminance(np.median(patch, axis=(0, 1))[::-1])
                ink = luminance(bytes_to_rgb(box["fill"]))
                if (max(paper, ink) + 0.05) / (min(paper, ink) + 0.05) < 3:
                    note(warnings, id + "contrast", id + " check local contrast")
        moved = sum(
            np.linalg.norm(now[k] - prev[k]) > 0.03 for k in now.keys() & prev.keys()
        )
        if moved > 5:
            note(
                warnings,
                "crowd",
                "Multiple independently moving subjects. Check hierarchy.",
            )
        prev = now
    for (id, txt), times in visible.items():
        if "text" not in layers[id].get("bind", {}) and max(times) - min(times) < min(
            4, 0.25 + len(txt) / 22
        ):
            warnings[id + "read"] = f"{min(times):.2f}s {id} short reading window"
    return list(errors.values()), list(warnings.values()), fixes


def bytes_to_rgb(fill):
    return list(bytes.fromhex(fill[1:7]))


def verify(path, size, fps, n, audio):
    streams = probe(path)["streams"]
    v = next(x for x in streams if x["codec_type"] == "video")
    a = [x for x in streams if x["codec_type"] == "audio"]
    need(
        bool(a) == audio
        and [v["width"], v["height"]] == size
        and v["codec_name"] == "h264"
        and v["pix_fmt"] == "yuv420p"
        and v.get("color_space") == "bt709",
        "Check output streams, geometry and BT.709 encoding",
    )
    cap = cv.VideoCapture(str(path))
    i = 0
    prev = None
    still = 0
    warnings = []
    flat = 0
    need(abs(cap.get(cv.CAP_PROP_FPS) - fps) < 0.01, "Unexpected frame rate")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv.cvtColor(cv.resize(frame, (128, 72)), cv.COLOR_BGR2GRAY)
        if gray.std() < 1:
            flat += 1
            if flat == 1:
                warnings.append(f"{i/fps:.3f}s uniform frame")
        else:
            flat = 0
        if prev is not None:
            diff = cv.absdiff(gray, prev).mean()
            still = still + 1 if diff < 0.3 else 0
            if still == fps * 2:
                warnings.append(f"{i/fps:.3f}s 2s low motion")
            if diff > 95:
                warnings.append(f"{i/fps:.3f}s flash or hard cut")
        i += 1
        prev = gray
    cap.release()
    need(i == n and flat < n, "Incomplete or blank video")
    if audio:
        need(abs(float(a[0]["duration"]) - n / fps) < 0.08, "Audio length mismatch")
        samples = np.frombuffer(
            subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-"]
            ),
            dtype="<f4",
        )
        peak = float(np.max(np.abs(samples)))
        need(
            0 < peak < 1,
            "Silent or clipped track. Check cue placement and reduce gain.",
        )
    return dict(frames=i, fps=fps, size=size, audio=audio, warnings=warnings[:30])
