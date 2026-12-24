---
name: keyform
description: Direct, produce, render, or critique motion graphics and hybrid video, including cinematic UI demos, continuous camera moves and kinetic typography with shape transitions. Design sound effects, tactile product and UI sounds, Foley and synchronized mixes for animation or existing footage. Use for standalone SFX, cinematic transitions, character animation, interactive states, motion identities, broadcast graphics, music visuals, audio-reactive graphics, procedural fields, generative art, footage edits, kinetic type, brand animation, data stories, interface demos, 3D composites, narration, captions, or delivery.
---

# Keyform

For new work start empty. Never copy a finished project, sample JSON, brand, shot order or demo code. Keep the installation unchanged. For edits preserve the supplied project and its renderer. For critique, sound-only and storyboard requests stop at the requested deliverable.

## Transfer style without copying a film

For original animation or a style reference, read [Direct the motion](production/direction.md). Keep the reference’s visual relationships and rhythm. Choose fresh subject matter, framing, movement and payoff from the brief. Identify what the viewer can actually see change. When extending a film, use the extra time for a new action and its consequence.

The [field guide](production/README.md#independent-effects) covers native procedural strands, particles, selective bloom and audio-driven signals. Use only what the material calls for. These controls are optional. No fixed sequence, motif, color scheme or score. Try one property on one subject before layering several effects.

## Make an original film in one user turn

Use the Python environment with [production dependencies](production/README.md). Run the absolute path to this skill’s `keyform` executable, abbreviated below. Put output outside the skill.

1. Run `keyform doctor` and `keyform new PROJECT`. Fill brief.json with the user's exact goal, duration, assets, claims, locks and delivery specs. Choose reasonable defaults for gaps. Identify mock data. Never invent real product behavior.
2. With references run `keyform analyze VIDEO OUTPUT` for each. Review the original and the fastest move and longest hold. Extract timing, hierarchy, materials, light, sound contacts and what the eye follows. Leave the source plot, brand, assets and sequence behind.
3. Fill direction.json. Develop three distinct ideas using a property unique to the subject. Score relevance, originality, visual potential and feasibility from 1 to 5. Choose the highest total. Name one observable change and the two frames proving it. If swapping the name still sells an unrelated product, rethink it.
4. Fill storyboard.json using one subject, visible action, purpose and handoff per beat. Compose the opening, strongest beat and ending first. Alternate travel with reading time. Vary density. Follow an object through a change of scale. For a UI show the action, consequence and held new state. Keep a single clock.
5. Read the [compact field guide](production/README.md) and author timeline.json using independent primitives. Use a short local script for repeated geometry. Reuse an event for related gesture, outcome and cue. Use real assets when available. Choose the native renderer or [atlas](references/atlas/README.md) for unsupported work. Start those projects blank too.
6. Run `keyform validate PROJECT`, inspect the hero with `keyform still PROJECT`, then `keyform board PROJECT`. Inspect board.jpg and layout.json at phone size, especially joins. Hide titles mentally and test the proof. Correct the weakest transition before polishing. Run `keyform preview PROJECT`, watch at normal speed and muted, then listen if applicable. Text-only agents read review.json and flag visual judgments as unverified.
7. Repair problems internally. Use `keyform repair PROJECT` for unlocked sizing. Fix composition, timing and story in the source files. Respect locks. Limit automatic repair cycles to three. Leave unresolved issues visible. Run `keyform render PROJECT`, `keyform review PROJECT`, then `keyform package PROJECT`. Deliver the verified master and editable archive. Report assumptions, simulations, corrections, outstanding warnings and checks actually performed.

## Load only what the task needs

- [Direction](references/visual-direction.md) · [Choreography](references/choreography.md) · [Editorial](references/production.md)
- [Footage](references/footage.md) · [Interaction review](references/review.md) · [Delivery](references/delivery.md)
- [Sound](references/sound-design.md) · [Voice and captions](references/sound-and-voice.md). Keep silent briefs silent. Use supplied or licensed assets with credits. Use the Sound plugin for new generation. Leave room around important contacts.
- Existing Studio projects use [Studio](studio/README.md). Only an explicit request to maintain a named legacy study uses `keyform legacy STUDY DIRECTORY`. Keep studies outside new work.
