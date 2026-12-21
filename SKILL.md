---
name: product-motion
description: Direct and render short product walkthroughs with kinetic type, working UI, purposeful camera moves and synchronized original audio. Use when making, reviewing or refining a software demo video.
---

## Pick the renderer

Check the project files and installed tools. If the project already uses HyperFrames, follow its local composition and rendering instructions. Apply the shot planning and review steps below to that timeline. For a standalone demo, copy the example into a fresh working directory before editing and building. Keep the installed skill intact.

## Choose the moment

Write the question the viewer should be able to answer after one watch. Pick a path with a visible result and work backwards to the first click. Use the actual product when available. Clearly identify prototypes and sample data in the handoff. Keep private details out of captures.

## Build a sequence

- Establish the goal with one readable line or action. Show the input, the response, and the moment the viewer gains control.
- Preserve one anchor through a scene change. In the example the green Open button expands to cover the cut and reveals the app.
- Give each click an intent. Show the whole layout first. Lead into the target, settle, press, show the result, then reorient. Avoid moving the camera and reflowing the UI at full speed simultaneously.
- Hold on the evidence. Reuse the values the viewer just discovered in the ending. Remove any closing line that competes with the takeaway.

## Make the UI work

Share the same state transitions, data and drawing routines between a playable demo and the renderer where possible. Record input times in seconds and positions in logical UI coordinates. Derive each frame independently from frame index / fps. Use one transform for the product and pointer. Test the filmed clicks by hit testing on the actual interactive version, including alternative tabs, back paths and totals.

## Direct the eye

Choose type and color for the product. Reserve the strongest contrast for the current action. Inspect the video at a quarter of its width. Remove redundant counters, tiny decorative labels, edge lines and generic corner marks. Keep essential context legible during close-ups. If an important value disappears on a push, show it clearly before or after.

Try a 0.6–1.2 second curved pointer move, a short pause before contact and a subtle 80–140 ms press. Use a smooth quintic ease for the camera and shorter ease-outs for UI responses. Vary timing with distance and reading load. Check the first and last frames of masks, wipes and changes of scale.

## Score and verify

Mark contact, acceleration, reveal and hold times. Choose a few events to emphasize. Vary material, weight and stereo position with the action. Leave room for silence. Introduce rhythm only when motivated by the subject. Watch muted, then listen separately where supported. Check encoded true peak, loudness, sync and end tails.

Render a contact sheet first. Step through risky transitions. Export H.264, yuv420p, 1080p60 and AAC for a landscape master unless otherwise requested. Decode the finished file, verify duration and inspect small playback. Report any unverified playback conditions.

## Example

See example/README.md for the runnable Tempo project. Adapt its timing and state model to the new story. Choose the art direction independently.
