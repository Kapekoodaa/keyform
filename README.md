# Keyform

![Animated Keyform wordmark](docs/keyform.gif)

A motion design skill for coding agents. Give it a line of copy, a dataset, a logo, or a working app. Keyform helps your agent decide what moves, when it moves, and where to let the viewer look.

## Try it in Codex

> $keyform Animate the words “Take your time” in six seconds. Let “Take” rush in, give “your” a beat, then stretch “time” across the frame. Make it loop.

For a first cut, ask for a **contact sheet**. You’ll get a grid of stills to check the composition and reading order before spending time on a full render.

## Install

From the root of your local clone, run the following in a macOS or Linux terminal.

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD" ~/.agents/skills/keyform
```

Open a new Codex session and type `$keyform`. The link points to your checkout, so pulling updates there keeps the skill current.

## Other starting points

| Bring | Ask Keyform to… |
| --- | --- |
| A logo | Build a four-second reveal from a single shape in the mark. Match the first and last frames. |
| A CSV | Trace the biggest change over the year. Keep the scale fixed and label the turning point. |
| A concept | Explain how a queue works using three shapes, one line, and no narration. |
| An app | Follow one search from the first keystroke to the right result. Hold long enough to read it. |

## How it works

[SKILL.md](SKILL.md) guides the agent through shot planning, animation, sound, and playback checks. The agent writes and runs the code in your project.

**HyperFrames is optional.** If your project already uses it, Keyform follows that setup. The included examples use Canvas and FFmpeg. The longer walkthrough also uses Python for sound.

## Examples

- **Breathing Room** uses expanding space to give a two-word headline its rhythm. [Watch the loop and see the source](studies/#breathing-room)
- **A Queue** follows three lettered tiles to show first in, first out. [Watch the explainer and see the source](studies/#a-queue)
- **Tempo** follows a listening spike through a working dashboard. [Explore the walkthrough](example/)
