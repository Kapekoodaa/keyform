"""Exercise every lookup and verify local skill, guide and sound-library links."""

import contextlib
import io
import re
from unittest.mock import patch

import atlas

ROOT = atlas.base.parents[1]
count = 0
for group in atlas.groups:
    for key in atlas.read(group):
        with patch("sys.argv", ["atlas.py", "--" + group[:-1], key]):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                atlas.main()
        assert key in out.getvalue(), (group, key)
        if group == "effects":
            for take in "ab":
                path = ROOT / "sound" / "library" / f"{key}-{take}.wav"
                assert path.is_file(), path
        count += 1
print(count, "entries checked")

guides = [
    "README.md",
    "SKILL.md",
    "templates/forma/README.md",
    "templates/motion/README.md",
    "docs/motion-benchmark.md",
    "studies/atlas/README.md",
    "studies/sound/README.md",
    "studio/README.md",
    "sound/README.md",
    "sound/CREDITS.md",
    "sound/recordings/README.md",
]
for guide in [*(ROOT / name for name in guides), *(ROOT / "references").rglob("*.md")]:
    for link in re.findall(r"\]\(([^)]+)\)", guide.read_text(encoding="utf-8")):
        if "://" not in link:
            assert (guide.parent / link.split("#")[0]).exists(), (guide, link)
print("links checked")
