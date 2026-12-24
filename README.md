# Keyform

![Animated Keyform wordmark](docs/keyform.gif)

A motion design and video production skill for coding agents. Start with a line of copy, footage, a voiceover, a logo, a dataset, or a working app. Keyform helps turn it into a timed piece with editable source and a checked render.

## Try it in Codex

> $keyform Animate the words “Take your time” in six seconds. Let “Take” rush in, give “your” a beat, then stretch “time” across the frame. Make it loop.

For a first cut, ask for a **contact sheet**. You’ll get a grid of stills to check the composition and reading order before spending time on a full render.

## Original production workflow

Start with [the production CLI](production/README.md). New projects contain no artwork, concept or shot sequence. [Direct the motion](production/direction.md) covers style transfer and quick frame checks. [Independent effects](production/README.md#independent-effects) include procedural curves, particles, selective bloom and audio-driven controls. Use [the evaluation protocol](docs/motion-benchmark.md) to compare versions. This branch is a release candidate pending blind model trials.

## Design sound effects

[Watch the 11.3-second sound study](studies/sound/sound.mp4) · [See the cue sheets and source](studies/sound/)

[Play the eight-second product sequence](sound/product.wav) or open the [offline sound library](sound/index.html). Compare 104 edited takes across 52 effects at matched levels, copy an editable cue or download the WAV. The [effects atlas](references/atlas/effects.md) and [credits](sound/CREDITS.md) cover the sounds used by Studio and the standalone renderer.

> $keyform Score this product demo. Follow the tray as it slides out, add a soft click when it locks, and save the confirmation for the moment the screen updates.

The [product palette](sound/product.json) pairs short, tactile contacts with movement. The library travels with the skill, so a client project can use named effects without copying the WAVs.

> $keyform Score a 3.2-second animation of a rubber puck. Follow its motion from left to right. Give the first landing weight and make each rebound smaller. Let me hear three options for the first contact.

The [sound engine](sound/README.md) runs independently or inside Studio. Build a cue sheet from frames, motion paths or recorded events. Render a stereo mix, separate stems and a review report. Read [sound direction](references/sound-design.md) for source choice, layering and listening checks.

```sh
python -m pip install -r sound/requirements.txt
python scripts/sfx.py audition rubber ../rubber-takes
python scripts/sfx.py render sound/track.json ../puck
```

## Build with Keyform Studio

[Studio](studio/README.md) turns an editable JSON brief into a storyboard, transition sheets, a scored preview and a checked master. It measures and refits text, protects reading time and lets you lock exact requirements. Its separate video inspector works on local reference clips and other renderers' outputs.

![Studio storyboard for a sound-led ocean sequence](docs/studio.jpg)

> $keyform Use Studio to make a vertical comparison from my three monthly totals. Keep the numbers accurate, use the signal palette, and show me the silent preview.

## Explore the motion atlas

![Bold type, paper collage, character, data, projected geometry, identity, generative lines and a modular pattern](docs/atlas.jpg)

Mix [42 project types](references/atlas/jobs.md), [48 visual languages](references/atlas/looks.md), [43 animation techniques](references/atlas/methods.md), [27 destinations](references/atlas/surfaces.md) and [16 sound approaches](references/atlas/sounds.md). Each entry includes a production decision and something to check. The [atlas guide](references/atlas/README.md) shows how to combine them and develop unlisted styles.

> $keyform Make a silent three-second cat reaction loop in cut paper. Use a held pose before the jump, keep the shadow grounded and make sure both ears stay in frame.

[Watch the 24-second study reel](studies/atlas/reel.mp4)

[Ten runnable studies](studies/atlas/) include eight short Python animations, a Blender sculpture and an accessible SVG interaction. The catalog is searchable with Python alone.

```sh
python scripts/atlas.py --job animated-poster --look swiss-grid --method procedural-geometry --surface led-wall --sound music-led
python scripts/atlas.py --effect glass --effect ceramic
```

## Legacy study archive

For maintenance only. [Bounce and Focus](templates/motion/README.md) and Forma remain available via the legacy command.

### Forma

![Forma storyboard showing a prompt becoming a festival site and a second edit turning sunset into night](docs/forma.jpg)

> $keyform Make a 17-second film for a fictional website builder called Muse. Show a desert photography exhibition being built, then switch to the night series. Use the Forma template. Give me the preview and editable source.

The [legacy playbook](templates/forma/study.md) breaks down the camera, type, transitions, artwork and score. The [runnable template](templates/forma/README.md) includes the fonts, art, sound and source. It runs with Node, npm and FFmpeg. HyperFrames is optional for Keyform and isn't needed for this example.

## Install

From the root of your local clone, run the following in a macOS or Linux terminal.

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD" ~/.agents/skills/keyform
```

On Windows, run this once from the clone in PowerShell.

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.agents\skills\keyform" -Target (Get-Location).Path
```

Open a new Codex session and type `$keyform`. The link points to your checkout, so pulling updates there keeps the skill current.

## Other starting points

| Bring | Ask Keyform to… |
| --- | --- |
| A clip and a script | Cut a short field note with a label that follows the action, clean narration, and captions. |
| A logo | Build a four-second reveal from a single shape in the mark. Match the first and last frames. |
| A CSV | Trace the biggest change over the year. Keep the scale fixed and label the turning point. |
| A concept | Explain how a queue works using three shapes, one line, and no narration. |
| An app | Follow one search from the first keystroke to the right result. Hold long enough to read it. |

## How it works

[SKILL.md](SKILL.md) directs the work from a brief through final playback. It links to focused guides for [production](references/production.md), [footage and compositing](references/footage.md), [sound and speech](references/sound-and-voice.md), and [delivery](references/delivery.md). The agent writes and runs the code in your project.

**HyperFrames is optional.** If your project already uses it, Keyform follows that setup. Each example lists its own tools. The guides and lookup work independently of the renderers.

## Examples

- **Breathing Room** uses expanding space to give a two-word headline its rhythm. [Watch the loop and see the source](studies/#breathing-room)
- **A Queue** follows three lettered tiles to show first in, first out. [Watch the explainer and see the source](studies/#a-queue)
- **Tempo** follows a listening spike through a working dashboard. [Explore the walkthrough](example/)

For a runnable illustration of footage compositing, caption muxing, and gain automation, see the [Field Note technical sample](studies/field-note/).

## Release candidate installation

Run `python scripts/release.py ../dist` in a Git checkout. Extract Keyform-RC.zip into an empty skills directory. The production archive excludes complete studies, starter scripts, tests and benchmark prompts. Keep the optional Keyform-learning.zip outside the skill. Extract it alongside the skill only for the legacy command. Keep a full checkout for development, benchmarks and tests.

Use the virtual environment described in [production setup](production/README.md). Invoke the executable with that environment on PATH. The optional existing Studio and sound workflows also need `pip install -r studio/requirements.txt`. Existing projects keep their original commands. For a live upgrade preserve the previous skill link and switch only after [release evaluation](docs/motion-benchmark.md).
