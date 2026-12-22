"""Composable 48 kHz float DSP. Time in seconds, channels on the last axis."""

from fractions import Fraction
from math import pi

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48000


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def amp(db):
    return 10 ** (db / 20)


def peak(x):
    return float(np.max(np.abs(x), initial=0))


def fade(x, attack=0.0003, release=0.008):
    """Apply short raised-cosine edges in place, including to a clipped region."""
    for side, seconds in ((x, attack), (x[::-1], release)):
        n = min(len(x), round(seconds * SR))
        if n:
            ramp = np.sin(np.linspace(0, pi / 2, n)) ** 2
            side[:n] *= ramp if x.ndim == 1 else ramp[:, None]
    return x


def filt(x, hz, kind="lowpass", order=2):
    sos = signal.butter(order, hz, kind, output="sos", fs=SR)
    return signal.sosfilt(sos, x, axis=0)


def noise(rng, n, lo, hi):
    """Band-limited noise of approximately unit RMS, including filter pre-roll."""
    x = filt(rng.normal(size=n + 1024), [lo, hi], "bandpass", 3)[1024:]
    return x / max(x.std(), 1e-10)


def tone(t, hz, phase=0):
    """Integrate instantaneous frequency for phase-continuous glides."""
    cycles = hz * t if np.isscalar(hz) else np.cumsum(hz) / SR
    return np.sin(2 * pi * cycles + phase)


def modes(t, base, partials, decay=1, bend=0):
    """Each modal resonance has a frequency ratio, relative level and decay time."""
    cycles = base * (t + bend * 0.008 * (1 - np.exp(-t / 0.008)))
    result = np.zeros_like(t)
    for ratio, level, tau in partials:
        if ratio * base * (1 + abs(bend)) < SR * 0.46:
            result += level * tone(cycles, ratio) * np.exp(-t / (tau * decay))
    return result


def add(dest, at, layer, gain=1):
    i = round(SR * at)
    count = min(len(dest) - i, len(layer))
    if count > 0:
        dest[i : i + count] += gain * layer[:count]


def grains(rng, source, n, size=0.042, spread=0.16):
    """Overlapping Hann grains. Read position drifts across the source."""
    out = np.zeros((n, *source.shape[1:]))
    width = min(len(source), round(SR * size))
    if width < 8:
        raise ValueError("Grains need at least eight source samples")
    window = np.hanning(width)
    if source.ndim == 2:
        window = window[:, None]
    for i in range(-width // 2, n, max(1, width // 3)):
        u = np.clip(i / n + rng.normal(0, spread), 0, 1)
        j = round((len(source) - width) * u)
        a, b = max(0, -i), min(width, n - i)
        out[i + a : i + b] += source[j + a : j + b] * window[a:b]
    return out


def stereo(x, pan):
    """Equal-power mono panning or balance for existing stereo. Center preserves L/R."""
    angle = (np.asarray(pan) + 1) * pi / 4
    pair = np.stack((np.cos(angle), np.sin(angle)), axis=-1)
    return pair * (x[:, None] if x.ndim == 1 else x * np.sqrt(2))


def space(stereo_in, rng, room, distance, delay):
    """Direct sound, six early reflections and a diffuse, damped stereo field."""
    x = stereo_in
    moving = np.ndim(distance) != 0
    if moving:
        # Crossfade the direct and distant spectra. Apply depth before convolution
        # so an existing echo stays in the room when its source moves away.
        z = distance[:, None]
        x = (x * (1 - z) + filt(x, 1662) * z) * amp(-13 * z)
    elif distance:
        x = filt(x, 17500 * 0.095**distance)
    wet = room + 0.32 * distance * (1 - room)
    if np.any(wet):
        duration = 0.16 + 1.65 * room
        t = clock(duration)
        mono = x.mean(axis=1)
        if moving:
            mono *= wet
            wet = 1
        direct = np.pad(x, ((0, len(t) - 1), (0, 0)))
        for ch in range(2):
            ir = noise(rng, len(t), 120, 4700 - 2000 * float(np.mean(distance)))
            ir *= np.exp(-7 * t / duration) * np.clip((t - 0.019) / 0.02, 0, 1)
            ir *= 0.84 / max(np.linalg.norm(ir), 1e-12)
            for ms, gain in [
                (9, 0.34),
                (15, 0.28),
                (23, -0.21),
                (33, 0.17),
                (41, -0.13),
                (55, 0.1),
            ]:
                ir[round(SR * (ms + rng.uniform(-2, 2)) / 1000)] += gain
            direct[:, ch] += wet * signal.fftconvolve(mono, ir)
        x = direct
    if delay:
        # A finite, alternating tape echo. Leave the direct image untouched.
        echo = filt(x, 3600)
        x = np.pad(x, ((0, round(3 * delay * SR)), (0, 0)))
        for repeat in range(1, 4):
            echo = echo[:, ::-1]
            add(x, delay * repeat, echo, 0.33**repeat)
    return x if moving else x * amp(-13 * distance)


def compress(x, amount):
    """Stereo-linked short look-ahead peak compression with a smoothed gain curve."""
    envelope = maximum_filter1d(np.max(np.abs(x), axis=1), round(0.024 * SR))
    reduction = np.maximum(1, envelope / amp(-18)) ** (-0.8 * amount)
    return x * uniform_filter1d(reduction, round(0.018 * SR))[:, None]


def read_wav(path, trim=0, pitch=0, reverse=False, duration=None, granular=False):
    """Read PCM or floating-point WAV. Varispeed uses polyphase antialias filtering."""
    rate, x = wavfile.read(path)
    if x.ndim == 2 and x.shape[1] == 1:
        x = x[:, 0]
    if x.ndim not in (1, 2) or (x.ndim == 2 and x.shape[1] != 2):
        raise ValueError("Use mono or stereo WAV")
    x = x[round(rate * trim) :]
    if not len(x):
        raise ValueError("Empty sample after trim")
    if reverse:
        x = x[::-1]
    factor = Fraction(SR / (rate * 2 ** (pitch / 12))).limit_denominator(4096)
    if duration and not granular:
        x = x[: round(duration * SR / factor) + 1]
    if x.dtype == np.uint8:
        x = (x.astype(float) - 128) / 128
    elif x.dtype.kind == "i":
        x = x.astype(float) / 2 ** (8 * x.itemsize - 1)
    else:
        x = x.astype(float)
    if not np.isfinite(x).all():
        raise ValueError("Non-finite WAV input")
    x = signal.resample_poly(x, factor.numerator, factor.denominator, axis=0)
    if duration and not granular:
        x = x[: round(duration * SR)]
    return x


def write_wav(path, x):
    if not np.isfinite(x).all() or peak(x) > 1:
        raise ValueError("Refusing to clip or write non-finite audio")
    wavfile.write(path, SR, np.rint(x * 32767).astype("<i2"))
