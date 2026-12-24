# Original production

Python 3.10+, FFmpeg with libx264 and ffprobe, Chromium. From the skill root run the following in a fresh virtual environment. For a packaged project skip new and use project as the directory.

```sh
python -m pip install -r production/requirements.txt
# Only if no system Chromium is installed
python -m playwright install chromium
./keyform doctor
./keyform new ../project
```

Set KEYFORM_BROWSER for a custom Chromium executable. Run ./keyform schema for complete JSON Schema. Short local clips fit the in-memory renderer. Pretrim large media. Use authorized assets. Include notices for any fonts, captures and sound in brief.assets. The package includes every declared file.

## Four inputs

- brief.json records seconds, even pixel dimensions, fps, sound, goal, locked, exact claims, constraints and asset filenames. Put files directly in assets/. Locks disable font and size changes. Whole frames only.
- direction.json gives signature, three concepts with idea, evidence and four integer scores in order of relevance, originality, visual potential and feasibility. choice is the zero-based highest scoring index. Explain rationale, look, motion and proof.
- storyboard.json gives hero time and ordered beats beginning at zero. Each beat needs at, subject (live layer ID), action, purpose and handoff.
- timeline.json gives background, layers in paint order, optional camera, events (name to seconds), grain and shutter (0–1), audio (src, at, optional gain in dB default −6). An empty audio list requires sound false. Use event names instead of repeating seconds.

## Layer vocabulary

Use an id starting with a letter, kind, x and y in master pixels. The origin is top left. Shapes are centered on their coordinates. Children use local offsets from parent. Put children after parents. A parent's entire subtree paints together. start is inclusive and end exclusive. Use hex fill, optional gradient end color, radial boolean, outline, stroke, shadow, glow, blur, blend, opacity, rotate in degrees, tilt, depth, scale, sx, sy, reveal and local clip [x,y,w,h]. Use role hero, label, decoration, control or result. Set intentionalCrop only for designed partial framing.

- rect and ellipse require w and h. radius rounds corners. cursor uses the tip as origin.
- text uses one line, size, weight, tracking, align left/center/right, direction ltr/rtl, font Inter/Serif/Italic or supplied TTF/OTF filename. Use progress for typing or unit word/character with stagger in seconds for entrances. Keep joined scripts as whole lines. Use Inter for variable weight.
- path takes points as local coordinate pairs. Set closed to fill. Animate progress from 0 to 1 to draw the path, or to interpolate to morph with the same vertex count.
- image and video take src, w and h. Match source aspect. Video offset is in seconds. Supply audio separately.
- camera uses x,y center, zoom, shake amplitude, focus depth and optional follow for a root ID. Positive depth recedes. Use a real 3D render for physical perspective.

Animate numeric channels, fill, background or text with ordered keys. For example `"x":[[0,80],["contact",410,"out"],[2,390,"spring"]]`. The destination key sets easing. Options are smooth (default), linear, in, out, spring, bounce, anticipate and hold. Text switches on the key. Use sx and sy inversely at contact. Geometry, masks and dependent controls should change from the same event. A state label alone does not animate a layer.

## Inspect and deliver

Each command takes the project directory. validate checks the contract. board writes timestamped joins and geometry. preview checks a half-size video. repair runs up to three conservative size corrections on the compiled timeline. render repeats checks and writes preview and master. Rebuilding reapplies recorded corrections from unchanged sources. review verifies the current master. package bundles source, engine, fonts, notices, review and master. Check warnings manually before delivery. Only the last successfully verified movie replaces the existing output.

Use analyze VIDEO OUTPUT for reference motion, audio transients and a sample sheet. Cuts, flow and contrast are estimates. Check semantics, typography, lighting, UI accuracy and motion by eye. See adapters.py for optional local DOM and Blender frame export.

## Synchronized values

Set timeline.signals to named numeric tracks. A layer can use `"bind":{"x":{"signal":"level","factor":6,"bias":100}}` to place x at 100 plus six times level. Bind text with `"text":"{}","bind":{"text":{"signal":"level","suffix":"%"}}` for rounded percentages. The same signal drives progress, dimensions, opacity or transforms. Binds override individual keys.

