"""Generate reproducible variations, level-matched comparisons and offline previews."""

import json
from pathlib import Path
from shutil import copyfile

import numpy as np
from scipy.ndimage import uniform_filter1d

from . import bank
from .catalog import RECIPES
from .dsp import SR, amp, filt, peak, write_wav
from .engine import mixdown, perform, save_json
from .review import db
from .sheet import asset, prepare


def variants(effect, count=3, seed=41):
    if not 2 <= count <= 12:
        raise ValueError("Choose 2–12 takes")
    if effect not in RECIPES:
        raise ValueError(f"Unknown effect {effect}")
    cues = []
    for i in range(count):
        options = {}
        if i > 1:
            rng = np.random.default_rng(seed + i)
            options = dict(
                weight=round(float(rng.uniform(0.15, 0.85)), 2),
                pitch=int(rng.choice([-5, -2, 2, 4])),
                room=round(float(rng.uniform(0.05, 0.34)), 2),
            )
        cues.append(dict(effect=effect, take="ab"[i % 2], at=0, seed=seed + i, **options))
    return cues


def energy(x):
    """Loudest 400 ms, with a bass rolloff and modest presence emphasis.

    This comparison heuristic also works for short taps below the EBU gate.
    """
    y = filt(x, 65, "highpass")
    y += 0.45 * filt(y, 1600, "highpass")
    window = int(0.4 * SR)
    return float(np.sqrt(uniform_filter1d(np.mean(y * y, axis=1), window, mode="constant").max()))


def compare(cues, base, out):
    if not isinstance(cues, list) or not 2 <= len(cues) <= 24:
        raise ValueError("Supply 2–24 comparison cues")
    # These are alternatives, so the same id can recur. Keep its random performance
    # fixed when comparing a change in EQ, room or material.
    resolved = [prepare(dict(seconds=120, cues=[cue]), base)["cues"][0] for cue in cues]
    if any(c["at"] != 0 for c in resolved):
        raise ValueError("Set all audition cues at zero")
    out = Path(out)
    targets = {(out / f"take-{i + 1:02d}.wav").resolve() for i in range(len(cues))}
    targets.add((out / "audition.wav").resolve())
    if any(asset(base, c["sample"]) in targets for c in resolved if "sample" in c):
        raise ValueError("Audition would overwrite a recording. Choose a new folder")
    takes = [perform(c, base) for c in resolved]
    if any(peak(x) < 1e-6 for x in takes):
        raise ValueError("Cannot match a silent take")
    levels = [energy(x) for x in takes]
    target = min(amp(-22), *(amp(-3) * level / peak(x) for x, level in zip(takes, levels)))
    out.mkdir(parents=True, exist_ok=True)
    gap = np.zeros((round(0.36 * SR), 2))
    reel, log = [gap], []
    sample = len(gap)
    for i, (cue, x, level) in enumerate(zip(resolved, takes, levels)):
        gain = target / level
        audio = x * gain
        filename = f"take-{i + 1:02d}.wav"
        write_wav(out / filename, audio)
        log.append(dict(filename=filename, start=sample / SR, match_db=db(gain), cue=cue))
        reel.extend([audio, gap])
        sample += len(audio) + len(gap)
    write_wav(out / "audition.wav", np.concatenate(reel))
    save_json(out / "takes.json", log)
    return log


def preview(audio, filename, label, cue, sources):
    # Peak bins work on file:// without fetching binary audio with JavaScript.
    envelope = np.max(np.abs(audio), axis=1)
    maximum = peak(audio)
    waveform = [
        round(100 * (float(p.max()) / maximum) ** 0.63) for p in np.array_split(envelope, 192)
    ]
    return dict(
        file=filename,
        label=label,
        sources=[{k: row[k] for k in ("title", "source", "credit", "license")} for row in sources],
        cue=cue,
        seconds=round(len(audio) / SR, 3),
        waveform=waveform,
        peak=db(maximum),
        energy=db(energy(audio)),
    )


def library(out):
    """Index the distributed masters and copy them unchanged for a separate offline library."""
    out = Path(out)
    (out / "library").mkdir(exist_ok=True, parents=True)
    data = []
    base = Path(__file__).resolve().parent
    for effect, recipe in RECIPES.items():
        takes = []
        for label, cue in zip("ab", variants(effect, 2)):
            plan = prepare(dict(seconds=120, cues=[cue]), base)
            audio = perform(plan["cues"][0], base)
            filename = f"library/{effect}-{label}.wav"
            name = bank.key(plan["cues"][0])
            master = bank.manifest()["takes"][name]
            if (out / filename).resolve() != (base / filename).resolve():
                copyfile(base / filename, out / filename)
            takes.append(preview(audio, filename, master["label"], cue, bank.sources(name)))
        data.append(
            dict(
                key=effect,
                group=recipe.group,
                title=recipe.title,
                use=recipe.use,
                build=recipe.build,
                check=recipe.check,
                takes=takes,
            )
        )
    sheet = json.loads((base / "product.json").read_text(encoding="utf-8"))
    audio, _, _ = mixdown(prepare(sheet, base), base, meter=False)
    write_wav(out / "product.wav", audio)
    demo = preview(audio, "product.wav", "Product sequence", sheet, [])
    if out.resolve() != base:
        for filename in ("index.html", "player.js", "player.css", "product.json", "bank.json"):
            copyfile(base / filename, out / filename)
    (out / "library.js").write_text(
        "const collection = "
        + json.dumps(dict(cards=data, demo=demo), ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    return data
