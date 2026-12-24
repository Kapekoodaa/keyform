import argparse, sys, subprocess, shutil, json, hashlib, zipfile
from pathlib import Path
import numpy as np
from studio.inspect_video import analyze, probe
from .contract import ROOT, blank, save, read, resolve, docs, need, asset_path
from .quality import originality, verify
from .render import browser, board, export, still, reactive_peaks


def digest(p):
    h = hashlib.sha256()
    for f in [
        *(p / (k + ".json") for k in docs),
        *(
            asset_path(p, a)
            for a in sorted(
                json.loads((p / "brief.json").read_text()).get("assets", [])
            )
        ),
    ]:
        h.update(str(f.relative_to(p)).encode())
        h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def analyze_reference(src, out):
    r = analyze(src, out, rate=10)
    samples = r.pop("samples")
    cuts = [0]
    for v in r["cut_candidates"]:
        if v - cuts[-1] > 0.22:
            cuts.append(v)
    cuts.append(r["frames_read"] / r["fps"])
    r["estimated_shot_lengths"] = np.diff(cuts).round(3).tolist()
    r["fastest"] = sorted(samples, key=lambda x: -x.get("delta", 0))[:6]
    r["density_range"] = np.percentile(
        [x.get("edge_density", 0) for x in samples], [10, 90]
    ).tolist()
    if any(s["codec_type"] == "audio" for s in probe(src)["streams"]):
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(src),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "8000",
                "-f",
                "f32le",
                "-",
            ]
        )
        a = np.frombuffer(raw, "<f4")
        if len(a) >= 800:
            env = np.abs(a[: len(a) // 400 * 400].reshape(-1, 400)).mean(axis=1)
            r["audio_rises_seconds"] = [
                round((int(i) + 1) * 0.05, 3) for i in np.argsort(-np.diff(env))[:10]
            ]
    r["observe_in_original"] = [
        "Type hierarchy and readable holds",
        "Material, lighting, depth and palette",
        "Follow one transition and its anchor",
        "Compare audio rises with visual contact",
        "Describe the principle in new words and discard the source story",
    ]
    save(out / "reference.json", r)
    print(out / "reference.json")


def package(p, b, report):
    need(
        "master" in report and digest(p) == report["inputs"],
        "Render current inputs first",
    )
    need(
        hashlib.sha256((p / "master.mp4").read_bytes()).hexdigest()
        == report["master_hash"],
        "Master has changed. Render again.",
    )
    with zipfile.ZipFile(p / "delivery.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in [
            *(k + ".json" for k in docs),
            "review.json",
            "layout.json",
            "board.jpg",
            "master.mp4",
            *("assets/" + a for a in b.get("assets", [])),
        ]:
            z.write(p / f, "project/" + f)
        for f in [
            ROOT.parent / "keyform",
            *ROOT.glob("*.py"),
            *ROOT.glob("*.js"),
            *ROOT.glob("*.md"),
            ROOT / "requirements.txt",
            ROOT / "fingerprints.json",
            *(ROOT / "fonts").iterdir(),
            ROOT.parent / "studio/glyphs.py",
            ROOT.parent / "studio/inspect_video.py",
        ]:
            z.write(f, f.relative_to(ROOT.parent))
    print(p / "delivery.zip")


def run(cmd, p, at=None):
    d = read(p)
    fonts, warnings = resolve(p, d)
    warnings += originality(d)
    b = d["brief"]
    report = dict(
        inputs=digest(p),
        reactive_peaks=reactive_peaks(d["timeline"]),
        warnings=warnings,
        corrections=[],
        errors=[],
        unverified=[
            "creative quality",
            "product truth",
            "human playback and listening",
        ],
    )
    path = p / "review.json"
    if cmd == "still":
        with browser() as page:
            print(still(page, p, d, fonts, at))
        return
    if cmd == "validate":
        print("Valid.", *warnings)
        return
    if cmd in ("package", "review"):
        need(path.is_file(), "Run board, preview or render first")
        r = json.loads(path.read_text())
        need(r["inputs"] == report["inputs"], "Inputs changed. Regenerate review.")
        if cmd == "package":
            return package(p, b, r)
        if "master" in r:
            need(
                hashlib.sha256((p / "master.mp4").read_bytes()).hexdigest()
                == r["master_hash"],
                "Changed master",
            )
            r["recheck"] = verify(
                p / "master.mp4",
                [b["width"], b["height"]],
                b["fps"],
                round(b["seconds"] * b["fps"]),
                b["sound"],
            )
        print(json.dumps(r, indent=2))
        need(not r["errors"], "Fix listed errors")
        return
    with browser() as page:
        for attempt in range(4):
            errors, notes, fixes = board(page, p, d, fonts)
            report.update(errors=errors, warnings=warnings + notes)
            save(path, report)
            if (
                not errors
                or cmd == "board"
                or attempt == 3
                or b.get("locked")
                or not fixes
            ):
                break
            for l in d["timeline"]["layers"]:
                if l["id"] in fixes:
                    new = max(1, round(l.get("size", 80) * fixes[l["id"]], 2))
                    report["corrections"].append(dict(id=l["id"], size=new))
                    l["size"] = new
        need(not errors, " | ".join(errors[:5]))
        if cmd in ("preview", "render"):
            for name in (["preview", "master"] if cmd == "render" else ["preview"]):
                try:
                    report[name] = export(page, p, d, fonts, name == "master")
                except Exception as error:
                    report["errors"].append(f"{name}: {error}")
                    save(path, report)
                    raise
                if name == "master":
                    report["master_hash"] = hashlib.sha256(
                        (p / "master.mp4").read_bytes()
                    ).hexdigest()
                save(path, report)
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="cmd", required=True)
    commands = (
        "new validate still board preview review render repair package analyze legacy"
    )
    for name in commands.split():
        sub = subs.add_parser(name)
        if name == "legacy":
            sub.add_argument("study", choices=["bounce", "focus", "forma"])
        sub.add_argument("path", type=Path)
        if name == "still":
            sub.add_argument(
                "--at", type=float, help="Seconds. Defaults to storyboard hero."
            )
        if name == "analyze":
            sub.add_argument("out", nargs="?", type=Path)
    subs.add_parser("doctor")
    subs.add_parser("schema").add_argument("document", nargs="?", choices=list(docs))
    a = parser.parse_args()
    try:
        if a.cmd == "schema":
            print(json.dumps(docs[a.document] if a.document else docs, indent=2))
            return
        if a.cmd == "doctor":
            for tool in ["ffmpeg", "ffprobe"]:
                need(shutil.which(tool), f"Install {tool}")
            need(
                b"libx264"
                in subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"]),
                "Install libx264",
            )
            with browser() as page:
                print(
                    "Ready",
                    page.evaluate("navigator.userAgent"),
                    "Blender:",
                    shutil.which("blender"),
                )
            return
        p = a.path.resolve()
        if a.cmd in ("new", "legacy"):
            need(
                not p.is_relative_to(ROOT.parent),
                "Choose a project outside the installation",
            )
        if a.cmd == "new":
            p.mkdir(parents=True, exist_ok=False)
            (p / "assets").mkdir()
            for k, v in blank.items():
                save(p / (k + ".json"), v)
            print(p, "Fill the four project files. See production/README.md")
        elif a.cmd == "legacy":
            base = ROOT.parent / "scripts"
            if not (base / "start-motion.py").is_file():
                base = ROOT.parent.parent / "keyform-learning" / "scripts"
            need(
                (base / "start-motion.py").is_file(),
                "Use legacy from the full checkout or extract keyform-learning beside keyform",
            )
            args = (
                ["node", str(base / "start-forma.cjs")]
                if a.study == "forma"
                else [sys.executable, str(base / "start-motion.py"), a.study]
            )
            subprocess.run(args + [str(p)], check=True)
        elif a.cmd == "analyze":
            analyze_reference(p, a.out or p.with_suffix(".analysis"))
        else:
            run(a.cmd, p, getattr(a, "at", None))
    except Exception as e:
        parser.exit(1, f"{a.cmd}: {e}\n")
