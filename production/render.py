import base64, contextlib, shutil, subprocess, mimetypes, os
from math import ceil
import cv2 as cv
import numpy as np
from playwright.sync_api import sync_playwright
from studio.inspect_video import sheet
from .contract import ROOT, asset_path, need, save
from .quality import verify, inspect_layout, signature, originality


def uri(path):
    return (
        "data:"
        + (mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        + ";base64,"
        + base64.b64encode(path.read_bytes()).decode()
    )


def chromium():
    return (
        os.environ.get("KEYFORM_BROWSER")
        or shutil.which("chromium")
        or shutil.which("google-chrome")
    )


@contextlib.contextmanager
def browser():
    with sync_playwright() as pw:
        client = pw.chromium.launch(executable_path=chromium())
        try:
            page = client.new_page()
            page.add_script_tag(path=str(ROOT / "stage.js"))
            page.add_script_tag(path=str(ROOT / "fields.js"))
            yield page
        finally:
            client.close()


def prepare(page, p, d, fonts, ratio):
    layers = d["timeline"]["layers"]
    files = {l["src"] for l in layers if "src" in l}
    faces = {l.get("font", "Inter") for l in layers if l["kind"] == "text"}
    return page.evaluate(
        "d=>prepare(d)",
        dict(
            brief=d["brief"],
            timeline=d["timeline"],
            ratio=ratio,
            fonts={k: uri(fonts[k]) for k in faces},
            urls={k: uri(asset_path(p, k)) for k in files},
        ),
    )


def still(page, p, d, fonts, at):
    b = d["brief"]
    at = d["storyboard"]["hero"] if at is None else at
    need(0 <= at < b["seconds"], "Choose a time in seconds inside the film")
    prepare(page, p, d, fonts, 1)
    frame = page.evaluate("args=>frame(args)", [at, b["fps"], False])
    path = p / "still.jpg"
    path.write_bytes(base64.b64decode(frame["image"]))
    return path


def reactive_peaks(timeline):
    # Include the strongest response within each bound layer's life.
    prefixes = [c["react"] + "_" for c in timeline.get("audio", []) if "react" in c]
    peaks = {}
    for layer in timeline["layers"]:
        for binding in layer.get("bind", {}).values():
            name = binding["signal"]
            if not any(
                name == prefix + band
                for prefix in prefixes
                for band in ("bass", "body", "air", "level")
            ):
                continue
            keys = timeline["signals"][name]
            peak = max(
                (k for k in keys if layer["start"] <= k[0] < layer["end"]),
                key=lambda k: k[1],
                default=None,
            )
            if peak and peak[1] > 0:
                peaks[layer["id"] + "." + name] = peak[0]
    return peaks


def board(page, p, d, fonts):
    b, s = d["brief"], d["storyboard"]
    prepare(page, p, d, fonts, min(1, 640 / b["width"]))
    last = b["seconds"] - 1 / b["fps"]
    times = {
        0,
        *(last * i / 8 for i in range(1, 8)),
        s["hero"],
        *reactive_peaks(d["timeline"]).values(),
        last,
        *d["timeline"].get("events", {}).values(),
    }
    for beat in s["beats"]:
        for delta in [-4, -1, 0, 1, 4]:
            times.add(beat["at"] + delta / b["fps"])
    times = {max(0, min(last, t)) for t in times}
    checks = sorted(times | {i / 8 for i in range(ceil(b["seconds"] * 8))})
    stills = []
    frames = []
    for t in checks:
        frame = page.evaluate("args=>frame(args)", [t, b["fps"], t not in times])
        frames.append((t, frame))
        if t in times:
            im = cv.imdecode(
                np.frombuffer(base64.b64decode(frame["image"]), dtype=np.uint8), 1
            )
            cv.putText(
                im,
                f"{t:.3f}s",
                (6, 20),
                cv.FONT_HERSHEY_SIMPLEX,
                0.5,
                (100, 160, 255),
                1,
                cv.LINE_AA,
            )
            stills.append(im[:, :, ::-1])
    sheet(stills, p / "board.jpg", min(3, len(stills)))
    save(
        p / "layout.json",
        [dict(at=t, boxes=f["boxes"], camera=f["cam"]) for t, f in frames],
    )
    return inspect_layout(d, frames)


def mux(p, d, master, fps):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "image2pipe",
        "-framerate",
        str(fps),
        "-c:v",
        "mjpeg",
        "-i",
        "pipe:0",
    ]
    cues = d["timeline"].get("audio", [])
    filters = []
    for i, cue in enumerate(cues, 1):
        cmd += ["-i", str(asset_path(p, cue["src"]))]
        filters.append(
            f"[{i}:a]aresample=48000,volume={cue.get('gain',-6)}dB,adelay={round(cue['at']*1000)}:all=1[a{i}]"
        )
    if cues:
        mix = "".join(f"[a{i+1}]" for i in range(len(cues)))
        filters.append(
            mix
            + f"amix=inputs={len(cues)}:normalize=0,apad,atrim=duration={d['brief']['seconds']}[mix]"
        )
        cmd += [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "0:v",
            "-map",
            "[mix]",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
        ]
    return cmd + [
        "-vf",
        "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15" if master else "19",
        "-movflags",
        "+faststart",
    ]


def export(page, p, d, fonts, master):
    b = d["brief"]
    fps = b["fps"] if master else min(30, b["fps"])
    size = prepare(page, p, d, fonts, 1 if master else 0.5)
    n = max(1, round(b["seconds"] * fps))
    path = p / ("master.mp4" if master else "preview.mp4")
    tmp = path.with_suffix(".pending.mp4")
    indices = [int(f * n) for f in np.linspace(0.05, 0.95, 12)]
    prints = []
    geometry = []
    with subprocess.Popen(
        mux(p, d, master, fps) + [str(tmp)], stdin=subprocess.PIPE
    ) as proc:
        for i in range(n):
            data = page.evaluate("a=>frame(a)", [i / fps, fps, False])
            raw = base64.b64decode(data["image"])
            proc.stdin.write(raw)
            geometry.append((i / fps, dict(boxes=data["boxes"])))
            if i in indices:
                prints.append(signature(cv.imdecode(np.frombuffer(raw, np.uint8), 1)))
    need(proc.returncode == 0, "FFmpeg failed. Inspect stream and asset diagnostics.")
    report = verify(tmp, size, fps, n, b["sound"])
    errors, notes, _ = inspect_layout(d, geometry)
    need(not errors, " | ".join(errors[:5]))
    report["geometry_warnings"] = notes
    originality(d, prints)
    tmp.replace(path)
    return report
