# Directing a continuous cinematic sequence

Start with the [Forma frames](../docs/forma.jpg). Match the relationship between action, camera and payoff. The sample's flower, desert, code and blue lighting belong to that story. Use the [template](../templates/forma/README.md) when its structure fits. The exact curves live in [film.cjs](../templates/forma/film.cjs).

## Decide before drawing

Write this five-line plan in working notes. An agent can complete it from a short brief.

1. **Promise** — What will the viewer see happen? A visitor asks for a festival site and turns daylight into night.
2. **Proof** — What two frames would prove that with the words covered? The same mountain contours under a sun and a crescent.
3. **Anchor** — What stays in place? The hero title, horizon and celestial center in page coordinates.
4. **Path** — Where does the eye go? Mark → selected tool → typed line → send → stream of code → title → second request → sky → mark.
5. **Sound** — Which action deserves the deepest accent? The sky changing. Reserve the strongest low hit for that instant.

Design the payoff first. Place the two states on top of each other and toggle visibility. If unrelated details jump, register the plates or redraw them from common paths. If the change is invisible at 320 px wide, change silhouette, luminance or scale before adding effects. Next design the opening and end frame. Only then connect them.

For a reference video, sample every half second, then bracket the fastest moves at source frame rate. Record subject bounds, the leading edge, camera direction, acceleration, peak contrast, landing and hold. Identify what continues through the transition. Borrow those relationships. Make original copy and artwork appropriate to the user's subject.

## Timing map for the 17-second master

Times are seconds. Overlap is deliberate. At 60 fps a tenth of a second is six frames. Use one clock for everything and derive the pose at t = frame / fps. Never integrate velocity once per rendered frame. Seeking and rendering at another fps should produce the same pose at the same time.

| Window | Action and exact handoff | What to check |
| --- | --- | --- |
| 0–1.60 | A nine-petal mark unfolds as the camera eases back. The serif name starts at 0.15. Letters clear at 1.14–1.46, the mark travels toward center and clears by 1.60. | See one lockup before it disperses. |
| 1.40–2.71 | Three 280×100 tools fan out from center to offsets −300, 0, +300 by 2.01. Pointer travels 1.96–2.54. Left tool turns white at 2.42. Group scales to 1.07. | The target reads as selected before it changes shape. |
| 2.62–3.29 | Match the selected center at x = 960 − 300×1.07 = 639, y = 540. Bring in a white shell at 2.65–2.71 and retire the old pill at 2.71. Expand to 1220×304, radius 36. White recedes by 2.96. | No duplicate label or flash of background in the seam. |
| 3.18–5.55 | Type the request until 5.03. Zoom out from 1.70 to 1.04 and unwind −0.07 rad over 3.30–5.14. Pointer arrives 80 ms before contact at 5.55. | Keep the leading words in view as the line grows. Allow 0.52 s after typing. |
| 5.49–7.54 | Prompt travels left starting 5.57. Fourteen rows enter from the right, with 71 ms between starts. Group y = 540 − 440(t − 6.46). Exit begins 6.52. | Suggest the build in progress. The moving text is illustrative. Show essential code separately if viewers need to read it. |
| 6.65–9.08 | Page arrives from 730 px right, angle −0.25 rad and shear −0.24 resolve by 7.86. Title begins 7.12. Description and control follow. Let the whole page breathe. | At 8.52 the title, action and artwork should read together. |
| 9.08–10.12 | Pan the page +210 x, −413 y and enlarge it while the input rises from below over 9.12–9.99. | Keep part of the previous result visible above the new request. |
| 10.04–12.14 | Type until 11.55. Input grows 1.06 → 1.25, sliding 172 px left. Second press at 12.14. | Verify the pointer still hits on the moved panel. |
| 12.10–13.07 | Return the page, dismiss the input down, shift the environment 12.13–12.92, wipe the page 12.23–13.04. | The light anticipates the wipe. The sky changes without moving the mountains. |
| 13.07–14.25 | Hold the revised result with gentle drift. | Compare to 8.52. Is the request visibly satisfied without explanation? |
| 14.25–17 | Page lifts 1220 px by 15.23. Light recedes 14.55–15.46. Mark rises from 14.68. Closing line starts 14.95. | Leave time for the last character and the audio tail. |

These are measured starting points for this composition. When changing the duration, protect reading and result holds first. Compress travel or drop a beat before speeding up the whole film. For long mandatory copy, split by phrase, extend the shot, then move dependent cues.

## Build motion that survives editing

### Curves and camera

Use p = clamp((t − start)/(end − start), 0, 1). For a planned camera move use p³(10 − 15p + 6p²). It leaves and arrives with zero velocity and acceleration. For a responsive entrance use 1 − (1 − p)⁴. Compute each property as start + (end − start) × eased progress. A new ease on every tiny segment creates a series of stops. Across an uninterrupted pass, animate a single parent over both shots and let children hand off inside it.

