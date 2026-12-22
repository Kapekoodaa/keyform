"""Create an isolated, editable project. Never merge with an existing folder."""

import argparse, shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = root / "templates" / "motion"
ap = argparse.ArgumentParser()
ap.add_argument("scene", choices=["bounce", "focus"])
ap.add_argument("directory", type=Path)
args = ap.parse_args()
out = args.directory.resolve()
if out.is_relative_to(src):
    ap.error("Choose a directory outside the motion template")
out.mkdir(parents=True, exist_ok=False)
files = [
    "render.py",
    "motion.py",
    "requirements.txt",
    "610.ttf",
    "Inter-license.txt",
    "README.md",
]
files += (
    ["460.ttf", "900.ttf", "bench.py", "music.py"]
    if args.scene == "bounce"
    else ["focus.py", "demo.py"]
)
for n in files:
    shutil.copy2(src / n, out / n)
shutil.copy2(src / (args.scene + ".json"), out / "brief.json")
print(
    f"Created {out}. Install requirements, then run python render.py board from there."
)
