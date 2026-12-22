"""Deterministic stereo rendering, stems and an editable handoff."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from . import bank
from .dsp import (
    SR,
    amp,
    compress,
    fade,
    filt,
    grains,
    peak,
    read_wav,
    space,
    stereo,
    write_wav,
)
from .motion import number
from .review import (
    analyze,
    brightness,
    db,
    dialogue_gain,
    loudness,
    mask_windows,
    oversampled_peak,
)
from .sheet import asset, prepare
from .voices import SYNTH, Voice


def save_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def perform(cue, base):
    """Render one resolved cue. Samples retain their recorded dynamics and level."""
    rng = np.random.default_rng(cue["seed"])
    if "sample" in cue:
        x = read_wav(
            asset(base, cue["sample"]),
            **{k: cue[k] for k in ("trim", "pitch", "reverse", "duration", "granular") if k in cue},
        )
        if cue.get("granular"):
            x = grains(rng, x, round(SR * cue.get("duration", len(x) / SR)))
        x = fade(x)
    elif cue["engine"] == "synth":
        x = Voice(cue, rng).render()
        x = fade(filt(x, 26, "highpass"), 0.00018, min(0.025, cue["duration"] * 0.09))
        x *= amp(SYNTH[cue["effect"]][1]) / max(peak(x), 1e-8)
    else:
        x = bank.playback(cue)
    if "highpass" in cue:
        x = filt(x, cue["highpass"], "highpass")
    if "lowpass" in cue:
        x = filt(x, cue["lowpass"])
    if cue.get("drive"):
        drive = 1 + 8 * cue["drive"]
        x = np.tanh(x * drive) / np.sqrt(drive)
    distance = cue.get("distance", 0)
    if "path" in cue:
        t = np.arange(len(x)) / SR
        times, *curves = np.asarray(cue["path"]).T
        pan, velocity, attack, *depth = [np.interp(t, times, c) for c in curves]
        if depth:
            distance = depth[0]
        if x.ndim == 2:
            velocity, attack = velocity[:, None], attack[:, None]
        dark = filt(x, 675)
        x = (dark + (x - dark) * (0.22 + 0.78 * velocity)) * velocity**0.72 * (1 + 0.26 * attack)
    else:
        pan = cue.get("pan", 0)
        if "pan_end" in cue:
            u = np.linspace(0, 1, len(x))
            pan = pan + (cue["pan_end"] - pan) * u**2 * (3 - 2 * u)
    x = stereo(x, pan)
    x *= cue.get("intensity", 0.7) / 0.7 * amp(cue.get("gain_db", 0))
    if cue.get("compress"):
        x = compress(x, cue["compress"])
    return space(x, rng, cue.get("room", 0), distance, cue.get("delay", 0))


def place(bus, at, x, loop):
    """Wrap effect returns for a loop, otherwise ramp only a cut tail."""
    start = round(at * SR)
    n = len(bus) - start
    cut = not loop and len(x) > n
    if cut:
        fade(x[:n], 0, 0.012)
    bus[start : start + len(x)] += x[:n]
    if loop:
        for i in range(n, len(x), len(bus)):
            bus[: len(x) - i] += x[i : i + len(bus)]
    return cut


def mixdown(plan, base=Path("."), *, meter=True):
    """Render a prepared sheet once. The delivered stems sum to the stereo mix."""
    n = round(plan["seconds"] * SR)
    stems = {name: np.zeros((n, 2)) for name in sorted({c["stem"] for c in plan["cues"]})}
    settings = plan["mix"]
    warnings, log, repeats, sources, masters = [], [], {}, {}, {}
    for cue in plan["cues"]:
        x = perform(cue, base)
        name = cue.get("effect", cue.get("sample"))
        at = cue["at"]
        ident = cue["id"]
        recent = [t for t in repeats.get(name, []) if at - t < 1]
        if len(recent) == 4:
            warnings.append(f"{ident}: audition repeated {name} cues near {at:.3f}s")
        repeats[name] = recent + [at]
        if "sample" in cue and name not in sources:
            sources[name] = {k: cue[k] for k in ("source", "license", "credit")}
            sources[name]["sha256"] = sha256(asset(base, name).read_bytes()).hexdigest()
        if cue.get("engine") == "library":
            key = bank.key(cue)
            if key not in masters:
                take = bank.manifest()["takes"][key]
                masters[key] = dict(
                    file=f"library/{key}.wav", sha256=take["sha256"], sources=bank.sources(key)
                )
        amplitude = np.max(np.abs(x), axis=1)
        cue_peak = float(amplitude.max())
        high_band = brightness(x)
        if cue_peak > amp(-30) and high_band > -7:
            warnings.append(f"{ident}: check bright attack at {at:.3f}s")
        audible = np.flatnonzero(amplitude > max(cue_peak * 0.04, 0.00001))
        onset = int(audible[0]) if len(audible) else None
        if onset is None and cue.get("intensity") != 0:
            warnings.append(f"{ident}: check silent cue")
        if "sample" in cue and onset is not None and onset > 0.05 * SR:
            warnings.append(f"{ident}: check {onset / SR:.3f}s lead-in against picture")
        cut = place(stems[cue["stem"]], at, x, plan["loop"])
        if cut and peak(x[n - round(at * SR) :]) > amp(-54):
            warnings.append(f"{ident}: audible tail extends past end")
        log.append(
            dict(
                id=ident,
                source=name,
                engine=cue.get("engine", "sample"),
                **({"master": bank.key(cue)} if cue.get("engine") == "library" else {}),
                at=at,
                frame=round(at * plan["fps"], 4),
                sample=round(at * SR),
                pre_mix_peak_dbfs=db(cue_peak),
                high_band_db=high_band,
                onset_seconds=None if onset is None else round(at + onset / SR, 6),
                peak_seconds=round(at + int(np.argmax(amplitude)) / SR, 6),
                end_seconds=round(at + len(x) / SR, 6),
                cut=cut,
            )
        )
    for name, bus in stems.items():
        bus *= amp(settings.get(name, 0))
    voice = stems.get("dialogue")
    if voice is not None and settings.get("duck_db"):
        gain = dialogue_gain(voice, settings["duck_db"])
        for name, bus in stems.items():
            if name != "dialogue":
                bus *= gain
    total = sum(stems.values(), start=np.zeros((n, 2)))
    risks = mask_windows(voice, total - voice) if voice is not None else []
    if risks:
        warnings.append("Check dialogue against overlapping 500–4000 Hz energy")
    gain = 1
    if "target_lufs" in settings:
        reading = loudness(total)
        if not reading or reading["integrated_lufs"] is None:
            raise ValueError("A loudness target needs FFmpeg and measurable, gated audio")
        gain = amp(settings["target_lufs"] - reading["integrated_lufs"])
    # Attenuate all tracks together. Preserve transients, relative gain and cancellation.
    mix_peak = oversampled_peak(total)
    max_peak = max(mix_peak, max(map(peak, stems.values()), default=0))
    allowed = amp(settings.get("ceiling_db", -2)) / max(max_peak, 1e-12)
    if gain > allowed and "target_lufs" in settings:
        warnings.append("Peak ceiling limits requested loudness")
    gain = min(gain, allowed)
    for bus in stems.values():
        bus *= gain
    total *= gain
    stats = analyze(total, meter=meter, peak_estimate=mix_peak * gain)
    stats["warnings"].extend(warnings)
    stats.update(
        gain_db=db(gain),
        events=log,
        sources=sources,
        masters=masters,
        masking_seconds=risks,
        stems=list(stems),
    )
    return total, stems, stats


def render(sheet, out, base=Path("."), *, meter=True, stems=True, filename="score.wav"):
    plan = prepare(sheet, base)
    out = Path(out)
    targets = {(out / filename).resolve()}
    if stems:
        targets.update((out / "stems" / f"{c['stem']}.wav").resolve() for c in plan["cues"])
    for cue in plan["cues"]:
        if "sample" in cue and asset(base, cue["sample"]) in targets:
            raise ValueError("Output would overwrite a source recording. Choose a new folder")
    mix, buses, report = mixdown(plan, base, meter=meter)
    out.mkdir(parents=True, exist_ok=True)
    save_json(out / "cues.json", plan)
    save_json(out / "review.json", report)
    write_wav(out / filename, mix)
    if stems:
        for name, bus in buses.items():
            (out / "stems").mkdir(exist_ok=True)
            write_wav(out / "stems" / f"{name}.wav", bus)
    return report


class Score:
    """Small Python authoring API. The same sheet also works with the CLI."""

    def __init__(self, seconds, **settings):
        self.sheet = dict(seconds=seconds, cues=[], **settings)

    def add(self, effect, **params):
        self.sheet["cues"].append(dict(effect=effect, **params))
        return self

    def whoosh(self, **params):
        return self.add("whoosh", **params)

    def impact(self, **params):
        return self.add("impact", **params)

    def follow(self, ident, position, first_frame, last_frame, **params):
        """Sample the renderer's normalized (x, y[, depth]) at inclusive frame times."""
        fps = number(self.sheet.get("fps", 60), 1, 480, "fps")
        if (
            type(first_frame) is not int
            or type(last_frame) is not int
            or not 0 <= first_frame < last_frame <= self.sheet["seconds"] * fps + 1e-8
        ):
            raise ValueError("Provide two ordered frame indices within the score")
        points = []
        for i in range(first_frame, last_frame + 1):
            t = min(self.sheet["seconds"], i / fps)
            points.append([t, *position(t)])
        self.sheet.setdefault("tracks", []).append(dict(id=ident, points=points, **params))
        return self

    def render(self, out, base=Path("."), **options):
        return render(self.sheet, out, base, **options)
