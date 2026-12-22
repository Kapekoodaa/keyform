import numpy as np, json, sys, subprocess as sp
from motion import CONTACTS
from scipy import signal
from scipy.io import wavfile

C = []


def hit(t, key, g=0, p=0, pan=0):
    name, _, take = key.partition("-")
    C.append(dict(at=t, effect=name, take=take or "a", pitch=p, pan=pan, gain_db=g))


hit(0.02, "reverse-b", -4, -3)
hit(0.3, "glass", -6, -4, -0.23)
hit(0.52, "slide-b", -4, 2, 0.19)
hit(0.8, "latch", -1, -2)
hit(0.84, "sub", -4)
hit(1.35, "peel", -5, 3)
hit(1.69, "snap-b", -4, -2)
hit(1.98, "suction", -3, 4)
hit(2.14, "drop", -4, 1, -0.28)
for t, (g, p, x) in zip(
    CONTACTS,
    [
        (3, -3, -0.4),
        (2, 0, -0.05),
        (0, 3, 0.27),
        (-3, 6, 0.47),
        (-7, 8, 0.52),
    ],
    strict=True,
):
    hit(t, "rubber" if p in (-3, 3, 8) else "rubber-b", g, p, x)
    hit(t, "tap-b", g - 6, p, x)
hit(3.77, "fabric", -2, -3)
hit(4.44, "mouse-b", 0, -2)
hit(4.49, "stretch", -4, 2)
hit(5.03, "dock", -1, 2)
hit(5.19, "whip-b", -4, -3, -0.19)
hit(5.74, "scan", -7, 1)
hit(6.01, "glass-b", -5, 3)
hit(6.48, "slide", -2, 2, 0.15)
hit(6.68, "toggle-b", 2, -3, 0.29)
hit(6.95, "bloom", -2, 4)
hit(7.31, "shutter", -5, -3)
hit(7.98, "scatter", -6, 4, -0.23)
hit(8.42, "dial", -3, -4, -0.26)
hit(8.83, "whoosh-b", -5, 5, 0.25)
hit(9.27, "drop-b", -4, 4, 0.42)
hit(9.68, "reverse", -4, 6)
hit(10.03, "stamp", 0, -4)
hit(10.47, "paper-b", -2, 2)
for i, t in enumerate([10.67, 10.76, 10.84, 10.92, 11.02, 11.14, 11.29, 11.48, 11.68]):
    hit(t, ["dial-b", "key", "dial"][i % 3], -8 + i * 0.8, 4 - i, -0.25 + i * 0.06)
hit(11.71, "dock-b", 1, -2)
hit(12.25, "cloth-b", -1, 1)
hit(12.69, "impact", 0, -5)
hit(12.85, "metal-b", -6, 2)
json.dump(
    dict(seconds=14, fps=60, palette="product", cues=C),
    open("cues.json", "w"),
    indent=2,
)
sp.run(
    [sys.executable, sys.argv[1] + "/scripts/sfx.py", "render", "cues.json", "foley"],
    check=True,
)
R, fx = wavfile.read("foley/score.wav")
fx = fx.astype(float) / 32768
a = np.zeros_like(fx)
aux = a.copy()
rng = np.random.default_rng(413)


def time(l):
    return np.arange(int(R * l)) / R


def play(t, x, g, pan=0, verb=0):
    i = round(t * R)
    n = min(len(a) - i, len(x))
    st = x[:n, None] * np.sqrt([1 - pan, 1 + pan]) * g
    a[i : i + n] += st
    aux[i : i + n] += st * verb


def filt(x, f, kind="low"):
    return signal.sosfilt(signal.butter(2, f, kind, fs=R, output="sos"), x)


def drum(t, g):
    u = time(0.37)
    x = np.sin(2 * np.pi * (48 * u + 2.67 * (1 - np.exp(-58 * u)))) * np.exp(-13 * u)
    play(t, np.tanh(1.78 * x) * np.minimum(1, 1800 * u), 0.47 * g)


def clap(t, g):
    u = time(0.24)
    x = filt(rng.normal(size=len(u)), 1350, "high")
    y = np.zeros_like(u)
    for i in [0, 0.013, 0.024]:
        y += np.exp(-85 * np.maximum(0, u - i)) * (u >= i)
    play(
        t,
        filt(x * (y + 0.42 * np.exp(-18 * u)), 10200)
        + 0.98 * np.sin(2 * np.pi * 187 * u) * np.exp(-28 * u),
        g * 0.13,
        0.09,
        0.38,
    )


