"""Build separate agent and optional legacy study archives from tracked files."""

from pathlib import Path
import subprocess, sys, zipfile, re

root = Path(__file__).resolve().parents[1]


def legacy(path):
    return (
        path.parts[0]
        in ("templates", "studies", "docs", "example", "evaluation", "tests")
        or path.name
        in (
            "start-motion.py",
            "start-forma.cjs",
            "test_studio.py",
            "coast.json",
            "transit.json",
            "check-atlas.py",
            "release.py",
        )
        or path == Path("README.md")
    )


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    files = [
        Path(n)
        for n in subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
        .decode()
        .split("\0")
        if n
    ]
    with zipfile.ZipFile(
        out / "Keyform-RC.zip", "w", zipfile.ZIP_DEFLATED
    ) as skill, zipfile.ZipFile(
        out / "Keyform-learning.zip", "w", zipfile.ZIP_DEFLATED
    ) as study:
        for path in files:
            if legacy(path):
                study.write(root / path, "keyform-learning/" + str(path))
                continue
            dst = "keyform/" + str(path)
            if path.suffix == ".md":
                content = (root / path).read_text()

                def link(m):
                    target = (root / path.parent / m[2].split("#")[0]).resolve()
                    if target.is_relative_to(root) and legacy(target.relative_to(root)):
                        return m[1] + " (learning archive)"
                    return m[0]

                content = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, content)
                if path == Path("studio/README.md"):
                    content = content.replace(
                        "studio/coast.json", "YOUR_EXISTING_BRIEF.json"
                    ).replace("python studio/test_studio.py\n", "")
                skill.writestr(dst, content)
            else:
                skill.write(root / path, dst)
        skill.write(root / "production/README.md", "keyform/README.md")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