From the root run `python -m production.adapters SOURCE NEW_FOLDER --width 1920 --height 1080 --count 120 --fps 60`. Trusted local HTML provides window.seek(seconds), returning a promise after painting. A .blend uses frames 1 through count with its authored scene and renderer. Copy plate.mp4 to assets and include the authored source and any dependencies in handoff. The adapter exports silent video.

## Small-model troubleshooting

Use `keyform schema storyboard` to see just one contract. Fix the first reported field, then validate again. When a board fails, look up the object ID and timestamp in layout.json. Rectangles are left, top, right, bottom in output pixels. Move the anchor away from an edge before shrinking text. Recheck the join and the held frame. If an automated warning concerns an intentional decision, record the reason with a timestamp. Never silence warnings by hiding important content or labeling it decoration.

A similarity warning calls for a new visual idea. Change how the object relates to the story, its movement and the destination. A color change or a new typeface alone rarely fixes a copied structure. The detector checks known sample phrases, ordered beat descriptions and timed visual fingerprints for two bundled legacy films. Other similarities require human review.

Use a center-aligned line with uniform scale for automatic fit. For multi-line copy, unequal spacing, screen captures or connected scripts, solve composition in the source. Contrast uses sampled pixels and can misclassify heavy type. Verify on the rendered frame. Geometry reports cover transformed bounds and cannot determine whether a mask, footage or a foreground layer hides something important.

## Art direction and quick checks

Read [Direct the motion](direction.md) for translating references, camera, type, lighting and timing. Run `keyform still PROJECT` for the storyboard hero or `keyform still PROJECT --at 1.25` for a specific second. Both write full-resolution still.jpg. Use with validated inputs. The still is a source frame before compression and automatic repairs.

## Independent effects

These are optional controls on existing layers. Start with one change. The following lines show individual properties, never a finished scene.

- Add `"bloom":0.65` to an emitter for a sharp source plus tight and broad screen-blended halos. Range 0–2, default off. Applies only to that layer. Use glow for a single colored shadow. Multiple bloom passes cost time and can wash out detail.
- To distribute marks in a local rectangle, use kind **field**, form, w and h. Position and transform like any layer. Use fill, optional gradient, opacity, blend, stroke in master pixels and progress from 0 to 1. Progress traces each strand or reveals a fraction of dust. For hard boundaries, use clip. The layout box describes the region before stroke and halo.
- Choose **threads** for parallel curves, **rings** for nested contours, **shell** for projected latitude lines, **dust** for drifting individual points. Strand count defaults to 52, maximum 240. Dust count defaults to 380, maximum 1600. Use a constant integer seed (default 1) to keep variation stable. Density and seed stay fixed across a shot.
- Animate **amount** (deformation, 0–1, default 0.45), **spread** (distribution, 0–1, default 0.72), **twist** (phase difference across strands, default 1), **phase** (turns, default elapsed seconds × 0.16). Explicit phase keys replace automatic movement. For example `"phase":[[0,0],[2,0.5,"linear"]]` advances half a turn in two seconds. Set phase to 0 for a static surface. On dust, spread controls width, amount controls sideways drift and twist controls its frequency.
- To drive motion with a declared audio asset, add `"react":"hit"` to its audio cue. Keep src and at. This derives four numeric signals **hit_level**, **hit_bass**, **hit_body**, **hit_air**. Each cue needs a unique prefix. Use the appropriate signal on a layer, for example `"bind":{"amount":{"signal":"hit_bass","bias":0.18,"factor":0.55}}`. This produces 0.18 at rest and up to 0.73 at peak. Bindings override keys. Bound properties include phase, twist, spread, amount, bloom, glow, blur, tracking, stroke and the original transforms.
- Analysis uses the file before mix gain. Level follows short-term amplitude. The three frequency bands span 30–160, 160–2000 and 2000–7800 Hz. They are normalized independently per cue, with a short decay. Values are 0–1, zero outside the cue. Analysis is causal and can lag a transient by a few frames. Use named events for exact contacts. The board samples peaks of bound audio curves and review.json records their times. A silent project can animate any control with manual keys or signals.
