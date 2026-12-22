"""Local media conversion and explicit, isolated hosted sound generation."""

import json
import os
import shutil
import subprocess
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

import numpy as np
from scipy.io import wavfile

from .dsp import SR, peak
from .engine import save_json
from .motion import number

AUDIO = (".aif", ".aiff", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav")
ENDPOINT = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"


def find(root, text):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Provide a sample folder")
    words = text.casefold().split()
    for path in sorted(root.rglob("*")):
        if (
            path.suffix.lower() not in AUDIO
            or not path.is_file()
            or not path.resolve().is_relative_to(root)
        ):
            continue
        name = path.relative_to(root).as_posix()
        if all(word in name.casefold() for word in words):
            yield name


def check_output(out):
    if not shutil.which("ffmpeg"):
        raise ValueError("Install FFmpeg to import audio")
    if out.suffix.lower() != ".wav":
        raise ValueError("Choose an output WAV filename")
    if out.exists() or out.with_suffix(".json").exists():
        raise ValueError("Choose a fresh filename for the WAV and provenance JSON")
    out.parent.mkdir(parents=True, exist_ok=True)


def convert(src, out, *, source, credit, license, generated=None):
    """Make a project-local sample and a ready-to-edit cue with provenance."""
    check_output(out)
    if not all(s.strip() for s in (source, credit, license)):
        raise ValueError("Supply the source, credit and license")
    if isinstance(src, bytes):
        args = ["-f", "mp3", "-i", "pipe:0"]
        audio = src
    else:
        if not src.is_file() or src.suffix.lower() not in AUDIO:
            raise ValueError(f"Choose a local audio file from {AUDIO}")
        args = ["-i", str(src.resolve())]
        audio = None
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-protocol_whitelist",
            "file,pipe",
            *args,
            "-map",
            "0:a:0",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ],
        input=audio,
    )
    x = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    if not len(x) or not np.isfinite(x).all() or not peak(x):
        raise ValueError("Empty, silent or invalid recording")
    cue = dict(sample=out.name, source=source, license=license, credit=credit, at=0)
    with out.open("xb") as f:
        wavfile.write(f, SR, x)
    metadata = dict(cue=cue, seconds=len(x) / SR, original_rate_converted_to=SR)
    if generated:
        metadata["generation"] = generated
    save_json(out.with_suffix(".json"), metadata)
    return cue


def generate(prompt, duration, out, *, allow_paid=False):
    """One explicit, potentially billable request. Never called by render or audition."""
    if not allow_paid:
        raise ValueError(
            "Hosted generation sends the prompt and can cost credits. Use --allow-paid only with authorization"
        )
    check_output(out)
    number(duration, 0.5, 30, "duration")
    if not prompt.strip():
        raise ValueError("Supply the sound description")
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise ValueError("Set ELEVENLABS_API_KEY for this optional source")
    payload = dict(text=prompt, duration_seconds=duration, model_id="eleven_text_to_sound_v2")
    req = Request(
        ENDPOINT,
        json.dumps(payload).encode(),
        {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )

    # Never forward a key or replay a paid request after a redirect.
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None

    with build_opener(NoRedirect).open(req, timeout=90) as response:
        audio = response.read()
    return convert(
        audio,
        out,
        source="ElevenLabs Sound Effects",
        credit="AI-generated",
        license="Review account terms before release",
        generated=payload,
    )
