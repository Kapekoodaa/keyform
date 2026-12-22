"""Playback of the same offline A/B masters used in the sound browser."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from .dsp import SR, amp, fade, filt, read_wav

ROOT = Path(__file__).resolve().parent
LIBRARY = ROOT / "library"
# An impact with a named surface uses that surface's actual contact.
SURFACES = {"felt": "impact", "soft_glass": "glass", "plastic": "dock"}
BEDS = {"room", "distant", "rain", "wind", "tide", "tension"}
GESTURES = {
    "whoosh",
    "whip",
    "reverse",
    "suction",
    "dissolve",
    "riser",
    "stretch",
    "scatter",
    "slide",
    "dial",
    "peel",
    "paper",
    "fabric",
    "breath",
    "grain",
    "stream",
    "scan",
    "cloth",
}


@lru_cache(maxsize=1)
def manifest():
    return json.loads((ROOT / "bank.json").read_text(encoding="utf-8"))


def key(cue):
    effect = cue["effect"]
    if "material" in cue:
        material = cue["material"]
        effect = SURFACES.get(material, material)
    return f"{effect}-{cue['take']}"


def sources(name):
    bank = manifest()
    files = dict.fromkeys(edit["source"] for edit in bank["takes"][name]["layers"])
    return [bank["sources"][filename] for filename in files]


def pitch(cue):
    semitones = cue.get("pitch", 0) + (0.5 - cue.get("weight", 0.5)) * 8
    if cue.get("material") == "soft_glass":
        semitones -= 3
    return semitones + {"deep": -3, "dry": 2}.get(cue.get("character"), 0)


def resolve(cue):
    cue.setdefault("take", "b" if cue.get("character") == "deep" else "a")
    if cue["take"] not in ("a", "b"):
        raise ValueError("Choose take a or b")
    name = key(cue)
    if name not in manifest()["takes"]:
        raise ValueError(f"No recorded take for {name}")
    frames = manifest()["takes"][name]["frames"]
    cue.setdefault("duration", max(0.05, round(frames / 2 ** (pitch(cue) / 12)) / SR))


def bed(x, n):
    """Continue an ambience with equal-power overlaps. Keep stereo phase intact."""
    if n <= len(x):
        return fade(x[:n], 0, min(0.085, n / (6 * SR)))
    overlap = min(len(x) // 4, round(0.49 * SR))
    theta = np.linspace(0, np.pi / 2, overlap)[:, None]
    out = np.empty((n, 2))
    out[: len(x)] = x
    for end in range(len(x), n, len(x) - overlap):
        out[end - overlap : end] *= np.cos(theta)
        out[end - overlap : end] += x[:overlap] * np.sin(theta)
        count = min(n - end, len(x) - overlap)
        out[end : end + count] = x[overlap : overlap + count]
    return fade(out, 0, 0.085)


def gesture(x, n):
    """Fit a moving texture to picture using waveform-similarity overlap-add.

    Choose one alignment for both channels. Anchor both ends so a reversed
    gesture still arrives at the cut when its duration changes.
    """
    half = min(round(0.019 * SR), len(x) // 4, n // 4)
    if half < 8:
        raise ValueError("Gesture too short for the requested duration")
    out = np.empty((n, 2))
    out[: 2 * half] = x[: 2 * half]
    mono = x.mean(axis=1)
    window = np.sin(np.linspace(0, np.pi / 2, half))[:, None] ** 2
    last = n - 2 * half
    # Always finish with a complete window. The final overlap may be wider.
    for i in [*range(half, last, half), last]:
        center = round(i * (len(x) - 2 * half) / last)
        left = max(0, center - half // 2)
        right = min(len(x) - 2 * half, center + half // 2)
        if i == last:
            j = len(x) - 2 * half
        else:
            reference = out[i : i + half].mean(axis=1)
            search = mono[left : right + half]
            corr = np.correlate(search, reference, mode="valid")
            power = np.cumsum(np.r_[0, search**2])
            norm = np.sqrt(np.maximum(power[half:] - power[:-half], 1e-14))
            j = left + int(np.argmax(corr / norm)) if np.any(corr) else center
        out[i : i + half] *= 1 - window
        out[i : i + half] += x[j : j + half] * window
        out[i + half : i + 2 * half] = x[j + half : j + 2 * half]
    return fade(out, 0.0003, 0.005)


def playback(cue):
    """Default playback is bit-transparent at the library's 16-bit resolution."""
    name = key(cue)
    path = LIBRARY / f"{name}.wav"
    if (
        not path.is_file()
        or sha256(path.read_bytes()).hexdigest() != manifest()["takes"][name]["sha256"]
    ):
        raise ValueError(f"Missing or modified sound master {path.name}. Restore it from the skill")
    x = read_wav(path, pitch=pitch(cue))
    n = round(cue["duration"] * SR)
    if n != len(x):
        if abs(n - len(x)) < 8:
            x = np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))
        elif cue["effect"] in BEDS:
            x = bed(x, n)
        elif cue["effect"] in GESTURES or "path" in cue:
            x = gesture(x, n)
        elif n < len(x):
            x = fade(x[:n], 0, min(0.04, n / (5 * SR)))
        # A longer time slot leaves space after a one-shot, without repeating it.
    resonance = cue.get("resonance", 0.23 if cue.get("material") == "soft_glass" else 0.5)
    if resonance != 0.5:
        t = np.arange(len(x)) / SR
        env = np.minimum(4, (resonance - 0.5) * 112 * np.maximum(0, t - 0.01))
        x *= amp(env)[:, None]
    if cue.get("character") == "deep":
        x = filt(x, 3100)
    elif cue.get("character") == "dry":
        x = filt(x, 175, "highpass")
    return x
