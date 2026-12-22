"""Metering and triage. None of these diagnostics substitutes for auditioning a cut."""

import re
import shutil
import subprocess

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from .dsp import SR, amp, filt, peak


def db(x):
    return round(20 * np.log10(max(float(x), 1e-6)).item(), 2)


def oversampled_peak(x):
    """4x estimate in overlapping blocks to avoid allocating a whole upsampled score."""
    result = peak(x)
    for i in range(0, len(x), SR * 3):
        a, b = max(0, i - 32), min(len(x), i + SR * 3 + 32)
        block = signal.resample_poly(x[a:b], 4, 1, axis=0)
        result = max(result, peak(block[(i - a) * 4 : (i - a + SR * 3) * 4]))
    return result


def loudness(x=None, *, source=None, levels=None):
    """Return FFmpeg's integrated LUFS and true peak. Very short clips can be ungated."""
    if not shutil.which("ffmpeg"):
        return None
    args = (
        ["-i", str(source.resolve()), "-map", "0:a:0"]
        if source
        else ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    )
    proc = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            *args,
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        input=None if source else x.astype("<f4").tobytes(),
        capture_output=True,
        check=True,
    )
    summary = proc.stderr.decode("utf-8", errors="replace").split("Summary:")[-1]
    if levels:
        levels.write_text(summary, encoding="utf-8")
    matches = re.search(r"I:\s+([\d.\-]+) LUFS.*?Peak:\s+([\d.\-]+|-inf) dBFS", summary, re.S)
    if not matches:
        raise ValueError("Missing FFmpeg loudness summary")
    integrated, true = map(float, matches.groups())
    return dict(
        integrated_lufs=integrated if integrated > -70 else None,
        true_peak_dbtp=true if np.isfinite(true) else None,
    )


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def band_rms(x):
    """100 ms windows covering the speech presence range, using both channels."""
    band = filt(x, [500, 4000], "bandpass")
    window = SR // 10
    band = np.pad(band, ((0, -len(band) % window), (0, 0)))
    return np.sqrt(np.mean(band.reshape(-1, window * 2) ** 2, axis=1))


def dialogue_gain(voice, depth):
    energy = band_rms(voice)
    # Hold through brief phrase gaps and interpolate in dB over 100 ms.
    activity = np.clip((20 * np.log10(energy + 1e-9) + 52) / 18, 0, 1)
    smoothed = uniform_filter1d(maximum_filter1d(activity, 3), 2)
    envelope = np.interp(np.arange(len(voice)), (np.arange(len(energy)) + 0.5) * SR / 10, smoothed)
    return amp(-depth * envelope)[:, None]


def mask_windows(voice, rest):
    a, b = band_rms(voice), band_rms(rest)
    risk = (a > amp(-48)) & (b > a * amp(-6))
    edges = np.diff(np.r_[False, risk, False].astype(int))
    return [
        [int(i) / 10, int(j) / 10]
        for i, j in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))
    ]


def brightness(x):
    return db(rms(filt(x, 6500, "highpass", 4)) / max(rms(x), 1e-9))


def analyze(x, *, meter=True, peak_estimate=None):
    if not len(x) or not np.isfinite(x).all():
        raise ValueError("No finite audio to measure")
    warnings = []
    level = rms(x)
    mono = rms(x.mean(axis=1))
    fold = db(mono / max(level, 1e-9)) if level else 0
    bright = brightness(x)
    clipped = int(np.count_nonzero(np.abs(x) >= 1))
    estimate = oversampled_peak(x) if peak_estimate is None else peak_estimate
    if not peak(x):
        warnings.append("Silent audio")
    if clipped or estimate > 1:
        warnings.append("Check clipping and inter-sample peaks")
    if fold < -5:
        warnings.append("Check for stereo cancellation in mono")
    if bright > -7:
        warnings.append("Listen for fatigue above 6.5 kHz")
    stats = dict(
        seconds=round(len(x) / SR, 6),
        sample_rate=SR,
        channels=x.shape[1],
        sample_peak_dbfs=db(peak(x)),
        estimated_peak_dbfs=db(estimate),
        rms_dbfs=db(level),
        full_scale_samples=clipped,
        mono_change_db=fold,
        high_band_db=bright,
        end_step_dbfs=db(peak(x[-1] - x[0])),
        warnings=warnings,
    )
    if meter:
        stats["ebu"] = loudness(x)
        if not stats["ebu"]:
            warnings.append("FFmpeg absent. Encoded loudness and true peak unmeasured")
        elif (stats["ebu"]["true_peak_dbtp"] or 0) > 0 and not (clipped or estimate > 1):
            warnings.append("Meter reports a true peak above full scale")
    return stats


def decode(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path.resolve()),
            "-map",
            "0:a:0",
            "-f",
            "f32le",
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-",
        ]
    )
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2)


def alignment(reference, decoded):
    """Look for a global delay near the strongest sample. Positive means late."""
    i, channel = np.unravel_index(np.argmax(np.abs(reference)), reference.shape)
    window = SR // 4
    left = max(0, i - window)
    anchor = reference[left : i + window, channel].astype(float)
    if not peak(anchor) or len(decoded) < left:
        return None
    fragment = decoded[max(0, left - window) : left + len(anchor) + window, channel]
    fragment = np.pad(fragment.astype(float), (max(0, window - left), window))
    scores = signal.correlate(fragment, anchor, mode="valid", method="fft")[: 2 * window + 1]
    offset = int(np.argmax(scores))
    matched = fragment[offset : offset + len(anchor)]
    confidence = scores[offset] / max(1e-12, np.linalg.norm(anchor) * np.linalg.norm(matched))
    if confidence < 0.55:
        return None
    return dict(
        delay_ms=round((offset - window) * 1000 / SR, 3), correlation=round(float(confidence), 4)
    )


def inspect_file(path, reference=None, levels=None):
    """Meter the original stream. Use a stereo 48 kHz decode for comparisons."""
    audio = decode(path)
    report = analyze(audio, meter=False)
    report["ebu"] = loudness(source=path, levels=levels)
    if reference:
        match = alignment(decode(reference), audio)
        report["alignment"] = match
        if match is None:
            report["warnings"].append("No confident alignment to reference")
        elif abs(match["delay_ms"]) > 10:
            report["warnings"].append("Check timing against reference")
    return report