def bass(t, m, l, g, slide=0, texture=1):
    f = 440 * 2 ** ((m - 69) / 12)
    u = time(l)
    phase = (
        2 * np.pi * f * (u + 0.004 * (1 - np.exp(-52 * u)) + slide * u**3 / (3 * l * l))
    )
    e = np.minimum(1, (l - u) * 39) * np.minimum(1, u * 190) * np.exp(-0.82 * u / l)
    mod = 1.35 + 1.5 * np.exp(-13 * u) + 0.7 * np.sin(2 * np.pi * 3 * u)
    x = np.tanh(
        1.9 * np.sin(phase)
        + texture * 0.88 * np.sin(phase * 2 + mod * np.sin(phase * 1.003))
        + 0.36 * np.sin(phase * 3.018)
    )
    y = filt(np.diff(x, prepend=0) * 22, 1450)
    play(t, (0.73 * x + 0.26 * y + 0.46 * np.sin(phase)) * e, 0.235 * g)


def keys(t, m, g, pan=0):
    u = time(0.68)
    for j, d in enumerate([0, 7, 10, 14]):
        p = 2 * np.pi * 440 * 2 ** ((m + d - 69) / 12) * u
        x = np.sin(p + 0.54 * np.sin(3 * p) * np.exp(-17 * u)) + 0.41 * np.sin(
            1.004 * p
        )
        play(
            t + 0.006 * j,
            x * np.minimum(u * 200, 1) * np.exp(-9 * u),
            g * 0.058,
            pan + (j - 2) * 0.14,
            0.55,
        )


for t, n, d, v, s in [
    (0, 39, 0.33, 0.79, -0.56),
    (0.43, 34, 0.21, 0.56, 0.14),
    (0.84, 27, 0.73, 1, 0),
    (1.69, 39, 0.36, 0.78, -0.31),
    (2.12, 34, 0.27, 0.54, 0),
    (CONTACTS[0], 27, 0.48, 0.93, 0),
    (CONTACTS[1], 30, 0.32, 0.71, 0),
    (CONTACTS[2], 34, 0.25, 0.71, 0),
    (CONTACTS[3], 39, 0.22, 0.52, 0.24),
    (4.22, 26, 0.76, 0.98, 0.12),
    (5.05, 27, 0.37, 0.9, 0),
    (5.48, 39, 0.22, 0.56, -0.44),
    (5.9, 34, 0.34, 0.63, 0),
    (6.72, 27, 0.54, 1, 0.03),
    (7.35, 39, 0.19, 0.56, 0),
    (7.56, 30, 0.69, 0.97, -0.08),
    (8.4, 27, 0.45, 1, 0),
    (9.03, 34, 0.19, 0.81, 0),
    (9.24, 39, 0.32, 0.73, -0.22),
    (9.65, 38, 0.22, 0.57, 0),
    (10.08, 32, 0.46, 0.91, 0),
    (10.71, 44, 0.16, 0.68, 0),
    (10.92, 32, 0.32, 0.84, 0),
    (11.76, 34, 0.5, 0.77, -0.12),
    (12.6, 27, 1.14, 1, 0),
]:
    bass(t, n, d, v, s)
for t in [
    0.0,
    0.84,
    1.68,
    CONTACTS[0],
    CONTACTS[2],
    4.2,
    5.04,
    5.67,
    6.72,
    7.35,
    7.56,
    8.4,
    9.03,
    9.24,
    10.08,
    10.71,
    10.92,
    11.76,
    12.6,
]:
    drum(t, 0.85)
for t in [0.42, 1.26, 2.1, 4.62, 5.46, 6.3, 7.14, 7.98, 8.82, 9.66, 10.5, 11.34, 12.18]:
    clap(t, 0.67)
for i in range(120):
    t = i * 0.105 + 0.014 * (i % 2)
    if 2.32 < t < 4.2 or 10.45 < t < 11.74 or (i % 2 and t < 6.72):
        continue
    u = time(0.14)
    x = filt(rng.normal(size=len(u)), 7800, "high")
    play(
        t,
        x * np.exp(-u * (49 if i % 4 == 2 else 108)),
        0.06 if i % 4 == 2 else 0.025,
        (-1) ** (i // 2) * 0.37,
    )
for t, n in [
    (0.22, 63),
    (0.65, 58),
    (1.68, 54),
    (1.89, 58),
    (4.2, 58),
    (5.89, 56),
    (6.72, 51),
    (7.14, 58),
    (7.56, 54),
    (8.61, 58),
    (9.24, 54),
    (10.08, 56),
    (10.5, 56),
    (11.76, 58),
    (12.6, 51),
    (12.83, 63),
]:
    keys(t, n, 0.88, np.sin(t * 4) * 0.26)
for ch in range(2):
    u = time(0.91)
    ir = rng.normal(size=len(u)) * np.exp(-6 * u) * (u > 0.018)
    ir = filt(ir, 5300)
    ir /= np.linalg.norm(ir)
    a[:, ch] += signal.fftconvolve(aux[:, ch], ir)[: len(a)]
print(np.std(a), np.std(fx))


def save(name, x):
    wavfile.write(name + ".wav", R, (np.clip(x, -1, 1) * 32767).astype("int16"))


save("instrumental", a)
mix = 0.923 * np.tanh(a * 1.17 + filt(fx.T, 11000).T * 1.32)
mix[-18000:] *= np.linspace(1, 0, 18000)[:, None]
save("master", mix)
