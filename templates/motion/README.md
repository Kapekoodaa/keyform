# Two motion projects

Choose by the action the viewer should understand. **Bounce** is a 14-second animation lesson. **Focus** follows one click and its consequence in six seconds. Both render locally with Python and FFmpeg. Each project is a working starting point with its own limits.

## Start in a fresh directory

Use Python 3.11+, FFmpeg with libx264 and AAC, and ffprobe on PATH. Set `KF` to the absolute directory containing SKILL.md. The following example uses a POSIX shell and a virtual environment with Python activated. On Windows, use the same commands with the absolute path in place of "$KF".

```sh
KF=/absolute/path/to/keyform
python "$KF/scripts/start-motion.py" bounce my-film
cd my-film
python -m pip install -r requirements.txt
python render.py board
```

Choose `focus` in place of `bounce` for two screenshots. The starter refuses an existing directory. Edit the new project's brief.json before reviewing the board.

1. Open `out/board.jpg` at thumbnail size. Read the shot order left to right. Find the first place your eye loses the action.
2. Open `out/joins.jpg`. Each row shows −4, −1, 0, +1 and +4 frames on a 60 Hz clock. The center times are in `out/times.json`. Check for a moving contact point, a clipped word or an early change of state. Repair the source and rerun the board.
3. Run `python render.py preview --keyform "$KF"`. Watch `out/preview.mp4` at normal speed and listen to the result. Inspect the decoded preview.jpg and preview.json. The preview is 960×540 at 30 fps.
4. Run `python render.py master --keyform "$KF"`. Review `out/master.mp4`, master.jpg and master.json. Only deliver the requested cut. Include brief.json, project code, fonts, licenses, media and the sound credits with editable work.

For a silent job set `"sound": false`. Then omit --keyform. Sound uses the local skill's scripts and library. Keep the path available for rebuilding or deliver the rendered audio too. Renders replace their named outputs in this project. A failed verification can leave a file on disk. Check the process exit status.

## Bounce

Fields in brief.json are `opening` (3–8 uppercase Latin letters, including O), `brand` (2–11 Latin letters or digits), `accent` (six saturated RGB hex digits), `sound` (boolean) and `scene` ("bounce"). The first O is the hero. The end mark uses text, so an exact logo needs a replacement drawing. A legal field value can still look poor. Check narrow letters, long names and contrast.

The scene teaches squash, easing, morphing and six studies in a fictional editor. Both delivery modes calculate the end count from their own rate, 420 at preview size and 840 in the master. The master integrates two time samples on fast moves. Keep those claims in sync if you change the cut.

| To change | Edit in the project | Inspect |
| --- | --- | --- |
| Opening shape | bench.py, title and lettering | Heading at 0.95 s, object at 1.76 s. Change the outline and filled glyph together. |
| Material | gloss, glyph, sphere, bgimg | Highlight direction, face readability and the shadow under the contact |
| Flight | motion.py, ARCS, flight and CONTACTS | Last point of each arc equals the next start. Keep one cue per impact in music.py. |
| Editor | editor, pos, motion.response | The curve and playhead determine the same position as the ball. |
| Toggle and flower | toggle, bloom, gallery | Compare 6.21 s and 7.35 s on the join sheet. Keep centers and radii continuous. |
| Camera and gallery | gallery, cube, render.shutter | Change the focused tile coordinates together with the tile contents. Recheck neighboring crops. |
| Counter and signature | final | Count, baseline, descenders, negative space and last readable hold |
| Score | music.py | Cue calls write cues.json and foley/. The instrumental and final mix are separate WAVs. |

Changing the word and color is a useful wiring check. For a new story replace the actual action, camera path and payoff. Keep only the pieces that serve it.

## Focus

The initial configuration draws a fictional Phase poster editor. For client work supply two distinct opaque PNGs from the same 16:9 viewport. Keep browser zoom, scroll, layout and device scale fixed. Remove the captured cursor and any private data. Use the actual pixel dimensions of the files.

```json
{
  "scene": "focus",
  "before": "day.png",
  "after": "night.png",
  "target": [1480, 407, 298, 76],
  "result": [392, 156, 872, 770],
  "sound": true
}
```

Replace both rectangles with [left, top, width, height] in source pixels from the top left. The first tightly bounds one clickable control. Its right side is the pointer destination. The second covers the entire visibly changed output. Keep the two separate. A button or palette may update immediately outside the result. Use a custom renderer for a layout that reflows, video playback, typing, live dragging, or a full-screen state change. Disclose that the interaction is staged from two stills. Never present it as a tested live click.

The shot approaches, settles, presses at 2.15 s, reframes the output and reveals it once. motion.focus_state drives both the camera and cursor. focus.py composites the plates and places sound. The changed state stays through the return to context. Use the final frame to check against the actual after capture.

The starter flags controls under 68 projected pixels on the short side at 1080p and a change under 1% in the result. Tighten the capture or result box when appropriate. For a genuinely subtle task, design a dedicated close-up.

## What verification means

Both routes check decoded frame count, dimensions, pixel format, frame rate, audio presence and audio duration. Review the five largest frame differences in the JSON report. Fast camera movement can be intentional.

Focus also registers the result area to the source states and measures how far its colors moved from before to after. A score near 0 resembles the start and near 1 resembles the result. The opening must be within 0.2 of the start. Samples at 10 Hz from 4 s plus the last frame must reach at least 0.8. A reset triggers failure. This projection can exceed 1 and can miss unrelated changes or very short glitches. Inspect the frames and replay the action.

The Inter instances use the included SIL Open Font License. Keyform's sound/CREDITS.md and the generated foley/review.json identify the library sources.
