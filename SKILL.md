---
name: keyform
description: Direct, produce, render, or critique motion graphics and hybrid video, including cinematic UI demos, continuous camera moves and kinetic typography with shape transitions. Design sound effects, tactile product and UI sounds, Foley and synchronized mixes for animation or existing footage. Use for standalone SFX, cinematic transitions, character animation, interactive states, motion identities, broadcast graphics, music visuals, generative art, footage edits, kinetic type, brand animation, data stories, interface demos, 3D composites, narration, captions, or delivery.
---

# Keyform

## Start with the brief

For effects or an audio-only brief, go straight to [Choose and place sounds](#choose-and-place-sounds). For new visual work, choose one route below. For a narrow fix or critique, go straight to the affected guide. Respect the user's chosen direction and the existing project. Keep the installed skill intact.

For a short film with continuous camera movement, kinetic transformations or a supplied motion reference, start with [choreography](references/choreography.md). Identify the change, the anchor the eye will follow and the pair of frames that prove the result. If one of the following projects fits, take that route directly.

- **Bounce** animates a letter into a physical object, a curve editor and six studies. Use for a motion lesson or a requested Bounce variation. For an unrelated film borrow the relevant technique and replace the story.
- **Focus** follows one click from a control to a separate result. Use two registered screenshots. Identify the target and result in source pixels and keep the after state through the pullback. Use the actual app for live interaction tests.

Run `python <skill-root>/scripts/start-motion.py bounce NEW_DIRECTORY` or substitute `focus`. Follow [project setup](templates/motion/README.md). Edit the copy. Render and inspect the board and joins, repair the weakest handoff, then review the timed preview before the master. Never ship the sample as a new commission. For other briefs select only the relevant [motion atlas](references/atlas/README.md) rows.

1. Choose a [job](references/atlas/jobs.md), [look](references/atlas/looks.md), [method](references/atlas/methods.md), [surface](references/atlas/surfaces.md) and [sound approach](references/atlas/sounds.md). These are independent choices. Use the tables directly or run `python <skill-root>/scripts/atlas.py --list all` then query selected keys. Resolve skill-root from this SKILL.md.
2. Describe the starting state, change and landing. Set a timing source such as dialogue, a beat, a gesture, a simulation or a user action. State what remains fixed. For an unfamiliar style use the atlas's reference analysis and test a short fragment.
3. Choose a renderer that can deliver the actual requested medium. Borrow only applicable techniques from the [ten studies](studies/atlas/), [dashboard](example/), [footage sample](studies/field-note/) or [cinematic playbook](references/cinematic.md). Use [Forma](templates/forma/README.md) for a matching prompt-driven website story or an explicit request for it. Never add a sample brand, prompt, code bridge, cursor or sunset to an unrelated brief.
4. Build and inspect the key poses and hardest transition before polishing. Apply the rejection tests from the selected rows. Remove anything that competes with the subject. Check at delivery size and speed. For interactive work test interruption, keyboard operation and reduced motion. For a user-requested storyboard or draft, stop at that deliverable.
5. Verify the actual output, supply editable sources and disclose untested conditions. Distinguish a written recipe, a rendered example and a tested runtime implementation.

For product commercials, follow the [interaction review](references/review.md#prove-the-interaction-in-a-product-commercial). Verify each promised action is actually visible at phone size. Review quiet_spans from the inspector and justify each long hold. For simulated media controls derive all displayed state from a [single clock](studio/player.py).

## Run the tools when the brief fits

For short type, photo, chart and abstract sequences, read [Studio](studio/README.md). Copy the nearest JSON example into the user project, replace sample content and run `python <skill-root>/studio/keyform.py plan BRIEF OUTPUT`. Set locked to true for a fixed time or type constraint. Inspect plan.json, board.jpg and the join sheets. Repair problems and rerun. Use preview for the timed pass and render for the master. Inspect the encoded file and report adjustments. Never deliver a sample as a new client project.

For supplied footage or another renderer's output, `python <skill-root>/studio/keyform.py inspect VIDEO OUTPUT` produces samples.jpg and motion.json. Compare the fastest change and longest hold with the intended beats. Treat motion estimates as clues. Watch the original before identifying a cut or a camera move. For a Forma-style request keep the [Forma workflow](templates/forma/README.md) and use the inspector as an additional review tool.

## Choose and place sounds

Leave silent briefs silent. For product and interface work with sound, default to the clean, tactile feel of the [eight-second product sequence](sound/product.wav) unless the brief sets a different direction. Use `"palette":"product"` in Studio or a motion track. Adapt the [editable example](sound/product.json) to the actual gestures. Leave holds quiet.

- Use `tap` for a light press, `dial` for stepped rotation, `slide` for travel, `dock` for seating, `latch` or `snap` for a lock and `peel` for protective film. Reserve `confirm` for the visible result. Avoid doubling a built-in stop.
- Start with supplied recordings or the [offline library](sound/index.html). Its [52 effects](references/atlas/effects.md) each have two edited WAVs. Listen to both for important actions. Use the chosen file directly from `sound/library/` or specify the same take in a cue such as `{"effect":"dock","take":"b","frame":42}`. Match contact to compression, the crest of travel to maximum speed and the release to the object's settling motion.
- With the [sound tools](sound/README.md), run `python <skill-root>/scripts/sfx.py audition dock OUTPUT --takes 2` or `python <skill-root>/scripts/sfx.py render SHEET OUTPUT`. Use the skill's existing virtual environment when present, including its Scripts or bin directory on PATH for FFmpeg. Write outputs in the user project. For a standalone effect deliver the chosen audio.
- If no take fits, follow the [recording workflow](references/sound-design.md#choose-a-source) to source free, licensed audio. Keep [credits](sound/CREDITS.md) with the edit. Use synthesis for an intentionally synthetic sound.

## Use the guides that match the project

| Need | Guide |
| --- | --- |
| Opening, strongest beat, and ending keyframes | [Visual direction](references/visual-direction.md) |
| Brief, story beats, editorial cuts, social versions or localization | [Production](references/production.md) |
| Footage, stills, tracking, mattes, color or retiming | [Footage and compositing](references/footage.md) |
| Sound effects, material, motion timing, sample sources or mixing | [Sound design](references/sound-design.md) · [Playable library](sound/index.html) |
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

For a scored cut, follow the [listening checks](references/sound-design.md#audition-and-repair). Audition the loudest event in context, keep the simplest version that reads and render the editable sheet with stems. Check encoded true peak, loudness, sync and end tails. Report whether you actually listened.

Render a contact sheet first. Step through risky transitions. Match the requested format. For a landscape video default to H.264, yuv420p, 1080p60 and AAC if audio is present. For GIFs, check the palette, frame timing, loop and file size. Decode the finished file, verify duration and inspect small playback. Report any unverified playback conditions.
