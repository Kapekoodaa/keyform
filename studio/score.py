"""Cue timing derives from the repaired shot list. No external samples."""

import wave
import numpy as np


def synth(plan, path):
    sr = 48000
    bus = np.zeros((round(plan["seconds"] * sr), 2))
    rng = np.random.default_rng(426)

    def put(at, signal, pan=0.5):
        i = round(at * sr)
        chunk = bus[i : i + len(signal)]
        chunk += signal[: len(chunk), None] * np.sqrt([1 - pan, pan])

    for i, shot in enumerate(plan["scenes"]):
        cue = shot["cue"]
        if cue == "none":
            continue
        start = shot["start"]
        hit = start + max(0.12, shot["delay"] * 0.52)
        freq = [110, 82.407, 123.47, 164.81][i % 4]
        t = np.arange(round(sr * min(shot["seconds"] + 0.4, 4))) / sr
        if cue in ("resonance", "tide"):
            env = (
                (1 - np.exp(-6 * t)) * np.exp(-1.3 * t) * np.clip((t[-1] - t) * 5, 0, 1)
            )
            for j, k in enumerate([0.5, 1, 1.5, 2.003, 3.01]):
                put(
                    hit + 0.021 * j,
                    0.23
                    * env
                    * np.sin(2 * np.pi * freq * k * t + 0.3 * np.sin(4 * t))
                    / (1 + j * 0.35),
                    0.2 + j * 0.15,
                )
        if cue == "tide":
            for j in range(2):
                air = np.convolve(
                    rng.normal(size=len(t)), np.ones(42) / 42, mode="same"
                )
                put(start, 0.46 * air * np.sin(np.pi * t / t[-1]) ** 2, 0.12 + 0.76 * j)
        if cue in ("grain", "tap"):
            u = np.arange(3600) / sr
            for j in range(22 if cue == "grain" else 1):
                f = rng.uniform(760, 2300)
                snap = np.sin(2 * np.pi * f * u) * np.exp(-u * 125) + 0.2 * rng.normal(
                    size=len(u)
                ) * np.exp(-u * 300)
                put(
                    hit + j * 0.052 + rng.uniform(0, 0.01),
                    snap * 0.18 / (1 + j * 0.09),
                    rng.uniform(0.2, 0.8),
                )
        u = np.arange(sr // 2) / sr
        put(
            hit,
            0.24
            * np.sin(2 * np.pi * (freq * 0.5 * u + 0.7 * (1 - np.exp(-40 * u))))
            * np.exp(-10 * u),
        )
    bus[-12000:] *= np.linspace(1, 0, 12000)[:, None]
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, sr, 0, "NONE", "NONE"))
        out.writeframes((np.tanh(bus * 1.65) * 27000).astype("<i2").tobytes())
