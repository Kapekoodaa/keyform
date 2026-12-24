"""Local footage diagnostics. Estimates global image motion, not physical camera poses."""

import json, subprocess
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps


def probe(path):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def sheet(frames, path, columns=3):
    width = 360
    height = round(width * frames[0].shape[0] / frames[0].shape[1])
    out = Image.new(
        "RGB", (width * columns, height * ((len(frames) + columns - 1) // columns))
    )
    for i, frame in enumerate(frames):
        out.paste(
            ImageOps.fit(Image.fromarray(frame), (width, height)),
            ((i % columns) * width, (i // columns) * height),
        )
    out.save(path, quality=94)


def find_holds(points, minimum=2.5, spacing=0.5):
    """Report low visual activity, including holds with small moving controls."""
    holds = []
    start = end = None
    for t, area in [*points, (None, 1)]:
        if area < 0.035:
            if start is None:
                start = t
            end = t
        elif start is not None:
            if end - start + spacing >= minimum:
                holds.append([round(max(0, start - spacing), 3), round(end, 3)])
            start = None
    return holds


def analyze(path, out, rate=6):
    info = probe(path)
    stream = next(s for s in info["streams"] if s["codec_type"] == "video")
    cap = cv.VideoCapture(str(path))
    fps = cap.get(cv.CAP_PROP_FPS)
    if not fps or not cap.isOpened():
        raise ValueError("Cannot decode video")
    prev = None
    samples = []
    stills = []
    n = 0
    step = max(1, round(fps / rate))
    interval = max(1, round(cap.get(cv.CAP_PROP_FRAME_COUNT) / step / 12))
    # Compare on a half-second clock, independent of export cadence.
    anchor = None
    changes = []
    stride = max(1, round(0.5 * fps / step))
    while cap.grab():
        n += 1
        if (n - 1) % step:
            continue
        ok, src = cap.retrieve()
        if not ok:
            raise ValueError("Frame decode failed")
        h, w = src.shape[:2]
        frame = cv.resize(src, (320, round(320 * h / w)), interpolation=cv.INTER_AREA)
        if len(samples) % interval == 0 and len(stills) < 12:
            stills.append(frame[:, :, ::-1])
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        edges = cv.Canny(gray, 50, 130)
        m = cv.moments(edges)
        row = {
            "seconds": round((n - 1) / fps, 4),
            "brightness": round(float(gray.mean()), 2),
            "edge_density": round(float(np.mean(edges > 0)), 4),
            "edge_center": (
                [
                    round(m[k] / m["m00"] / d, 3)
                    for k, d in [("m10", 320), ("m01", len(gray))]
                ]
                if m["m00"]
                else None
            ),
        }
        if prev is not None:
            delta = float(cv.absdiff(prev, gray).mean())
            row.update(delta=round(delta, 3), possible_cut=delta > 38)
            corners = cv.goodFeaturesToTrack(prev, 100, 0.015, 6)
            if corners is not None and len(corners) >= 8:
                pos, valid, _ = cv.calcOpticalFlowPyrLK(prev, gray, corners, None)
                keep = valid.ravel() > 0
                if keep.sum() >= 8:
                    mat, inliers = cv.estimateAffinePartial2D(corners[keep], pos[keep])
                    if mat is not None and inliers.sum() >= 8 and inliers.mean() > 0.55:
                        center = np.array([160, len(gray) / 2])
                        row["flow"] = {
                            "shift_320px": (mat @ np.r_[center, 1] - center)
                            .round(2)
                            .tolist(),
                            "scale": round(float(np.linalg.norm(mat[0, :2])), 4),
                            "degrees": round(
                                float(np.degrees(np.arctan2(mat[1, 0], mat[0, 0]))), 2
                            ),
                        }
        if len(samples) % stride == 0:
            if anchor is not None:
                area = float(np.mean(cv.absdiff(anchor, gray) > 12))
                row["changed_fraction"] = round(area, 5)
                changes.append((row["seconds"], area))
            anchor = gray
        samples.append(row)
        prev = gray
    cap.release()
    if not samples:
        raise ValueError("No video samples")
    out.mkdir(parents=True, exist_ok=True)
    sheet(stills, out / "samples.jpg", min(3, len(stills)))
    report = dict(
        width=stream["width"],
        height=stream["height"],
        fps=fps,
        frames_read=n,
        cut_candidates=[r["seconds"] for r in samples if r.get("possible_cut")],
        quiet_spans=find_holds(changes, 2.5, stride * step / fps),
        samples=samples,
    )
    (out / "motion.json").write_text(json.dumps(report, indent=2))
    return report
