"""Build a contact sheet, preview or master from a local brief."""

import argparse, json, subprocess
from pathlib import Path
from compose import plan
from motion import Film
from score import synth
from inspect_video import analyze, probe, sheet


def export(doc, base, out, master):
    scale, fps = (1, 60) if master else (0.5, 30)
    film = Film(doc, base, scale)
    count = round(doc["seconds"] * fps)
    path = out / ("master.mp4" if master else "preview.mp4")
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{film.w}x{film.h}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if doc["sound"]:
        synth(doc, out / "score.wav")
        cmd += ["-i", str(out / "score.wav"), "-c:a", "aac", "-b:a", "224k"]
    cmd += [
        "-vcodec",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for i in range(count):
            pipe.stdin.write(film.frame(i / fps, fps, master).tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("Encode failed")
    streams = probe(path)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if (
        (
            video["width"],
            video["height"],
            int(video["nb_frames"]),
            video["avg_frame_rate"],
            video["pix_fmt"],
        )
        != (film.w, film.h, count, f"{fps}/1", "yuv420p")
        or bool(audio) != doc["sound"]
        or (audio and abs(float(audio["duration"]) - doc["seconds"]) > 0.05)
    ):
        raise RuntimeError("Unexpected streams")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
        check=True,
    )
    review = analyze(path, out / path.stem, rate=fps)
    if review["frames_read"] != count:
        raise RuntimeError("Missing decoded frames")
    print(path, count, "frames. Review large changes at", review["cut_candidates"])
    print("Review low-motion holds", review["quiet_spans"])
    if audio:
        meter = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-i",
                str(path),
                "-vn",
                "-af",
                "ebur128=peak=true:framelog=verbose",
                "-f",
                "null",
                "-",
            ],
            stderr=subprocess.PIPE,
            check=True,
            text=True,
        )
        (out / path.stem / "levels.txt").write_text(meter.stderr.split("Summary:")[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["plan", "preview", "render", "inspect"])
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.input.parent
    out = args.output
    if args.mode == "inspect":
        report = analyze(args.input, out)
        print("Candidate changes", report["cut_candidates"])
        print("Review low-motion holds", report["quiet_spans"])
        return
    doc = plan(json.loads(args.input.read_text()), base)
    out.mkdir(parents=True, exist_ok=True)
    (out / "plan.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False))
    print("Adjustments:", doc["repairs"], "Review:", doc["review"])
    film = Film(doc, base, 1)
    times = [s["start"] + s["seconds"] - 0.25 for s in doc["scenes"]]
    sheet([film.at(t) for t in times], out / "board.jpg", min(2, len(times)))
    for i, s in enumerate(doc["scenes"][1:], 1):
        times = [
            s["start"] + max(s["delay"], 0.1) * p
            for p in [-0.05, 0.25, 0.5, 0.75, 1, 1.25]
        ]
        sheet([film.at(t) for t in times], out / f"join-{i}.jpg")
    if args.mode != "plan":
        export(doc, base, out, args.mode == "render")


if __name__ == "__main__":
    main()
