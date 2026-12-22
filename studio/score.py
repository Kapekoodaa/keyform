"""Map Studio poses to sound events after timing repairs."""

import sys
from pathlib import Path

from timing import bar_window, boundary, ease, text_window

# The installed skill may be invoked by absolute path from a client project.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sound import RECIPES, prepare, render  # noqa: E402
from sound.motion import PALETTES, number  # noqa: E402
from sound.review import inspect_file  # noqa: E402, F401

CUES = ("auto", "none", *RECIPES)
STYLES = {
    "tidal": "cinematic",
    "signal": "minimal",
    "press": "editorial",
    "neon": "retro",
    "gallery": "glass",
}


def anchor(shot, name, index):
    if type(index) is not int or index < 0:
        raise ValueError("Use a nonnegative line or bar index")
    if name in ("text_peak", "text_end") and index < len(shot["lines"]):
        start, length = text_window(shot, index)
        return start + (0.5 if name == "text_peak" else 1) * length
    if name == "bar_end" and index < len(shot.get("data", {})):
        return sum(bar_window(index))
    if index == 0 and name in ("start", "transition_peak", "transition_end"):
        return shot["delay"] * {"start": 0, "transition_peak": 0.5, "transition_end": 1}[name]
    raise ValueError(f"No {name} at index {index} in this shot")


def build_sheet(doc, base):
    palette = doc.get("palette", STYLES[doc["style"]])
    if palette not in tuple(PALETTES):
        raise ValueError(f"Unknown sound palette {palette}")
    _, contact, arrival, material = PALETTES[palette]
    cues, tracks = [], []
    for i, shot in enumerate(doc["scenes"]):
        label = f"shot-{i + 1}"
        start = shot["start"]
        delay = shot["delay"]
        name = shot["cue"]
        if name == "auto":
            if delay and shot["transition"] in ("push", "sweep"):
                w, h = doc["width"], doc["height"]
                points = [
                    [
                        start + delay * k / 24,
                        boundary(shot["transition"], ease(k / 24), w, h, h / 2) / w,
                        0.5,
                    ]
                    for k in range(25)
                ]
                tracks.append(dict(id=label, points=points, size=0.32, distance=0.2))
            if "data" in shot:
                end = anchor(shot, "bar_end", len(shot["data"]) - 1)
                cues.append(
                    dict(id=label + "/chart", effect=contact, at=start + end, intensity=0.43)
                )
            elif i == len(doc["scenes"]) - 1 and i:
                cues.append(
                    dict(
                        id=label + "/resolve",
                        effect=arrival,
                        intensity=0.49,
                        at=start + anchor(shot, "text_peak", 0),
                    )
                )
            elif not delay or shot["transition"] == "iris":
                cue = dict(
                    id=label + "/type",
                    effect=contact,
                    intensity=0.46,
                    at=start + anchor(shot, "text_peak", 0),
                )
                if contact == "impact":
                    cue["material"] = material
                cues.append(cue)
        elif name != "none":
            at = start + (delay / 2 if delay else anchor(shot, "text_peak", 0))
            cues.append(dict(id=label, effect=name, at=at))
        for j, raw in enumerate(shot.get("effects", [])):
            if not isinstance(raw, dict) or "frame" in raw:
                raise ValueError("Use shot-relative at or sync for Studio effects")
            cue = dict(raw)
            offset = number(cue.pop("at", 0), -doc["seconds"], doc["seconds"], "at")
            moment = anchor(shot, cue.pop("sync", "start"), cue.pop("index", 0))
            cue["at"] = start + moment + offset
            cue.setdefault("id", f"{label}/effect-{j + 1}")
            cues.append(cue)
    return prepare(
        dict(
            seconds=doc["seconds"],
            palette=palette,
            seed=doc.get("seed", 426),
            mix=doc.get("mix", {}),
            cues=cues,
            tracks=tracks,
        ),
        base,
    )


def synth(plan, path, base=Path("."), *, handoff=False):
    """Keep the original WAV-only entry point available for callers."""
    sheet = plan.get("score") or build_sheet(plan, base)
    path = Path(path)
    if handoff:
        return render(sheet, path.parent, base, filename=path.name)
    from sound import mixdown
    from sound.dsp import write_wav

    audio, _, _ = mixdown(sheet, base, meter=False)
    write_wav(path, audio)