Work in 1920×1080 design units. Draw each component around a local origin. Save, translate to the desired screen anchor, rotate, scale and shear, draw children, restore. Set the canvas resolution scale once. For a local point q and desired screen position s, use translation = s − R × S × q, including shear in S. Recompute during the zoom. This prevents a target from drifting as the camera closes in. An affine shear suggests a tilted card. Use a projective transform for true perspective.

Separate motion by depth. In Forma the distant light rotates around −0.42 rad with 0.24 sin(0.73t) variation, moves by (145 sin(0.88t), 99 cos(1.35t)) and darkens under the controls. The page carries the main move. Inside it, the title settles after the page starts. Keep the text still in its parent's space during reading. Disable drift first when a shot feels unsteady.

### Kinetic type

- Establish a display face and a utility face. Here Instrument Serif regular 208 carries the name, italic 224 the artifact, regular 99 the close. Inter 54 carries the request, 31 the description and 26 the control. Reserve the most expressive face for the payoff.
- Measure in the actual font with the final tracking. Place glyphs at their **final** advances before animating. Use −0.038 em for the sample display text. Letter i starts i × 0.041 s later and settles over 0.62 s with the quartic entrance. At progress k add (0.54 em, 0.75 em) × (1 − k), rotate −0.28(1 − k) radians and set opacity k. The line should seem to unwrap in one gesture.
- Last settle = line start + (glyph count − 1) × stagger + entrance duration. Subtract that from the exit time. If the word never rests, shorten the stagger or animate word groups. Preserve shaping for connected text by masking a complete run. Inspect italic overhangs, capitals and descenders.
- For typing, reveal the prefix by elapsed time. Measure that prefix to place the caret. Only the newest five characters are warm while typing. Restore the complete line to white and remove the caret on completion. Let the viewer read along. For dense or unfamiliar text, time a cold read and extend the hold.
- Give every line a job. Delete labels that narrate visible action. Keep functional controls, necessary attribution and accessible captions. Avoid tiny corner text, bottom rules, fake timestamps, ornamental grids and slogan slides that interrupt the action.

### Shape continuity and interaction

For pill → panel, keep the same center, fill and silhouette at the swap. Derive width, height, radius and position from one progress value. Clamp the radius to half the smaller dimension. Introduce controls after there is space. For unrelated silhouettes use an expanding mask through a shared feature. For a real contour morph, pair equal winding directions and corresponding landmarks before interpolating points.

The send button is centered at (513,70) inside the prompt. The pointer travels from (650,216) toward (522,80) with an extra −45 sin(πp) vertical arc. Its tip and the button share the prompt transform. At press time c scale the button by 1 − 0.17 exp(−(t−c)²/0.0025). The pointer compresses too. Inspect c ± 0.10 s. Show contact before the result becomes unmistakable.

Clip both landscapes to the same rounded page. Draw day, then clip night to a polygon whose left boundary runs from (x,−400) to (x−345,400), with x = 1690 − 2620 × eased progress. Extend past both edges. Restore the mask before drawing the live title and controls. Animate the surrounding light slightly earlier. A wipe reads as a change inside a world when its fixed geometry survives.

### Artwork and finish

[art.py](../templates/forma/art.py) builds the light from five bent bands, each with a steep bright edge, broad falloff and soft core. Two color ramps use the same field. Eight irregular ridge profiles are generated once with seed 42, then shaded twice. Sun center is (73.5%,44%) with aspect-correct radius 21.5% of height. A second offset disc cuts the crescent. Darken the type side and keep the luminous subject opposite. Apply fine grain to the plates once so it travels with the artwork.

Render opaque frames. In fast windows the master averages three poses at t − 5.7 ms, t and t + 5.7 ms. Accumulate sample j with alpha 1/(j+1) starting at j = 0. Downsample the result to 240×135 and screen it back at 16% for bloom. Review white type and black levels after encoding. Reduce bloom if contrast suffers. Avoid blurring text during a hold. Update the fast-window list when moving a transition.

## Sound direction and cue sheet

Use [score.py](../templates/forma/score.py) as a working 48 kHz stereo session. Its five building blocks are put (position in time and stereo), pulse (weight), key (contact), move (air) and chord (harmony). Keep an event list even when using recorded material. Edit events when picture timing changes.

