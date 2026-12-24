# Keyform Studio

A local renderer for short typographic pieces, photo stories, comparisons and abstract graphics. Starts from JSON, produces measured storyboards, then renders and checks an MP4. Use the independent inspector on other videos, including [Forma](../templates/forma/README.md). For action footage, detailed interface demonstrations, bespoke characters or physical 3D, keep the appropriate renderer from the [atlas](../references/atlas/README.md).

![Four storyboard frames from the coast brief](../docs/studio.jpg)

## Run from the repository root

Use Python 3.10+ and FFmpeg with ffprobe, libx264, AAC and ebur128. Use a project virtual environment. The bundled fonts live in production/fonts with their notices. No npm, Blender, hosted models or API keys are needed for Studio.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r studio/requirements.txt
python studio/test_studio.py
python studio/keyform.py plan studio/coast.json ../coast-check
python studio/keyform.py preview studio/coast.json ../coast-draft
python studio/keyform.py render studio/coast.json ../coast-master
python studio/keyform.py inspect ../coast-draft/preview.mp4 ../coast-analysis
```

With an installed skill, resolve the script path from SKILL.md, keep the brief and output outside the installation and use absolute paths. Maintain existing Studio documents here. Start new projects in [production](../production/README.md). Outputs with matching names are replaced. Use fresh folders to keep each review and avoid stale files.

## Production sequence for agents

1. Write the visible outcome and the evidence required. Pick the appropriate project, style and medium. Select a visual anchor, decide when sound leads and use real copy. For a reference clip, run inspect, open samples.jpg and inspect the strongest changes in the original. Note the shot lengths, direction of travel, read time and what stays fixed. Translate those observations into an original plan.
2. Run plan. Read plan.json for the actual line breaks, ink bounds, cue choices, shot starts, durations, repairs and review notes. Open board.jpg, then each join-N.jpg in reading order. Confirm that the shots still make sense with titles covered. Check for bland repetition, truncated claims, unsupported glyphs, cropped subjects, weak hierarchy and unintended doubles at transitions.
3. If an adjustment is unacceptable, change the relevant design choice. For small text use a wider layout or give a phrase its own shot. When a photo loses its subject, adjust its crop in the source or change layout. For confusing wipes, align anchors or choose a cut. Rebuild and compare. Never silently change user-supplied claims, numbers or timing locks.
4. Run preview. Review preview.mp4 at normal speed and phone size, preview/samples.jpg and preview/motion.json. Check the first and last frame of every important movement and read all dense charts. If sound is on, listen to score.wav and the MP4. Review review.json, preview/audio.json and preview/levels.txt. Adjust the brief and render again. Do not equate meter readings with a listening pass.
5. For a final, rerun with render and inspect the equivalent master files. Deliver the MP4 and working files including the JSON, local assets, code, requirements and fonts with notices. State what was adjusted, what was illustrative and which checks remain unverified.

## Brief contract

| Project field | Options |
| --- | --- |
| ratio | 16:9, 9:16, 1:1, 4:5. Masters are 1920×1080, 1080×1920, 1080×1080 and 1088×1360 respectively. Preview dimensions are half size. |
| style | tidal uses warm contours on dark teal, signal pairs bold type with blue, press uses italic print colors, neon uses lime on violet, gallery uses light paper and slow fades. Presets set palette, face, entrance and travel time. |
| sound | Required boolean. False omits the audio stream. True mixes the bundled takes into a stereo 48 kHz score. |
| palette, seed, mix | Optional [sound palette, variation seed and mix](../sound/README.md). Defaults follow the visual style. Explicit effects retain their authored choices. |
| locked | Optional boolean. True fails on any required size or timing adjustment including rounding to the 30 fps planning grid. Use for fixed slots, synchronized narration or mandated font sizes. |
| scenes | Ordered nonempty list of shots. Each requires title, seconds and exactly one of art, data or image. |

| Shot field | Options |
| --- | --- |
| title, size | A printable line of up to 200 characters. Whitespace is normalized. Preferred size 54–320 master pixels. Designed for Latin copy with spaces. Verify script coverage and shaping before localization. |
| seconds | Positive shot length including its entrance. Timings align to whole 30 fps frames. Master output doubles the frame count to 60 fps. |
| art | shell, waves, particles or rings. Edit artwork() in motion.py to add a genuinely different shape language. |
| image | Local still path relative to the brief directory, contained inside it. Use a flattened RGB photograph. The image is center-cropped. |
| data | One to five named nonnegative integer values up to 999999, at least one positive. A shared zero-based scale is computed within this shot. Do not imply a common length scale across shots. Transit uses fictional values. |
| layout, reverse | split puts the subject beside the text in landscape and below in other ratios. stack puts the subject below on any ratio. cover fills the frame with a photo and shades the text side. Set reverse to true to exchange sides. |
| transition | cut, dissolve, sweep, push or iris on the incoming shot. First shot enters without a prior transition. |
| cue | auto, none or a [library effect](../references/atlas/effects.md), including the original resonance, tide, grain and tap names. With sound enabled, the default is auto unless effects are supplied. Tails can overlap into a silent shot. |
| effects | Optional list of [cue objects](../sound/README.md#sheet-contract) with shot-relative timing. Specify cue explicitly to combine it with effects. |

## Sound timing

Studio uses the repaired shot clock. With `sound: true`, plan writes cues.json alongside the storyboard. Audition that sheet with `python scripts/sfx.py render OUTPUT/cues.json AUDIO_OUTPUT --assets BRIEF_FOLDER` before encoding video. Preview and master render the mix and stems automatically. The source remains in the brief.

**Automatic choices.** The default palettes for tidal, signal, press, neon and gallery are cinematic, minimal, editorial, retro and glass. Auto follows push or sweep speed, marks a final chart bar or type entrance, and leaves room during dissolves. A named cue starts at the transition midpoint or the first line's peak speed when there is no transition. For finer control use effects. For close product work set `"palette":"product"` on the brief. Each effect uses the same WAV as the [player](../sound/index.html). Choose `"take":"b"` in an effects entry for the alternate recording or design. Use `cue: "none"` for no new automatic sound, or `sound: false` for a completely silent export.

**Precise placement.** Use optional `sync` of start, text_peak, text_end, bar_end, transition_peak or transition_end. Use `index` for the zero-based line or bar. The optional `at` is a seconds offset from that marker and may be negative if the resulting cue stays in the film. Use shot-relative timing here instead of absolute frames. Sample paths are relative to the brief. See [coast.json](coast.json) for a layered example.

```json
{
  "title": "Set in place", "art": "rings", "seconds": 2.8,
  "effects": [
    {"effect":"whoosh", "sync":"text_end", "at":-0.46, "duration":0.46, "intensity":0.4},
    {"effect":"wood", "sync":"text_end", "weight":0.56, "room":0.18}
  ]
}
```

## Automation boundaries

- [Composition](compose.py) balances word breaks using measured runs and squared unused width. It draws candidate text into padded masks at both resolutions, checks edges and neighboring lines, then reduces size and retries down to 54 px. It checks type/background contrast, designated region overlap and chart labels. Cover deliberately layers type over an opaque part of the gradient. A reading heuristic extends short shots. An impossible fit fails. The original JSON stays unchanged.
- [Motion](motion.py) exposes a time-addressable Film.at(seconds), anchored camera transform, critically damped spring, eased entrances, five join operators and three temporal samples near master entrances. The chart and label use the same progress. Split regions isolate title movement from art. These collision checks do not extend to arbitrary moving objects inside an image.
- [Sound](score.py) maps shared pose times to the [sound engine](../sound/README.md). Use [sound design](../references/sound-design.md) for cues and [voice guidance](../references/sound-and-voice.md) for speech. The encoded check compares the strongest audio region against score.wav. Verify contacts and drift against the pictures.
- [Inspector](inspect_video.py) samples references at roughly 6 Hz, using nominal fps. For variable-rate sources, conform a proxy with timestamp preservation before relying on times. Edges estimate composition. Tracked corners estimate dominant translation in 320-wide coordinates, rotation and scale between samples. A missing flow field means insufficient agreement. A mean gray difference over 38/255 flags a change. Brightness shifts can trigger it and similar cuts can escape it. Review adjacent frames. It cannot infer meaning, camera hardware or artistic quality.
- [Export](keyform.py) checks dimensions, fps, pixel format, frame count, optional audio duration and decode success. It analyzes the encoded film at every frame and saves a loudness report for soundtracks. The renderer automatically corrects supported layout and timing faults. Editorial changes and judgments still require an agent or human review.

## Product film review

Inspect the **quiet_spans** in motion.json. The inspector compares frames approximately half a second apart at 320 pixels wide. It flags at least 2.5 seconds of comparisons where fewer than 3.5% of pixels change by more than 12 grayscale levels. Small controls and subtle movement can still be active. A title hold, reading pause or intentional still can pass review. For each flagged interval identify what the viewer learns. If only a small control changes, move into the consequence or shorten the interval. Adding drifting noise defeats the purpose.

For media interfaces use [player.py](player.py) from a custom Python renderer. Call `playback(t, start=8, duration=222, offset=30)` at each frame and draw the returned control, elapsed, remaining and fraction together. For a pause supply stop in timeline seconds. To resume, start a new segment at its saved offset. Verify all four fields visually before, during and after a press. This is a helper for staged controls. The inspector does not read arbitrary UI text or infer player state.
