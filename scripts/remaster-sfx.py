"""Recreate edited takes from a local source cache. The renderer never needs this."""

import argparse
import json
import sys
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sound.dsp import SR, add, amp, fade, filt, peak, stereo, write_wav  # noqa: E402


def layer(directory, sources, edit):
    import soundfile as sf  # optional, for the original Vorbis streams

    name = edit["source"]
    path = directory / name
    if sha256(path.read_bytes()).hexdigest() != sources[name]["sha256"]:
        raise ValueError(f"{name} has changed. Check the source before mastering")
    with sf.SoundFile(path) as src:
        rate = src.samplerate
        start = round(rate * edit.get("start", 0))
        end = min(len(src), round(rate * edit["end"]))
        if start >= end:
            raise ValueError(f"Empty edit of {name}")
        src.seek(start)
        x = src.read(end - start, always_2d=True)
    if edit.get("reverse"):
        x = x[::-1]
    speed = 2 ** (edit.get("pitch", 0) / 12)
    factor = Fraction(SR / (rate * speed)).limit_denominator(2048)
    x = signal.resample_poly(x, factor.numerator, factor.denominator, axis=0)
    x = filt(x, edit.get("highpass", 35), "highpass")
    if "lowpass" in edit:
        x = filt(x, edit["lowpass"])
    if x.shape[1] == 1:
        x = x[:, 0]
    elif "width" in edit:
        mid = x.mean(axis=1, keepdims=True)
        x = mid + (x - mid) * edit["width"]
    x = stereo(x, edit.get("pan", 0))
    x = fade(x, edit.get("attack", 0.0004), edit.get("release", 0.018))
    if "decay" in edit:
        x *= np.exp(-np.arange(len(x)) / (SR * edit["decay"]))[:, None]
    if peak(x) < 1e-8:
        raise ValueError(f"Silent edit of {name}")
    return x * (amp(edit.get("level_db", 0)) / peak(x))


def master(directory, sources, take):
    x = np.zeros((take["frames"], 2))
    for edit in take["layers"]:
        add(x, edit.get("at", 0), layer(directory, sources, edit))
    fade(x, 0.0001, take.get("fade_out", 0.018))
    if not peak(x):
        raise ValueError("Empty master")
    return x * (amp(take["peak_db"]) / peak(x))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, help="Local originals laid out as in bank.json")
    parser.add_argument("output", type=Path, help="Separate folder for reconstructed WAVs")
    parser.add_argument("names", nargs="*", help="Take names, e.g. tap-a. Defaults to all")
    args = parser.parse_args()
    if args.output.resolve() == (ROOT / "sound/library").resolve():
        parser.error("Choose a separate folder so you can compare before replacing the library")
    data = json.loads((ROOT / "sound/bank.json").read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    for name in args.names or data["takes"]:
        if name not in data["takes"]:
            parser.error(f"Unknown take {name}")
        take = data["takes"][name]
        audio = master(args.sources, data["sources"], take)
        path = args.output / f"{name}.wav"
        write_wav(path, audio)
        if sha256(path.read_bytes()).hexdigest() != take["sha256"]:
            raise ValueError(f"{name} differs from the distributed master. Compare the PCM")


if __name__ == "__main__":
    main()
