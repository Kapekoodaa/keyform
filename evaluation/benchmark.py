"""Generate paired trials and aggregate blinded human assessments."""

from pathlib import Path
import argparse, random, json, statistics, shutil, itertools

BRIEFS = Path(__file__).with_name("briefs.txt").read_text().splitlines()
WEIGHTS = dict(
    originality=20,
    composition=15,
    motion=15,
    story=15,
    polish=10,
    accuracy=10,
    sound=5,
    technical=10,
)


def write(path, d):
    path.write_text(json.dumps(d, indent=2, ensure_ascii=False))


def plan(out, models, candidate):
    out.mkdir(parents=True, exist_ok=False)
    runs = []
    for model, rev, i, trial in itertools.product(
        models, ["0433fd8", candidate], range(30), range(3)
    ):
        runs.append(
            dict(
                model=model,
                revision=rev,
                brief=i + 1,
                trial=trial + 1,
                prompt=BRIEFS[i],
            )
        )
    random.SystemRandom().shuffle(runs)
    write(out / "private.json", runs)
    for i, r in enumerate(runs):
        folder = out / f"{i:04}"
        folder.mkdir()
        (folder / "prompt.txt").write_text(r["prompt"])


def blind(out, runs):
    target = out / "blind"
    target.mkdir()
    forms = {}
    for i, r in enumerate(runs):
        folder = out / f"{i:04}"
        src = folder / "master.mp4"
        if src.exists():
            shutil.copyfile(src, target / f"{i:04}.mp4")
        elif not (folder / "failed.txt").exists():
            raise ValueError(f"Incomplete run {i}")
        forms[f"{i:04}"] = dict(
            prompt=r["prompt"],
            valid=src.exists(),
            accepted=None,
            copied=None,
            scores=dict.fromkeys(WEIGHTS),
            evidence=[],
        )
    write(target / "scores.json", forms)


def score(out, runs):
    forms = json.loads((out / "blind/scores.json").read_text())
    for model, rev in sorted(set((r["model"], r["revision"]) for r in runs)):
        valid = accepted = copied = 0
        values = []
        flagship = []
        for i, r in enumerate(runs):
            if (r["model"], r["revision"]) != (model, rev):
                continue
            f = forms[f"{i:04}"]
            total = 0
            if f["valid"]:
                if not all(type(f[k]) == bool for k in ("accepted", "copied")):
                    raise ValueError(f"Incomplete verdict {i}")
                valid += 1
                accepted += int(f["accepted"] and not f["copied"])
                copied += f["copied"]
                weights = {
                    k: v
                    for k, v in WEIGHTS.items()
                    if k != "sound" or f["scores"][k] is not None
                }
                for k in weights:
                    x = f["scores"][k]
                    if type(x) not in (int, float) or not 0 <= x <= 10:
                        raise ValueError(f"Invalid {k} for {i}")
                    total += x * weights[k]
                total /= sum(weights.values())
                if total < 10 and not f["evidence"]:
                    raise ValueError(f"Missing timestamped evidence {i}")
            values.append(total)
            if r["brief"] <= 12:
                flagship.append(total)
        med = statistics.median(values)
        hero = statistics.median(flagship)
        print(
            model,
            rev,
            dict(
                valid=valid,
                accepted=accepted,
                copied=copied,
                median=med,
                flagship=hero,
                passed=len(values) == valid == 90
                and accepted >= 86
                and not copied
                and med >= 8.5
                and hero >= 9,
            ),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["plan", "blind", "score"])
    p.add_argument("out", type=Path)
    p.add_argument("--models", nargs="+")
    p.add_argument("--candidate")
    args = p.parse_args()
    if args.stage == "plan":
        if not args.models or not args.candidate:
            p.error("Supply --models and --candidate")
        plan(args.out, args.models, args.candidate)
    else:
        runs = json.loads((args.out / "private.json").read_text())
        (blind if args.stage == "blind" else score)(args.out, runs)
