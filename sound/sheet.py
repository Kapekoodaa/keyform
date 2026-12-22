"""Validate and resolve all timing and variation choices before allocating audio."""

from hashlib import blake2s
from pathlib import Path

import numpy as np

from . import bank
from .catalog import RECIPES
from .dsp import SR
from .motion import PALETTES, check_keys, number, rows, track_cues
from .voices import MATERIALS, SYNTH

STEMS = ("foley", "movement", "accents", "atmosphere", "music", "dialogue")
GROUP_STEM = {
    "Interface": "foley",
    "Product": "foley",
    "Foley": "foley",
    "Type": "foley",
    "Material": "foley",
    "Organic": "atmosphere",
    "Environment": "atmosphere",
    "Transition": "movement",
}
RANGES = {
    "duration": (0.05, 120),
    "gain_db": (-96, 24),
    "pitch": (-12, 12),
    "pan": (-1, 1),
    "pan_end": (-1, 1),
    "delay": (0, 1),
    "trim": (0, 86400),
    "highpass": (20, 20000),
    "lowpass": (20, 20000),
    **{
        k: (0, 1)
        for k in ("intensity", "weight", "resonance", "distance", "room", "drive", "compress")
    },
}
FIELDS = {
    "id",
    "at",
    "frame",
    "seed",
    "effect",
    "engine",
    "take",
    "sample",
    "source",
    "license",
    "credit",
    "reverse",
    "granular",
    "stem",
    "material",
    "character",
    "direction",
    "path",
} | RANGES.keys()


def integer(v, key):
    if type(v) is not int or v < 0:
        raise ValueError(f"{key} must be a nonnegative integer")
    return v


def asset(base, filename):
    if not isinstance(filename, str) or Path(filename).is_absolute():
        raise ValueError("Supply a relative WAV path")
    path = (Path(base) / filename).resolve()
    if (
        not path.is_relative_to(Path(base).resolve())
        or not path.is_file()
        or path.suffix.lower() != ".wav"
    ):
        raise ValueError(f"Missing or nonlocal WAV: {filename}")
    return path


def resolve_cue(raw, index, seconds, fps, seed, base):
    check_keys(raw, FIELDS, "cue")
    cue = dict(raw)
    if ("at" in cue) == ("frame" in cue):
        raise ValueError("Use exactly one of at or frame")
    if "frame" in cue:
        cue["at"] = integer(cue.pop("frame"), "frame") / fps
    at = number(cue["at"], 0, seconds, "at")
    if round(at * SR) >= round(seconds * SR):
        raise ValueError("Cue starts outside the timeline")
    if ("effect" in cue) == ("sample" in cue):
        raise ValueError("Use exactly one of effect or sample")
    for key in RANGES.keys() & cue.keys():
        number(cue[key], *RANGES[key], key)
    if cue.get("highpass", 0) >= cue.get("lowpass", SR / 2):
        raise ValueError("highpass must be below lowpass")
    effect = cue.get("effect")
    if "effect" in cue:
        if not isinstance(effect, str) or effect not in RECIPES:
            raise ValueError(f"Unknown effect {effect}")
        recipe = RECIPES[effect]
        cue.setdefault("stem", GROUP_STEM.get(recipe.group, "accents"))
        cue.setdefault("engine", "library")
        if cue["engine"] not in ("library", "synth"):
            raise ValueError("Choose library or synth for engine")
        if cue["engine"] == "synth":
            if "take" in cue or effect not in SYNTH:
                raise ValueError("This effect or take needs the library engine")
            cue.setdefault("duration", SYNTH[effect][0])
        if set(cue) & {"source", "license", "credit", "reverse", "trim", "granular"}:
            raise ValueError("Source and edit options require a sample")
    else:
        if "take" in cue or "engine" in cue:
            raise ValueError("Take and engine require a named effect")
        asset(base, cue["sample"])
        for key in ("source", "license", "credit"):
            if not isinstance(cue.get(key), str) or not cue[key].strip():
                raise ValueError(f"Record sample {key}")
        for key in ("granular", "reverse"):
            if type(cue.get(key, False)) is not bool:
                raise ValueError(f"{key} must be boolean")
        if "weight" in cue or "resonance" in cue:
            raise ValueError("Use pitch or EQ to shape recordings")
        cue.setdefault("stem", "foley")
    if "material" in cue and (effect != "impact" or cue["material"] not in tuple(MATERIALS)):
        raise ValueError("Choose an impact material")
    if "character" in cue and (
        effect != "whoosh" or cue["character"] not in ("silky", "deep", "dry")
    ):
        raise ValueError("Choose silky, deep or dry for whoosh")
    if cue["stem"] not in STEMS:
        raise ValueError(f"Choose a stem from {STEMS}")
    if cue.get("engine") == "library":
        bank.resolve(cue)
    if "direction" in cue:
        if (
            "pan" in cue
            or "pan_end" in cue
            or cue["direction"] not in ("left_to_right", "right_to_left")
        ):
            raise ValueError("Choose a direction or supply pan values")
        start = -0.62 if cue.pop("direction") == "left_to_right" else 0.62
        cue.update(pan=start, pan_end=-start)
    if "path" in cue:
        if "pan" in cue or "pan_end" in cue or "duration" not in cue:
            raise ValueError("A path needs duration and supplies its own pan")
        curves = rows(
            cue["path"], [(0, cue["duration"]), (-1, 1), (0, 1), (0, 1)], "path", allow_depth=True
        )
        if len(curves) == 5 and "distance" in cue:
            raise ValueError("Choose cue distance or per-point depth")
        t = curves[0]
        if t[0] != 0 or t[-1] != cue["duration"]:
            raise ValueError("Path must span the full cue")
    ident = cue.setdefault("id", f"cue-{index + 1}")
    if not isinstance(ident, str) or not ident.strip():
        raise ValueError("Cue id must be a nonempty string")
    # Editing a different cue leaves explicitly named performances unchanged.
    key = f"{seed}/{ident}".encode("utf-8")
    cue.setdefault("seed", int.from_bytes(blake2s(key, digest_size=4).digest(), "big"))
    integer(cue["seed"], "seed")
    return cue


