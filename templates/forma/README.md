# Forma · editable cinematic demo

A staged, fictional website builder makes a festival page and changes its lighting. The interface and code are drawn for the animation. This is a linear film. It contains no live AI calls, real product capture or working website. [Study the direction and timing](../../references/cinematic.md) in the Keyform checkout.

## Run it

Use Node 20+ with npm, FFmpeg with libx264, AAC and ebur128, and ffprobe on PATH. The canvas package needs its platform-specific optional dependency. Use a fresh project folder with an existing parent. From the Keyform root run

```sh
node scripts/start-forma.cjs ../my-film
cd ../my-film
node -v
ffmpeg -version
ffprobe -version
npm ci
npm run check
```

Open out/frames.jpg. Keep this first sheet as a baseline if helpful. Edit brief.json, or try `cp alternate.json brief.json` in a fresh copy for the Muse exhibition. Run the following in the project directory, reviewing each stage before continuing.

```sh
npm run check
npm run check -- 2.71
npm run check -- 12.63 0.06
npm run preview
npm run verify -- preview
npm run render
npm run verify
```

| Command | Output and purpose |
| --- | --- |
| check | out/frames.jpg and named full-size stills in seconds. These design frames precede temporal sampling, glow and encoding. |
| check -- CENTER STEP | out/strip-CENTER.jpg and 15 stills. Read left to right, then down. Frame 8 is CENTER seconds. Default STEP is 1/60 s. Keep all samples within [0,17). |
| preview | out/preview.mp4, 960×540, 24 fps, 408 frames. Check story, pacing and rough sync. |
| render | out/render.mp4, 1920×1080, 60 fps, 1020 frames. Extra samples during fast motion. |
| verify [-- preview] | Check streams and timing, decode the whole MP4, print loudness and peak, save out/render-encoded.jpg or out/preview-encoded.jpg with one sample per second. The last three grid slots are empty. Inspect the result. Loudness is reported without a pass threshold. |

Each render overwrites its mode's file. Save approved cuts separately. The renderer runs offline after installation. No Python, GPU, HyperFrames, web fonts or paid services are required for the bundled cut.

## Change the brief

All copy is single-line. Budgets are measured at the design size in pixels. If validation fails, shorten editable copy or redesign the component and update its matching width check. Preserve required words. Never just disable validation.

| Field | Contract |
| --- | --- |
| brand, signoff | Opening name ≤530 px at 208, closing phrase ≤1400 px at 99. Supply both. The flower is drawn in flower(). Recenter the opening lockup in logo() for noticeably shorter or longer names. |
| tools | Three labels ≤168 px each. The leftmost is selected. Icons are drawn in tools(). Edit icons and selection together if changing tasks. |
| request, revision | ≤1064 px each at 54. First ask for a concrete artifact, then name one visible change. The second line should read faster. |
| title, description | Artifact name ≤745 px at 224 italic, single supporting line ≤680 px at 31. Check the small repeated title in the page header as well. |
| navigation, action | Two links ≤125 and ≤204 px. Button text ≤125 px, leaving room for the arrow. |
| art | Two local images, before then after. Bundled 2160×1240 images map to 1260×724. Match framing and silhouettes, leave left half dark for live text. |
| light | Two 2400×1440 background plates in matching order. Keep detail broad and the edges dark. |
| accent | #RRGGBB send button and caret. Check the white arrow. Adjust typing highlight, outlines, code colors and end mark separately in film.cjs for a new palette. |

For a different client, replace the sample identity throughout. Search film.cjs for flower, tools, prompt, code, scene and the signoff in draw. Remove the code bridge when the tool does something else. For actual UI, substitute permissioned captures or recreate the documented states faithfully. Do not imply the fictional implementation demonstrates a real feature. The alternate brief tests a copy change with shared assets. A genuinely different setting needs new art.

## Source and changes beyond copy

- film.cjs owns the local coordinate systems, choreography, typography, masks, stills, compositing and FFmpeg pipe. Every pose is a function of seconds. Keep one save/restore pair per transform. Check draw() visibility windows whenever an animation moves.
- Inter.ttf and the regular and italic Instrument Serif files travel with their OFL notices. The per-letter routine targets simple Latin text. For combining marks, emoji, RTL or connected scripts, use a supported font, shape whole runs and reveal with masks. Recheck measurements.
- art.py regenerates both light plates and both landscapes. score.py regenerates the stereo track. In a separate working copy, install numpy, scipy and pillow into a virtual environment and run `python art.py` or `python score.py` there. Each overwrites its named outputs. Keep the originals until approved.
- Changing duration requires editing duration, draw() gates, easing times, check samples, temporal sampling windows, score length and cues, and the duration/frame expectations and sheet grid in verify.cjs. Retiming only the video breaks sync. For vertical delivery recompose the artwork, camera and hit targets first.
- Share the working source with the lockfile, brief, assets, fonts and notices. Exclude node_modules and scratch renders. Include the approved MP4 separately.

If canvas fails to load, check the Node architecture, rerun npm ci with optional dependencies enabled on the render machine and avoid copying node_modules across platforms. For missing input errors run commands from the folder containing brief.json. If the encoder stops, check FFmpeg stderr, libx264 availability and disk space before retrying.

## Agent review sequence

1. Write one sentence naming the visible change. Pick the most important before/after pair. Plan one thing the eye can follow across each transition. Cut any scene that only restates the previous one.
2. For a matching brief, run `node <skill-root>/scripts/start-forma.cjs <new-project-directory>` from the user's workspace. Resolve skill-root from this SKILL.md. Work in the new directory. Run `npm ci`. Keep the working renderer and edit `brief.json` first. Replace the art, mark, controls and interaction as the brief requires. Check for leftover sample content.
3. Run `npm run check`. **Open** `out/frames.jpg`. Judge the opening, change and landing at thumbnail size. Read every intended line at full size. Keep the edges quiet. Remove filler, corner credits, decorative status text, bottom rails and repeated one-word slogans with periods unless specifically required.
4. Run `npm run check -- 2.71` for the shape handoff and `npm run check -- 12.63 0.06` for the wipe. Inspect the strips. Fix jumps at their source. Keep a moving control, its icon and its pointer under the same transform.
5. Run `npm run preview` then `npm run verify -- preview`. Check the encoded film for attention, timing and audio. For preview requests deliver the preview. For final delivery, correct issues, run `npm run render` then `npm run verify`, inspect the final encode and deliver it with editable source. Report what actually ran and any checks you could not perform.
