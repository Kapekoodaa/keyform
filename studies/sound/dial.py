"""Follow a physical dial with seven individually timed library contacts."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from sound import render  # noqa: E402

FPS = 60
# The knob moves quickly, then slows into the last detent.
TEETH = [(8, 0.53), (12, 0.48), (15, 0.41), (18, 0.42), (22, 0.53), (28, 0.63), (37, 0.88)]


def build(out):
    cues = []
    for i, (frame, force) in enumerate(TEETH):
        # Keep the contact consistent. The last notch has a separate, heavier stop.
        cues.append(
            dict(
                id=f"tooth-{i + 1}",
                effect="snap",
                take="a",
                frame=frame,
                duration=0.052,
                intensity=force,
                pitch=-2 + (i % 3 - 1) * 0.45,
                lowpass=5800,
                stem="foley",
            )
        )
    cues.append(dict(id="stop", effect="dock", frame=TEETH[-1][0], weight=0.73, stem="accents"))
    return render(dict(seconds=1.2, fps=FPS, cues=cues), out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    build(cli.parse_args().output)
