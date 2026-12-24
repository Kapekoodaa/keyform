"""Decode a declared cue once. Return frame-aligned, bounded control signals."""

import math
import subprocess

import numpy as np

RATE = 16000
WINDOW = 1024
BANDS = {"bass": (30, 160), "body": (160, 2000), "air": (2000, 7800)}


def measure(samples, fps):
    # Causal windows, short attack and slower release. No energy before a hit.
    centers = np.arange(math.ceil(len(samples) * fps / RATE)) * RATE // fps
    padded = np.pad(samples, (WINDOW, 0))
    windows = np.lib.stride_tricks.sliding_window_view(padded, WINDOW)
    freq = np.fft.rfftfreq(WINDOW, 1 / RATE)
    taper = np.hanning(WINDOW)
    bands = {name: (freq >= low) & (freq < high) for name, (low, high) in BANDS.items()}
    curves = {k: np.zeros(len(centers)) for k in (*bands, "level")}
    for start in range(0, len(centers), 512):
        sl = slice(start, start + 512)
        data = windows[centers[sl]]
        power = np.abs(np.fft.rfft(data * taper, axis=1)) ** 2
        for key, mask in bands.items():
            curves[key][sl] = np.sqrt(power[:, mask].sum(axis=1)) * 2 / WINDOW
        curves["level"][sl] = np.sqrt(np.mean(data[:, -RATE // fps :] ** 2, axis=1))
    for key, raw in curves.items():
        # Leave near-silence alone even for sparse signals.
        norm = max(0.003, np.percentile(raw, 97), raw.max() * 0.25)
        values = np.clip((raw - 0.0001) / norm, 0, 1)
        decay = math.exp(-1 / (fps * 0.115))
        for i in range(1, len(values)):
            values[i] = max(values[i], values[i - 1] * decay)
        curves[key] = values
    return curves


def tracks(path, cue, end, fps):
    at = cue["at"]
    audio = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(path),
            "-vn",
            "-t",
            str(end - at),
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ],
        capture_output=True,
    )
    samples = np.frombuffer(audio.stdout, "<f4")
    if audio.returncode or not len(samples) or not np.isfinite(samples).all():
        raise ValueError(f"{path.name}: supply a decodable audio cue for react")
    curves = measure(samples, fps)
    result = {}
    for key, values in curves.items():
        points = [
            [at + i / fps, round(float(value), 5), "linear"]
            for i, value in enumerate(values)
            if at + i / fps < end
        ]
        stop = min(end, at + len(samples) / RATE)
        if stop > points[-1][0]:
            points.append([stop, 0, "linear"])
        result[cue["react"] + "_" + key] = points
    return result
