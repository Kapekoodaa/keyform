# Ten independent motion studies

[Watch the eight silent studies](reel.mp4) · [Blender timing draft](sculpture-draft.mp4)

![Eight study frames in command order](../../docs/atlas.jpg)

Run from the Keyform root in a working checkout. The Python examples use Pillow with FreeType variable font support, numpy, FFmpeg with libx264 and the fonts under templates/forma. Use a virtual environment for dependencies. The output folder is relative to the working directory. Commands replace generated files of the same name.

```sh
python -m pip install Pillow numpy
python studies/atlas/render.py
python studies/atlas/render.py character printshop
```

[render.py](render.py) creates three-second silent 960×540 studies at 30 fps. Each function receives normalized time. Render one by name or omit names for all eight. These are isolated craft tests. Replace sample art, wording and data for a real project. Recompose and render at delivery resolution.

| Name | What to borrow | First experiment |
| --- | --- | --- |
| typecut | Alternating travel and staggered baselines | Change the line count, then recompute vertical pitch and the last entrance time. |
| printshop | Grain, broken edges, 15 poses per second | Change the ridge frequencies and paper colors. Seed texture once to avoid boiling. |
| character | Anticipation, parabolic travel, contact shadow, blink | Change flight time and preserve heel contact. Check ear clearance at the apex. |
| data | One measured value drives label and length | Replace illustrative monthly counts. Derive a common scale from available width and maximum value. This one ends on a hold. |
| orbit | Projection and depth ordering of a parametric knot | Change the winding numbers and inspect crossings. Use a mesh for accurate reflections. |
| identity | One radial unit folding into a mark | Replace the repeated primitive, then align final lockup to a supplied vector. |
| generative | Phase offsets that return to the initial state | Modulate amplitude with smoothed energy. Recheck the seam if introducing nonperiodic data. |
| layout | Repeated windows moving in a wave | Change the phase lag and test at thumbnail size. |

## Physical 3D

[sculpture.py](sculpture.py) builds six nested rings with rounded cross sections, three area lights and a 55 mm camera. A shared phase with a per-ring delay creates a four-second loop. Frame 97 matches frame 1 and stays outside the export. The script clears the fresh scene. **Use a new background process** as shown below. Tested with Blender 4.3.2 and CPU Cycles.

```sh
blender -b --factory-startup --python-exit-code 1 -P studies/atlas/sculpture.py -a -- --draft
ffmpeg -framerate 24 -i atlas-output/draft/frame-%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p atlas-output/rings.mp4
```

Omit everything after -a for 960×540 output under atlas-output/sculpture. The draft uses three samples and the larger study uses ten. Expect visible sampling noise. Raise resolution and samples for delivery. Enable denoising only on builds that support it. Inspect the moving highlights for flicker.

## Interactive motion

Open [interactive.html](interactive.html) in a browser. A native button drives a reversible SVG scene. Click during a transition, focus via Tab and press Space or Enter. Try reduced motion. The sky should switch immediately and the pressed state should still update. The scene uses no network resources. Edit the paths, travel distance and easing independently.
