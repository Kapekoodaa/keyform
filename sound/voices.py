"""Original procedural sources. Each function returns a dry mono gesture."""

from math import pi

import numpy as np

from .dsp import SR, add, clock, fade, filt, grains, modes, noise, tone

# Opt-in procedural voices and their original duration and peak defaults.
SYNTH = {
    "tap": (0.13, -13),
    "toggle": (0.18, -12),
    "select": (0.24, -14),
    "confirm": (0.49, -13),
    "error": (0.36, -14),
    "shutter": (0.29, -10),
    "key": (0.16, -14),
    "stamp": (0.31, -8),
    "stretch": (0.62, -12),
    "scatter": (0.78, -12),
    "whoosh": (0.56, -11),
    "whip": (0.32, -9),
    "reverse": (0.68, -11),
    "suction": (0.48, -11),
    "dissolve": (1.05, -14),
    "impact": (0.9, -6),
    "sub": (1.05, -7),
    "riser": (1.55, -10),
    "tension": (2.2, -13),
    "bloom": (1.75, -10),
    "glass": (0.89, -12),
    "wood": (0.29, -10),
    "metal": (1.15, -12),
    "rubber": (0.36, -10),
    "ceramic": (0.64, -11),
    "paper": (0.68, -11),
    "fabric": (0.74, -12),
    "glitch": (0.31, -14),
    "scan": (0.64, -14),
    "grain": (1.08, -12),
    "stream": (0.98, -14),
    "drop": (0.42, -12),
    "wind": (2.4, -14),
    "breath": (1.12, -14),
    "tide": (2.55, -11),
    "resonance": (1.85, -12),
    "resolve": (1.36, -11),
    "signature": (1.26, -11),
    "room": (2.4, -21),
    "rain": (2.2, -16),
    "distant": (2.15, -15),
}

# A contact is a short excitation plus independently damped resonant modes.
# center Hz, noise band, tip strength, (ratio, level, seconds to 1/e)
MATERIALS = {
    "felt": (162, (100, 710), 0.79, [(1, 1, 0.034), (1.87, 0.35, 0.016), (3.4, 0.14, 0.01)]),
    "plastic": (485, (480, 3600), 0.73, [(1, 1, 0.012), (1.7, 0.52, 0.009), (3.86, 0.31, 0.004)]),
    "wood": (
        309,
        (160, 3400),
        0.91,
        [
            (1, 0.74, 0.022),
            (1.43, 0.43, 0.024),
            (2.47, 0.63, 0.015),
            (3.18, 0.41, 0.011),
            (6.1, 0.28, 0.006),
        ],
    ),
    "soft_glass": (
        696,
        (600, 2800),
        0.46,
        [(1, 1, 0.106), (2.82, 0.43, 0.077), (4.33, 0.17, 0.032)],
    ),
    "glass": (
        1230,
        (2000, 9000),
        0.38,
        [(1, 1, 0.18), (2.69, 0.43, 0.118), (4.97, 0.23, 0.065), (7.2, 0.08, 0.036)],
    ),
    "metal": (
        526,
        (1100, 9400),
        0.82,
        [
            (1, 0.65, 0.154),
            (1.014, 0.42, 0.16),
            (1.67, 0.4, 0.103),
            (2.61, 0.65, 0.115),
            (4.09, 0.44, 0.1),
            (6.73, 0.37, 0.08),
            (9.5, 0.27, 0.046),
        ],
    ),
    "ceramic": (
        845,
        (750, 5100),
        0.48,
        [(1, 1, 0.089), (1.77, 0.39, 0.061), (3.22, 0.58, 0.048), (4.85, 0.17, 0.02)],
    ),
    "rubber": (148, (120, 1160), 0.65, [(1, 1, 0.036), (2.15, 0.41, 0.027), (3.9, 0.13, 0.021)]),
}

PLUCK = [(1, 1, 0.14), (2.002, 0.32, 0.073), (3.01, 0.13, 0.04), (5.02, 0.07, 0.018)]


def swell(u, center=0.5, power=2):
    """Asymmetric half-cosines meeting at the specified peak."""
    phase = np.where(u < center, u / center, 1 + (u - center) / (1 - center))
    return np.sin(pi * 0.5 * phase.clip(0, 2)).clip(0, 1) ** power


