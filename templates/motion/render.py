"""Run inside the editable copy created by start-motion.py."""

from math import pi, sin

from pathlib import Path
import argparse, sys, json, re, subprocess as sp
import cv2
import numpy as np
from motion import CONTACTS, PRESS

cv2.setNumThreads(1)


def validate(b):
    scene = b.get("scene")
    if scene not in ("bounce", "focus"):
        raise ValueError("Choose bounce or focus")
    if type(b.get("sound")) is not bool:
        raise ValueError("sound must be true or false")
    fields = {"scene", "sound"}
    if scene == "bounce":
        fields.update(["opening", "brand", "accent"])
        if (
            not re.fullmatch("[A-Z]{3,8}", b.get("opening", ""))
            or "O" not in b["opening"]
        ):
            raise ValueError("Use 3–8 uppercase Latin letters with an O for the morph")
        if not re.fullmatch("[A-Za-z0-9]{2,11}", b.get("brand", "")):
            raise ValueError("Use 2–11 Latin letters or digits for the end mark")
        code = b.get("accent", "")
        if (
            not re.fullmatch("[0-9a-fA-F]{6}", code)
            or max(bytes.fromhex(code)) - min(bytes.fromhex(code)) < 65
        ):
            raise ValueError("Choose a saturated six-digit hex accent without #")
    else:
        fields.update(["before", "after", "target", "result"])
        for k in ("before", "after"):
            if not isinstance(b.get(k), str) or not b[k]:
                raise ValueError("Provide both capture paths")
        for k in ("target", "result"):
            rect = b.get(k)
            if (
                not isinstance(rect, list)
                or len(rect) != 4
                or any(type(v) != int for v in rect)
            ):
                raise ValueError(f"{k} needs integer [x,y,width,height]")
        x, y, w, h = b["target"]
        a, d, u, v = b["result"]
        if x < a + u and a < x + w and y < d + v and d < y + h:
            raise ValueError("Choose separate control and result rectangles")
    if set(b) != fields:
        raise ValueError(f"Check brief fields {set(b)^fields}")


def scene(b):
    if b["scene"] == "bounce":
        import bench

        return (
            bench.frame,
            14,
            [
                0.95,
                1.76,
                2.55,
                3.54,
                4.27,
                5.04,
                6.21,
                6.7,
                7.88,
                8.65,
                9.42,
                10.22,
                11.02,
                11.93,
                13.3,
            ],
            [2.24, CONTACTS[0], 5.04, 6.21, 7.35, 10.62, 12.5],
        )
    from focus import Focus

    if b["before"] == "demo-before.png" and b["after"] == "demo-after.png":
        from demo import build

        for i, k in enumerate(["before", "after"]):
            if not Path(b[k]).exists():
                build(i)
    shot = Focus(b)
    print(f"Result area changed by {shot.fraction:.1%}")
    return (
        shot.frame,
        6,
        [0, 0.86, 1.85, PRESS, 2.5, 3.12, 3.89, 4.3, 5.9],
        [PRESS, 2.48, 3.52, 4.15],
    )


def sheet(path, images, cols=3):
    grid = np.vstack(
        [np.hstack(images[i : i + cols]) for i in range(0, len(images), cols)]
    )
    if not cv2.imwrite(str(path), grid):
        raise OSError(path)


def score(b, root):
    if not b["sound"]:
        return None
    if not root or not (root / "scripts/sfx.py").exists():
        raise ValueError(
            "For sound, pass --keyform /path/to/keyform or set sound to false for silence"
        )
    if b["scene"] == "bounce":
        sp.run([sys.executable, "music.py", str(root)], check=True)
        return "master.wav"
    import focus

    Path("cues.json").write_text(json.dumps(focus.cues(), indent=2))
    sp.run(
        [sys.executable, str(root / "scripts/sfx.py"), "render", "cues.json", "foley"],
        check=True,
    )
    return "foley/score.wav"