def native(value):
    """Make Python trajectory data usable in the JSON handoff as well as the renderer."""
    if isinstance(value, (np.ndarray, np.generic)):
        return value.tolist()
    if isinstance(value, (list, tuple)):
        return [native(item) for item in value]
    if isinstance(value, dict):
        return {key: native(item) for key, item in value.items()}
    return value


def prepare(sheet, base=Path(".")):
    sheet = native(sheet)
    check_keys(
        sheet, ("seconds", "fps", "seed", "cues", "tracks", "palette", "mix", "loop"), "score"
    )
    seconds = number(sheet.get("seconds"), 0.05, 600, "seconds")
    fps = number(sheet.get("fps", 60), 1, 480, "fps")
    seed = integer(sheet.get("seed", 426), "seed")
    palette = sheet.get("palette", "minimal")
    if palette not in tuple(PALETTES):
        raise ValueError(f"Choose a palette from {tuple(PALETTES)}")
    if type(sheet.get("loop", False)) is not bool:
        raise ValueError("loop must be boolean")
    mix = sheet.get("mix", {})
    check_keys(mix, (*STEMS, "ceiling_db", "duck_db", "target_lufs"), "mix")
    for k in set(mix) & set(STEMS):
        number(mix[k], -96, 24, k)
    number(mix.get("ceiling_db", -2), -24, 0, "ceiling_db")
    number(mix.get("duck_db", 0), 0, 24, "duck_db")
    if "target_lufs" in mix:
        number(mix["target_lufs"], -60, -5, "target_lufs")
    raw, tracks = sheet.get("cues", []), sheet.get("tracks", [])
    if not isinstance(raw, list) or not isinstance(tracks, list):
        raise ValueError("Supply arrays of cues and tracks")
    raw = raw.copy()
    track_ids = set()
    for track in tracks:
        expanded = track_cues(track, seconds, palette, tuple(MATERIALS))
        if track["id"] in track_ids:
            raise ValueError("Duplicate track id")
        track_ids.add(track["id"])
        raw.extend(expanded)
    cues = []
    seen = set()
    for i, item in enumerate(raw):
        try:
            cue = resolve_cue(item, i, seconds, fps, seed, base)
            if cue["id"] in seen:
                raise ValueError("Duplicate cue id")
            seen.add(cue["id"])
            cues.append(cue)
        except ValueError as exc:
            raise ValueError(f"Cue {i + 1}: {exc}") from exc
    return dict(
        seconds=seconds,
        fps=fps,
        seed=seed,
        palette=palette,
        mix=dict(mix),
        loop=sheet.get("loop", False),
        cues=sorted(cues, key=lambda c: c["at"]),
    )