| Picture | Sound construction |
| --- | --- |
| Opening | A 110 Hz foundation with 164.81, 246.94 and 329.63 Hz above it. Stagger voices by 25 ms. A soft 55 Hz pulse at 0.18 adds weight. |
| Select and expand | Low movement begins at 2.55, dry contact at 2.67, a quieter release 64 ms later, low pulse at 2.71, chord at 2.72. Staggering separates touch from response. |
| Requests | Distribute 39 and 20 candidate taps across 3.18–5.03 and 10.04–11.55. Omit every fourth starting with the third. Jitter ±10 ms with seed 77 and vary gain 0.093–0.21. Keep the key texture below the deliberate clicks. Refit to new typing rhythms. |
| First send and build | Contact 5.53, pulse 5.55, harmony 5.62. Thirteen quiet ticks from 5.79 spaced 82 ms pan across the code. Remove these with the code scene. |
| Page landing | Broad movement from 6.56 for 1.12 s. Add a 49 Hz impact and open chord at 7.32 while the title resolves. Let the following hold stay quiet. |
| Revision | Shift at 9.02, change harmony at 9.62. Second contact 12.12, small pulse 12.14. Place the chord at 12.47 and strongest 55 Hz pulse at 12.55 near the center of the wipe. |
| Close | Last movement starts 14.26. Return to the opening harmony at 14.97. Fade the final 400 ms and inspect the last samples. |

For a dry key combine filtered noise at 760–3100 Hz and 230–680 Hz with exponential decays of about 8 and 20 ms. For air use mostly 80–440 Hz and a trace of 670–2430 Hz, with a sin³ envelope that peaks during travel. The pulse has a fast pitch drop and a weak second harmonic for small speakers. A short filtered stereo impulse adds space after a 20 ms gap. Avoid assigning the same sweep to every object. Try muting all movements and restore only the ones that improve direction or impact.

The bundled render measured about −16.8 LUFS integrated and −1.8 dBTP after AAC. Treat those as comparison values for this cut. Follow the actual delivery spec. Listen for audible clipping, fatiguing ticks, smeared attacks and a cut-off tail. Metering cannot judge taste or intelligibility. For narration or external material use the [sound and voice guide](sound-and-voice.md).

## Transfer the technique to a different film

**Typography-led concert announcement, 8 s.** Use the actual event name and date. 0–1.6 s, pull back from the curved counter of a display letter until the artist name reads. 1.6–3.2 s, let the line hold as a light passes behind it. 3.2–4.2 s, push through that same counter, expanding its outline into a matte for stage footage. 4.2–6.1 s, follow a performer or a moving beam. 6.1–8 s, settle on the date and venue against the dark side of the shot. Use one musical downbeat as the mask opens. Reuse layer, kinetic and the local anchor calculation. Omit all UI and typing.

**Photo editor, 12 s.** Start on the photograph. Pull back to reveal the selected adjustment. Drag a handle over 2–5 s using the same normalized value for its position and the actual image effect. Hold 5–6.5 s. Compare the registered original and edit using a moving divider at 6.5–9 s. Expand the edited image to fill the screen for the remainder. Reuse scene's shared clip and the second reveal. Use a short mechanical detent at the snap point. Preserve the subject's eye position through the crop.

**Data story.** Keep one scale fixed. Carry a point into a highlighted series, then into a label attached to the measured endpoint. Time the move to the comparison. Replace ornamental background motion with an unobtrusive field. A viewer must be able to read values and units during the hold. Verify the source data independently.

## Diagnose the first thing that fails

| Symptom | Fix and retest |
| --- | --- |
| Looks like separate slides | Freeze both sides of the cut. Match one edge or landmark and its direction of travel. Overlap the parent move with the incoming object. |
| Everything floats | Keep the result still for a beat. Remove secondary rotation and breathing. Reintroduce one slow depth cue if needed. |
| Eye goes to the wrong place | View a small grayscale still. Lower competing brightness, crop, or delay the next entrance. Avoid adding arrows or explanatory labels. |
| Prompt appears to jump | Inspect the contact strip. Compare the outgoing bounds after parent scaling with the incoming bounds. Align centers, radius, velocity and opacity. |
| Cursor misses | Draw a temporary cross at the local hit point. Transform it with the button. Place the cursor tip there at contact. Remove the cross. |
| Letters pop or collide | Load the final font before measuring, measure the same runs used to draw, inspect tracking and use a whole-run mask if necessary. |
| Wipe flashes or doubles | Disable glow. Check mask overtravel, save/restore balance, identical art registration and a fully opaque base layer. |
| New brief still feels like Forma | Replace the metaphor, artwork, mark, palette, display face, bridge and sound material. Keep the timing logic only where it fits. |
| Preview judders | Compare the 60 fps master at native speed. Check frame count, timestamps and movement per frame before adding blur. |
| Audio feels generic | Solo contact sounds, align them to compression, drop repeated sweeps, vary physical material, then add harmony back. |

Review in order from thumbnail sheet, readable stills, transition strips, silent playback, audio alone, combined playback, encoded stream checks. On Forma inspect 2.71, 5.55, 7.36, 9.64, 12.14, 12.63 and 14.74 s. Use a one-frame step for contacts and 0.06 s for broad moves. After a fix, rerender the affected checks and verify the actual delivered file. Separate observed results from checks that were unavailable.
