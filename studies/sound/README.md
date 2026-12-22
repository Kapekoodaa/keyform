# Three sounds against picture

[Play the 11.3-second study](sound.mp4) with audio. The frames and the three [sound sheets](../../sound/README.md) share a clock. The study runs at 60 fps, 1280 × 720, with stereo AAC. The interface in the opening is a rendered animation.

| Film time | Action and sound | Source |
| --- | --- | --- |
| 0–3.60 s | A dry switch opens a control. A cloth slide stops as the label settles. A detent marks the toggle and a rising interval confirms the change. | [Hybrid Foley](../../sound/hybrid.json) · [Recording credits](../../sound/recordings/README.md) |
| 3.60–6.80 s | Air follows a puck from left to right. The first landing at 4.50 s has the most weight. Two diminishing rebounds at 4.80 and 4.95 s precede a small radial response. | [Motion path](../../sound/track.json) |
| 6.80–11.30 s | A fast pass leads into focus. A swell ends on the mark at 8.50 s. A glass edge, a padded stop and a chord enter 0, 5 and 40 ms after contact. | [Layered reveal](../../sound/reveal.json) |

## Reproduce

From the repository root with FFmpeg on PATH and Python 3.10+ in a virtual environment, run

```sh
python -m pip install -r studio/requirements.txt
python studies/sound/render.py ../sound-study
python scripts/sfx.py inspect ../sound-study/sound.mp4 --reference ../sound-study/score.wav
```

[render.py](render.py) resolves each original sheet in its own time base before offsetting it. The switch section gets 3 dB of extra gain. The puck interpolates the same positions used by the movement cue. The reveal uses the [Keyform wordmark](../../docs/wordmark.cjs) and the bundled Inter font. Output includes a movie, mix, stems, cues and review reports. To render the combined cues separately, pass `--assets sound` from the checkout root so the recordings resolve.

For a listening exercise mute the movement stem, then remove the later rebounds. Decide which change makes the puck feel less attached to the floor. Step through frames 269–271 for the first contact and 509–511 for the mark.

## Timing a physical dial

[Hear the ratchet](dial.wav) or run `python studies/sound/dial.py ../dial`. [The code](dial.py) times seven short recorded contacts to the teeth of a slowing wheel. The first tooth engages on frame 8 at 60 fps. Edit TEETH to follow a different motion. Mute the accents stem to hear the final stop disappear. For a continuous turn, compare the [recorded encoder](../../sound/library/dial-a.wav). See [credits](../../sound/CREDITS.md) for all sources.