def shutter(t):
    for l, r in [
        (0, 0.75),
        (1.22, 2.24),
        (2.42, 3.54),
        (3.68, 4.14),
        (5.16, 6.12),
        (6.34, 6.66),
        (6.87, 7.26),
        (7.44, 7.85),
        (8.03, 8.52),
        (8.72, 9.34),
        (9.53, 10.06),
        (10.36, 11.31),
        (12.24, 12.77),
    ]:
        if l < t < r:
            return 0.004 * sin(pi * (t - l) / (r - l)) ** 0.35
    return 0


def verify(path, w, fps, n, times, sound, meter=None):
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if bool(audio) != sound or (
        sound and abs(float(audio[0]["duration"]) - n / fps) > 0.04
    ):
        raise ValueError("Unexpected audio or duration")
    if (v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"]) != (
        w,
        w * 9 // 16,
        str(fps) + "/1",
        "yuv420p",
    ):
        raise ValueError("Incorrect video format")
    cap = cv2.VideoCapture(str(path))
    samples = {round(t * fps) for t in times}
    pictures = []
    i = 0
    shifts = []
    proof = {}
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if meter and (
            i == 0 or (i / fps >= 4 and i % max(1, fps // 10) == 0) or i == n - 1
        ):
            proof[round(i / fps, 3)] = meter(i / fps, img)
        if i in samples:
            pictures.append(cv2.resize(img, (480, 270), interpolation=cv2.INTER_AREA))
        small = cv2.resize(img, (256, 144), interpolation=cv2.INTER_AREA)
        if i:
            shifts.append(float(cv2.absdiff(small, last).mean()))
        last = small
        i += 1
    cap.release()
    if i != n:
        raise ValueError(f"Decoded {i} frames. Expected {n}")
    sheet(path.with_suffix(".jpg"), pictures)
    report = dict(
        result_progress=proof,
        decoded_frames=i,
        fps=fps,
        fastest_changes_seconds=[
            round((int(j) + 1) / fps, 3) for j in np.argsort(shifts)[-5:][::-1]
        ],
        audio=sound,
    )
    path.with_suffix(".json").write_text(json.dumps(report, indent=2))
    print(report)
    if proof and (
        abs(proof[0]) > 0.2
        or any(value < 0.8 for time, value in proof.items() if time >= 4)
    ):
        raise ValueError(
            "Result missing or reset. Inspect result_progress in the report and the decoded sheet."
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("board", "preview", "master"))
    parser.add_argument("--keyform", type=Path)
    args = parser.parse_args()
    b = json.loads(Path("brief.json").read_text(encoding="utf-8-sig"))
    validate(b)
    frame, seconds, times, joins = scene(b)
    if b["scene"] == "bounce":
        import bench

        bench.rate = 30 if args.mode == "preview" else 60
    out = Path("out")
    out.mkdir(exist_ok=True)
    sheet(out / "board.jpg", [frame(t, 480) for t in times])
    sheet(
        out / "joins.jpg",
        [frame(t + offset / 60, 416) for t in joins for offset in (-4, -1, 0, 1, 4)],
        5,
    )
    (out / "times.json").write_text(
        json.dumps(
            dict(board=times, joins=joins, offsets_frames_at_60=[-4, -1, 0, 1, 4]),
            indent=2,
        )
    )
    if args.mode == "board":
        return
    sound = score(b, args.keyform)
    master = args.mode == "master"
    w, fps = (1920, 60) if master else (960, 30)
    path = out / (args.mode + ".mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{w}x{w*9//16}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if sound:
        cmd += ["-i", sound, "-c:a", "aac", "-b:a", "256k"]
    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-threads",
        "3",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(path),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for i in range(fps * seconds):
            t = i / fps
            dt = shutter(t) if master and b["scene"] == "bounce" else 0
            img = frame(t - dt, w)
            if dt:
                cv2.addWeighted(img, 0.5, frame(t + dt, w), 0.5, 0, dst=img)
            proc.stdin.write(img)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg failed")
    meter = None
    if b["scene"] == "focus":
        from focus import progress_meter

        meter = progress_meter(b)
    verify(path, w, fps, fps * seconds, times, bool(sound), meter)


if __name__ == "__main__":
    main()
