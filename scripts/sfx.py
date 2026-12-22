"""Keyform sound design. Use command -h for the input and output contracts."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sound import bank, prepare, render  # noqa: E402
from sound.audition import compare, library, variants  # noqa: E402
from sound.catalog import RECIPES  # noqa: E402
from sound.engine import save_json  # noqa: E402
from sound.review import inspect_file  # noqa: E402
from sound.sources import convert, find, generate  # noqa: E402

CARDS = RECIPES


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list", help="Search effects and recordings")
    listing.add_argument("search", nargs="?", default="")
    details = sub.add_parser("show", help="Display a recipe, checks and two cue variations")
    details.add_argument("effect", choices=CARDS)
    for name, help_text in [
        ("plan", "Resolve motion tracks and frame times into OUTPUT/cues.json"),
        ("render", "Render a cue sheet, review and full-length stems to OUTPUT"),
        ("compare", "Compare a JSON array of 2–24 cues, all at zero"),
    ]:
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("input", type=Path)
        cmd.add_argument("output", type=Path)
        cmd.add_argument(
            "--assets", type=Path, help="Local asset root, defaults to the input folder"
        )
    audition = sub.add_parser("audition", help="Build matched takes and an audition reel")
    audition.add_argument("effect", choices=CARDS)
    audition.add_argument("output", type=Path)
    audition.add_argument("--takes", type=int, default=3)
    audition.add_argument("--seed", type=int, default=41)
    meter = sub.add_parser("inspect", help="Decode and meter an audio file or movie with FFmpeg")
    meter.add_argument("input", type=Path)
    meter.add_argument("--reference", type=Path, help="Check for delay against the original score")
    meter.add_argument("--report", type=Path)
    scan = sub.add_parser("find", help="Search a local recording folder by filename")
    scan.add_argument("folder", type=Path)
    scan.add_argument("search", nargs="?", default="")
    ingest = sub.add_parser("import", help="Convert local audio to WAV and save source metadata")
    ingest.add_argument("input", type=Path)
    ingest.add_argument("output", type=Path)
    for key in ("source", "credit", "license"):
        ingest.add_argument("--" + key, required=True)
    ai = sub.add_parser(
        "generate", help="Explicit paid ElevenLabs request. Render never calls this"
    )
    ai.add_argument("prompt")
    ai.add_argument("output", type=Path)
    ai.add_argument("--duration", type=float, required=True)
    ai.add_argument(
        "--allow-paid",
        action="store_true",
        help="Authorize sending this prompt and spending credits",
    )
    build = sub.add_parser(
        "library", help="Index the bundled WAVs and build the offline player in the specified folder"
    )
    build.add_argument("output", type=Path)
    return cli


def main(args):
    command = args.command
    if command == "list":
        for key, card in CARDS.items():
            terms = " ".join((key, card.title, card.group, card.use, card.build)).casefold()
            if args.search.casefold() in terms:
                print(f"{key:12} {card.group:12} {card.use}")
    elif command == "show":
        card = CARDS[args.effect]
        print(card.title, card.use, card.build, card.check, sep="\n")
        for cue in variants(args.effect, 2):
            name = bank.key(cue)
            print(name, bank.manifest()["takes"][name]["label"])
            for credit in bank.sources(name):
                print("  ", credit["credit"], credit["license"], credit["source"])
            print(json.dumps(cue))
    elif command == "audition":
        compare(variants(args.effect, args.takes, args.seed), ROOT / "sound", args.output)
        print(args.output / "audition.wav", args.output / "takes.json")
    elif command in ("plan", "render", "compare"):
        outputs = ("takes.json",) if command == "compare" else ("cues.json", "review.json")
        if args.input.resolve() in {(args.output / name).resolve() for name in outputs}:
            raise ValueError("Output would overwrite your sheet. Choose a new folder")
        data, base = read(args.input), args.assets or args.input.parent
        if command == "plan":
            plan = prepare(data, base)
            args.output.mkdir(parents=True, exist_ok=True)
            save_json(args.output / "cues.json", plan)
            print(len(plan["cues"]), "cues", args.output / "cues.json")
        elif command == "render":
            result = render(data, args.output, base)
            print(args.output / "score.wav", result.get("ebu"), result["warnings"])
        else:
            compare(data, base, args.output)
            print(args.output / "audition.wav", args.output / "takes.json")
    elif command == "inspect":
        report = inspect_file(args.input, args.reference)
        print(json.dumps(report, indent=2))
        if args.report:
            save_json(args.report, report)
    elif command == "find":
        for name in find(args.folder, args.search):
            print(name)
    elif command == "import":
        print(
            json.dumps(
                convert(
                    args.input,
                    args.output,
                    source=args.source,
                    credit=args.credit,
                    license=args.license,
                )
            )
        )
    elif command == "generate":
        print(
            json.dumps(
                generate(args.prompt, args.duration, args.output, allow_paid=args.allow_paid)
            )
        )
    elif command == "library":
        print(len(library(args.output)), "reference pairs written to", args.output)


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    cli = parser()
    try:
        main(cli.parse_args())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        cli.error(str(error))