def drift(rng, u, count):
    """Slow random articulation with smooth inflections."""
    return np.interp(u, np.linspace(0, 1, count), rng.uniform(0.25, 1, count))


class Voice:
    def __init__(self, cue, rng):
        self.cue, self.rng = cue, rng
        self.d = cue["duration"]
        self.t = clock(self.d)
        self.u = self.t / self.d
        self.pitch = 2 ** (cue.get("pitch", 0) / 12)
        self.weight = cue.get("weight", 0.5)
        self.scale = self.pitch * 2 ** (0.85 - 1.7 * self.weight)
        self.force = cue.get("intensity", 0.7)
        self.ring = 0.2 + 1.6 * cue.get("resonance", 0.5)

    def air(self, lo, hi, t=None):
        factor = np.clip(self.scale**0.6, 0.48, 2)
        return noise(
            self.rng, len(self.t if t is None else t), lo * factor, min(hi * factor, 20500)
        )

    def strike(self, material, ratio=1, length=None):
        freq, band, gain, partials = MATERIALS[material]
        t = self.t if length is None else clock(length)
        scale = self.scale * ratio * self.rng.uniform(0.964, 1.036)
        warp = (
            0.77
            if material == "rubber"
            else 0.042
            if material in ("felt", "wood", "plastic")
            else 0.001
        )
        body = modes(t, freq * scale, partials, self.ring * (0.76 + self.weight * 0.48), warp)
        tip = self.air(*band, t) * np.exp(-t / (0.0022 + 0.0027 * self.weight))
        body += tip * gain * (0.56 + 0.75 * self.force)
        body += 0.18 * self.air(195, 850, t) * np.exp(-t / 0.013)
        if material in ("wood", "plastic"):
            # The surface and case answer a little later than the tip.
            shell = self.air(185, 720, t) * np.exp(-t / 0.019)
            add(body, 0.0028, shell, 0.64 if material == "wood" else 0.28)
            rasp = self.air(1760, 9600, t) * np.exp(-t / 0.00167)
            add(body, 0.0006, rasp, 0.91)
            add(body, 0.006, rasp, 0.34)
        if material in ("metal", "glass", "ceramic"):
            # Off-axis modes split with imperfect rim geometry. Avoid a pure bell tone.
            for _ in range(9 if material == "metal" else 4):
                f = freq * scale * self.rng.uniform(1.23, 8.6)
                if f < 19000:
                    decay = self.rng.uniform(0.016, 0.093) * self.ring
                    body += 0.22 * tone(t, f, self.rng.uniform(0, 2 * pi)) * np.exp(-t / decay)
            if material == "metal":
                grit = self.air(1430, 8760, t) * np.exp(-t / 0.018)
                add(body, 0.006, grit, 0.42)
                add(body, 0.029, grit, 0.16)
        return fade(body, 0.00052 - self.force * 0.00034)

    def contact(self, name):
        t = self.t
        if name == "tap":
            return self.strike("plastic", 0.85) * 0.68 + self.strike("felt", 1.25)
        if name == "toggle":
            x = self.strike("metal", 2) * np.exp(-t / 0.008) * 0.54
            add(x, 0.034, self.strike("plastic", 0.75), 0.92)
            return x
        if name == "shutter":
            x = self.strike("plastic", 1.2) + 0.36 * self.air(550, 5500) * swell(t / 0.038)
            add(x, 0.021, self.strike("wood", 0.87), 0.87)
            add(x, 0.084, self.strike("plastic", 1.71), 0.53)
            add(x, 0.101, self.strike("felt", 1.62), 0.47)
            return x
        if name == "key":
            x = self.strike("plastic", self.rng.uniform(1.48, 1.86))
            x += 0.81 * self.air(2400, 10800) * np.exp(-t / 0.006)
            add(x, 0.006, self.strike("wood", 0.82), 0.59)
            add(x, self.rng.uniform(0.046, 0.09), self.strike("plastic", 2.26), 0.38)
            return x
        if name == "stamp":
            x = self.strike("wood", 0.47) + self.strike("felt", 0.81)
            x += 0.43 * self.air(480, 4800) * np.exp(-t / 0.014)
            add(x, 0.013, self.strike("wood", 0.58), 0.46)
            return x
        if name == "impact":
            x = self.strike(self.cue.get("material", "wood"), 0.88)
            add(x, 0.005, self.strike("felt", 0.63), 0.73)
            add(x, 0.014, self.bass(), 0.35 + 1.24 * self.weight)
            add(x, 0.019, self.air(115, 690) * np.exp(-t / 0.083), 0.32 * self.weight)
            return x
        x = self.strike(name)
        if name == "rubber":
            x += 0.23 * tone(t, self.scale * (645 + 205 * np.sin(64 * t))) * swell(t / 0.076)
        elif name == "ceramic":
            add(x, 0.018, self.strike("ceramic", 1.23), 0.27)
        return x

    def bass(self):
        t = self.t
        body = modes(
            t,
            max(32, 54 * self.scale),
            [(1, 1, 0.188), (2.004, 0.35, 0.12), (3.01, 0.141, 0.099)],
            self.ring,
            2.14,
        )
        return fade(body + 0.186 * self.air(59, 182) * np.exp(-t / 0.076), 0.003, 0.03)

    def notes(self, name):
        t, d = self.t, self.d
        x = np.zeros_like(t)
        # Relative onset, frequency, level, decay multiplier. Preserve pitch across takes.
        patterns = {
            "select": [(0, 695, 0.72, 0.29), (0.067, 1042.5, 0.35, 0.26)],
            "confirm": [(0, 523.25, 0.75, 0.39), (0.24, 784, 0.8, 0.59)],
            "error": [(0, 329.63, 1, 0.27), (0.41, 246.94, 0.94, 0.34)],
            "signature": [
                (0, 440, 0.85, 0.93),
                (0.145, 659.26, 0.63, 0.76),
                (0.34, 587.33, 0.91, 1.33),
                (0.36, 293.665, 0.56, 1.47),
            ],
            "resolve": [
                (0, 220, 0.88, 2.87),
                (0, 587.33, 0.61, 0.81),
                (0.26, 554.37, 0.59, 1.49),
                (0.28, 329.63, 0.54, 1.57),
            ],
        }
        for u, f, level, decay in patterns[name]:
            strike = modes(t, f * self.pitch, PLUCK, self.ring * decay, 0.007)
            if name == "error":
                strike *= 0.84 + 0.16 * tone(t, 56)
            add(x, d * u, fade(strike, self.rng.uniform(0.002, 0.005)), level)
        if name == "select":
            x += self.strike("felt", 1.48) * 0.68
        return x

    def air_move(self, name):
        t, u = self.t, self.u
        low, mid, high = self.air(86, 386), self.air(440, 1210), self.air(1700, 6100)
        if name == "reverse":
            return (
                self.strike("soft_glass", 0.53)[::-1] * 0.6
                + (low + 0.53 * mid + 0.16 * high) * u**3
            )
        if name == "suction":
            x = (1 - u) * mid + u * low + 0.18 * high
            x += 0.52 * tone(t, self.scale * (70 + 360 * (1 - u) ** 2))
            add(x, self.d * 0.91, self.strike("felt"), 1.24)
            return x * swell(u, 0.89, 2.6)
        if name == "whip":
            wake = (low + mid * 0.36) * swell(u, 0.57, 2.8)
            ridge = tone(t, self.scale * (185 + 320 * (1 - u))) * 0.33
            return wake + (high * 0.55 + mid + ridge) * swell(u, 0.46, 16)
        character = self.cue.get("character", "silky")
        core, edge, power = {
            "silky": (0.42, 0.091, 2.5),
            "dry": (0.91, 0.27, 4),
            "deep": (0.22, 0.04, 1.75),
        }[character]
        # With path automation, measured velocity supplies the envelope.
        if "path" in self.cue:
            return low + core * mid + edge * high
        return (
            low * swell(u, 0.55, power)
            + mid * core * swell(u, 0.46, power + 1)
            + high * edge * swell(u, 0.4, power + 3)
        )

    def friction(self, name):
        t, u, rng = self.t, self.u, self.rng
        roughness = drift(rng, u, int(150 * self.d) + 2)
        if name == "stretch":
            hz = 184 + 212 * u**1.5 + 65 * swell(u, 0.78, 14) - 114 * u**9
            x = tone(t, self.scale * hz, 0.5 * tone(t, 17))
            x += 0.5 * self.air(490, 1970) * roughness
            return x * swell(u, 0.77, 1.4)
        if name == "fabric":
            x = self.air(214, 770) + 0.26 * self.air(970, 3600)
            weave = 0.32 + 0.65 * roughness + 0.15 * tone(t, 75 + 40 * np.sin(t * 11))
            return x * weave * (swell(u, 0.29, 6) + 0.53 * swell(u, 0.69, 8))
        x = (self.air(420, 2300) + 0.52 * self.air(3200, 10400)) * roughness * swell(u, 0.41)
        for _ in range(round(37 * self.d)):
            pos = rng.beta(2, 2)
            a = clock(rng.uniform(0.005, 0.024))
            snap = self.air(980, 7100, a) * np.exp(-a / 0.004)
            add(x, pos * self.d, fade(snap), rng.uniform(0.24, 1.37))
        add(x, 0.83 * self.d, self.strike("felt", 2.24), 0.83)
        return x

    def particles(self, name):
        u, rng = self.u, self.rng
        if name == "dissolve":
            src = self.strike("glass", 0.68, 0.47)
            x = grains(rng, src, len(u), 0.036, 0.58)
            return (x + 0.12 * self.air(650, 5400)) * swell(u) ** 0.65
        if name == "grain":
            src = self.air(430, 5260, clock(0.38)) * 0.39 + self.strike("wood", 1.61, 0.38)
            x = grains(rng, src, len(u), 0.016, 0.25) * 0.096
            for _ in range(round(69 * self.d)):
                a = clock(rng.uniform(0.006, 0.04))
                click = self.air(620, rng.uniform(1560, 7500), a) * np.exp(-a / 0.003)
                add(x, rng.uniform(0, self.d), fade(click), rng.uniform(0.11, 0.77))
            return x * swell(u, 0.38, 0.77)
        x = np.zeros_like(u)
        for i in range(round(28 * self.d)):
            pos = rng.uniform(0.01, 1) ** 1.5
            tick = self.strike("wood" if i % 3 else "plastic", rng.uniform(1.35, 3.21), 0.086)
            add(x, pos * self.d, tick * np.exp(-clock(0.086) * pos * 90), (1 - pos) ** 0.73)
        return x

    def digital(self, name):
        t, u, rng = self.t, self.u, self.rng
        if name == "scan":
            ridge = tone(t, self.pitch * (420 + 1470 * u))
            return (ridge * (0.53 + 0.34 * tone(t, 47)) + 0.38 * self.air(243, 980)) * swell(
                u, 0.53, 1
            )
        x = np.zeros_like(t)
        if name == "glitch":
            src = self.air(188, 4900, clock(0.06))
            for pos in [0, 0.13, 0.24, 0.45, 0.51, 0.67, 0.82]:
                j = rng.integers(3, 21)
                piece = np.repeat(src[::j], j)[: int(SR * rng.uniform(0.011, 0.047))]
                add(x, pos * self.d, fade(piece, 0.001, 0.003), rng.uniform(0.42, 1))
            return filt(x, 4800)
        for j in range(round(29 * self.d)):
            if j % 7 in (2, 6):
                continue
            f = rng.choice([330, 495, 660, 990, 1320]) * self.pitch
            packet = modes(clock(0.062), f, PLUCK, 0.056)
            add(x, j / 29, fade(packet, 0.001), rng.uniform(0.3, 0.92))
        return x

    def atmosphere(self, name):
        t, u, rng = self.t, self.u, self.rng
        low, high = self.air(55, 240), self.air(840, 6200)
        if name == "breath":
            throat = self.air(395, 1060) * swell(u, 0.54, 1.3)
            return (throat + 0.64 * high * swell(u, 0.73)) * (0.68 + 0.32 * drift(rng, u, 33))
        if name == "wind":
            x = low + 0.36 * self.air(320, 1190) * drift(rng, u, 13)
            for f in [392, 589, 784]:
                x += (
                    0.15
                    * tone(t, self.scale * f * (1 + 0.014 * np.sin(t * f / 97)))
                    * drift(rng, u, 7)
                )
            return x * drift(rng, u, 8) * swell(u, 0.43, 0.6)
        if name == "drop":
            x = high * np.exp(-t / 0.015) * 0.52
            bubble = tone(t, self.scale * (565 + 1260 * (1 - np.exp(-t / 0.051))))
            add(x, 0.009, fade(bubble * np.exp(-t / 0.038), 0.004), 1.16)
            return x
        if name == "room":
            x = low + 0.27 * self.air(190, 830) + 0.09 * high
            x += 0.21 * tone(t, self.scale * 116, 0.42 * tone(t, 0.84))
            return x * (0.88 + 0.12 * drift(rng, u, 9)) * swell(u, 0.48, 0.24)
        if name == "distant":
            x = 0.19 * low
            for p in [0.09, 0.26, 0.33, 0.61]:
                add(x, self.d * p, self.strike("metal", 0.29), rng.uniform(0.53, 1))
            x = filt(x, 630)
            return signal_wash(rng, x, 0.46) * swell(u, 0.41, 0.45)
        if name == "rain":
            x = 0.45 * self.air(450, 3210) + high * 0.31
            for _ in range(round(103 * self.d)):
                droplet = self.strike("plastic", rng.uniform(0.53, 2.81), 0.057)
                add(x, rng.uniform(0, self.d), droplet, rng.uniform(0.14, 0.87))
            return x * swell(u, 0.55, 0.29)
        x = 0.96 * low * swell(u, 0.31, 1.4) + 0.51 * self.air(194, 840) * swell(u, 0.42)
        foam = high * (0.57 + 0.43 * drift(rng, u, 30))
        x += 0.61 * foam * swell(u, 0.54, 1.3)
        return x + self.particles("grain") * 0.43 * swell(u, 0.75, 4)

    def harmony(self, name):
        t, u, pitch = self.t, self.u, self.pitch
        if name == "riser":
            x = self.air(197, 1380) + self.air(1570, 6330) * u**2
            for j in [1, 1.5, 2.008, 3.01, 4.02]:
                x += tone(t, 110 * j * pitch * 2 ** (u * 1.54)) / j
            return x * u**1.82
        if name == "tension":
            x = tone(t, 109 * pitch) + 0.61 * tone(t, 110.54 * pitch) + 0.24 * tone(t, 227 * pitch)
            return (x + 0.54 * self.air(91, 370) * drift(self.rng, u, 12)) * swell(u, 0.65, 0.83)
        notes = (
            [110, 165, 220.14, 293.66, 493.88] if name == "bloom" else [146.83, 293.99, 441.3, 684]
        )
        x = np.zeros_like(t)
        for i, f in enumerate(notes):
            phase = (0.11 + i * 0.06) * tone(t, 0.64 + 0.12 * i, self.rng.uniform(0, 2 * pi))
            env = (1 - np.exp(-t / (0.094 + i * 0.028))) * np.exp(-u * (2.7 + 0.68 * i))
            add(x, i * 0.027, tone(t, f * pitch, phase) * env, 0.85**i)
        x += self.air(136, 910) * 0.087 * swell(u, 0.25)
        return x * np.clip((1 - u) * 5, 0, 1)

    def render(self):
        name = self.cue["effect"]
        if name in ("tap", "toggle", "shutter", "key", "stamp", "impact") or name in MATERIALS:
            return self.contact(name)
        if name in ("select", "confirm", "error", "signature", "resolve"):
            return self.notes(name)
        if name in ("whoosh", "whip", "reverse", "suction"):
            return self.air_move(name)
        if name in ("stretch", "fabric", "paper"):
            return self.friction(name)
        if name in ("scatter", "grain", "dissolve"):
            return self.particles(name)
        if name in ("scan", "stream", "glitch"):
            return self.digital(name)
        if name in ("breath", "wind", "drop", "room", "distant", "rain", "tide"):
            return self.atmosphere(name)
        if name == "sub":
            return self.bass()
        if name in ("bloom", "resonance", "tension", "riser"):
            return self.harmony(name)
        raise ValueError(f"No voice for {name}")


def signal_wash(rng, x, seconds):
    """Diffuse arrivals with no distinct dry source."""
    from scipy.signal import fftconvolve

    t = clock(seconds)
    ir = noise(rng, len(t), 120, 2500) * np.exp(-6 * t / seconds)
    return fftconvolve(x, ir / np.linalg.norm(ir))[: len(x)]
