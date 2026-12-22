---
name: keyform
description: Direct, produce, render, or critique motion graphics and hybrid video. Use for cinematic camera moves, seamless shape transitions, Forma-style films, footage edits, title sequences, kinetic type, brand animation, data stories, interface demos, 3D composites, sound design, narration, captions, or delivery.
---

# Keyform

## Fast path for cinematic motion

For a request like “make it like Forma”, “cinematic kinetic typography”, seamless shape transitions, or a polished product film, **read [the cinematic playbook](references/cinematic.md) and inspect [these frames](docs/forma.jpg) before coding**. Use the actual [Forma renderer](templates/forma/README.md) for a matching landscape prompt → result → revision story. For another subject, carry over the motion techniques and redesign the beats. Respect existing project tools. Do not insert a fake prompt, code, or product screen into an unrelated film.

1. Write one sentence naming the visible change. Pick the most important before/after pair. Plan one thing the eye can follow across each transition. Cut any scene that only restates the previous one.
2. For a matching brief, run `node <skill-root>/scripts/start-forma.cjs <new-project-directory>` from the user's workspace. Resolve skill-root from this SKILL.md. Work in the new directory. Run `npm ci`. Keep the working renderer and edit `brief.json` first. Replace the art, mark, controls and interaction as the brief requires. Check for leftover sample content.
3. Run `npm run check`. **Open** `out/frames.jpg`. Judge the opening, change and landing at thumbnail size. Read every intended line at full size. Keep the edges quiet. Remove filler, corner credits, decorative status text, bottom rails and repeated one-word slogans with periods unless specifically required.
4. Run `npm run check -- 2.71` for the shape handoff and `npm run check -- 12.63 0.06` for the wipe. Inspect the strips. Fix jumps at their source. Keep a moving control, its icon and its pointer under the same transform.
5. Run `npm run preview` then `npm run verify -- preview`. Check the encoded film for attention, timing and audio. For preview requests deliver the preview. For final delivery, correct issues, run `npm run render` then `npm run verify`, inspect the final encode and deliver it with editable source. Report what actually ran and any checks you could not perform.

For a new renderer follow the same review sequence using its equivalents. If the task is a critique, storyboard, or stills only, stop at the requested deliverable.

## Use the guides that match the project

| Need | Guide |
| --- | --- |
| Opening, strongest beat, and ending keyframes | [Visual direction](references/visual-direction.md) |
| Brief, story beats, editorial cuts, social versions or localization | [Production](references/production.md) |
| Footage, stills, tracking, mattes, color or retiming | [Footage and compositing](references/footage.md) |
| Script, narration, music, effects, mixing or captions | [Sound and voice](references/sound-and-voice.md) |
| Playback critique, continuity and loop seams | [Review](references/review.md) |
| Format, encoding, inspection and handoff | [Delivery](references/delivery.md) |

Use text, storyboards, or proxies to confirm the direction early. When a project has footage, voice, or both, align the edit around source action and phrasing before committing to frame-specific effects. Load the relevant guides as needed and follow the project's tools and conventions.

## Establish the brief

Decide what the viewer should remember after one watch. Identify the delivery surface, aspect ratio, duration, available assets and sound requirements. Respect existing brand guidelines. Use the user's words and data accurately. If the brief leaves room, choose a direction and state the assumptions in the handoff.

For a new visual direction, build three representative keyframes for the opening, strongest beat, and ending. Use actual copy, palette, composition, and rendering style. Read the headings in sequence and check whether each beat advances visually with the headings hidden. See the [visual direction pass](references/visual-direction.md) for what to check and how to review it with the user.

Lay out a timeline in seconds with a focal point, action and reading hold for each beat. Test the text at actual delivery size. If the user asked to approve the direction before animation, stop at the keyframes. If they asked for a preview, use the keyframes to refine the direction and deliver both.

## Pick the renderer

