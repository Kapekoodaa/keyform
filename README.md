# Product Motion

A Codex skill for turning a working interface into a short product film. It helps plan the story, choreograph clicks and camera moves, score the action, and check the final render.

![Tempo demo showing a prompt becoming an interactive dashboard, then drilling into tracks and cities](docs/tempo.gif)

**Tempo** follows one spike in listening activity from a bar on a chart to a track and a city. The [example](example/) uses a scripted ChatGPT conversation and fictional data. Its clickable dashboard and 60 fps film share the same drawing code.

## Use it in Codex

Clone this repository into your personal skills directory using an account with access.

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/Kapekoodaa/product-motion.git ~/.agents/skills/product-motion
```

Open a fresh Codex session in your project and try this prompt.

> $product-motion Make a 25-second walkthrough of our search feature. Start with a messy inbox, filter down to a single invoice, then open it. Keep the sender and amount readable. Show me a contact sheet before rendering.

The [skill](SKILL.md) provides direction. Your agent still needs access to the app or example files and the tools used to render them.

## Render Tempo

The example uses Node Canvas for graphics, Python for sound, and FFmpeg for encoding. HyperFrames is optional. No paid rendering service or API key is required.

With Node 22+, Python 3 and FFmpeg installed on Linux, run these commands from the repository root.

```sh
cd example
npm ci
sh build.sh check
```

Open `Tempo.html` to try the dashboard or inspect the generated JPEGs. For the full 33.5-second film, run the following in the same directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy scipy
sh build.sh
```

The result is `Tempo.mp4` at 1920 × 1080 with stereo audio. See the [editing and test guide](example/README.md) to change the demo.

## Already using HyperFrames?

Use Product Motion to plan the shots and your existing HyperFrames project to render them. The bundled Tempo renderer runs independently. There is no HyperFrames adapter in this repository.