Inspect project files and installed tools. For an existing HyperFrames project, follow its composition, timeline and export conventions. Otherwise choose a tool that suits the scene. The small Canvas loop in [wordmark.cjs](docs/wordmark.cjs) shows how to draw frames and encode a GIF. For a standalone interface walkthrough, copy the [example](example/) into a fresh working directory before editing. Keep the installed skill intact.

## Choose a motion principle

Use the relevant guidance for the brief.

- **Kinetic type.** Read the line aloud and mark the stressed word. Give it the strongest change in scale, position or rhythm. Measure rendered glyphs, check descenders against masks and hold the full sentence long enough to read.
- **Brand animation.** Find a distinctive shape or negative space in the supplied mark. Let that shape drive the reveal. Resolve to the original geometry, spacing and colors. Compare the final frame against the source.
- **Data stories.** Verify units, dates and totals. Keep axes stable across comparisons. If a scale changes, make that change explicit. Keep labels attached to their values and distinguish interpolated motion from observed data.
- **Explainers.** Show the starting state, change one condition, then show its effect. Preserve the identity of each object across cuts. Test whether a viewer could follow the cause and effect with sound muted.
- **Interfaces.** Frame the task, lead into the target, settle, press, show the result, then reorient. Avoid moving the camera and reflowing the UI at full speed simultaneously. Use the actual product when available. Identify prototypes and sample data in the handoff. Keep private details out of captures.

## Build the timeline

Derive time from frame index / fps. Seed randomness and keep simulation steps deterministic. For a loop of N frames, sample phases 0 through (N−1)/N. Check position and velocity across the wrap by playing three repeats. Avoid a duplicate end frame.

Choose the one property that carries the idea. In [Breathing Room](studies/), the expanding gap makes the phrase physical. In the queue study, position tells you the order while color and letters preserve identity. Let supporting motion yield when the main action needs attention.

Preserve a visual anchor across a cut. Let the outgoing shape motivate the next composition. Use contrast to direct attention and hold on the result. Cut any closing line that competes with the takeaway.

## For interactive scenes

Share the same state transitions, data and drawing routines between a playable demo and the renderer where possible. Record input times in seconds and positions in logical UI coordinates. Derive each frame independently from frame index / fps. Use one transform for the product and pointer. Test the filmed clicks by hit testing on the actual interactive version, including alternative tabs, back paths and totals.

## Direct the eye

Start keyframes with the main subject and the words needed to understand it. Keep unused space clear. Add text where it serves the current beat, and place a label next to the object it identifies. Let a headline carry the beat on its own when a subtitle would say the same thing.

Leave corners and the bottom edge clear by default. Add lower thirds, persistent overlays, or tiny metadata only when the brief or the information shown actually calls for them. Captions and functional labels should be readable at the intended size. Before the full render, apply the [frame edit](references/review.md#edit-the-frame) to each keyframe and the busiest moment between them.

For pointer shots, try a 0.6–1.2 second curved pointer move, a short pause before contact and a subtle 80–140 ms press. Use a smooth quintic ease for the camera and shorter ease-outs for UI responses. Vary timing with distance and reading load. Check the first and last frames of masks, wipes and changes of scale.

## Score and verify

Before finishing, compare the cut with secondary layers muted or hidden. Keep a layer when it adds information, directs attention, or supplies a specific feeling the cut needs. Use speech where it adds context or perspective. Validate voice and sound in playback before calling a sound-led piece finished. If playback is unavailable, ship a clearly labeled draft when useful.

Use the [playback review guide](references/review.md) to check legibility, continuity and the loop seam. Fix the issue that changes what the viewer understands before polishing secondary movement.

Mark contact, acceleration, reveal and hold times. Choose a few events to emphasize. Vary material, weight and stereo position with the action. Leave room for silence. Introduce rhythm only when motivated by the subject. Watch muted, then listen separately where supported. Check encoded true peak, loudness, sync and end tails.

Render a contact sheet first. Step through risky transitions. Match the requested format. For a landscape video default to H.264, yuv420p, 1080p60 and AAC if audio is present. For GIFs, check the palette, frame timing, loop and file size. Decode the finished file, verify duration and inspect small playback. Report any unverified playback conditions.
