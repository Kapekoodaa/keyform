# Direct the motion

Use this page for original motion graphics and style transfer. Begin with the user's material and a blank project. The controls below are independent. None sets the scene order, motif, soundtrack or palette.

## Translate the reference

Watch once muted and once with audio. Record a precise observation in each relevant column of direction.json using its existing prose fields. Use units relative to frame height, subject size and seconds so observations transfer across formats.

| Field | What to keep | Decision for this subject |
| --- | --- | --- |
| signature | What the eye tracks across a cut | Which edge, surface, gesture or datum carries meaning? |
| look | Contrast, type hierarchy, light falloff, negative space | What material would naturally produce those properties? Where must it stay quiet? |
| motion | Travel time vs hold, velocity at contact, change in scale | Which action causes the camera to move? What must remain still? |
| proof | How the viewer recognizes a change | Which two timestamps show the cause and the new state without captions? |
| rationale | The relationship of audible accents to action | Which contacts need Foley? Which need silence? |

In rationale name two recognizable elements you are leaving behind. Keep requested brand assets, copy and explicit locks. Differentiate the three concepts through **what changes**, **where the viewer stands** and **how the change resolves**. Three palettes on the same sequence are one idea. If the storyboard reads like the source with nouns swapped, reconsider the mechanism before generating layers.

## Compose a proof first

1. Set storyboard.hero to the most informative moment. Compose it with a single identifiable subject and its result. Run `keyform still PROJECT` and inspect still.jpg first at thumbnail size, then full size.
2. Remove decorative motion mentally. If the benefit disappears, connect a real input to a visible consequence. For software, show an edit, its effect on the output and enough of the changed state to recognize it. For a longer cut, add a meaningful decision, constraint or comparison. Replaying a reveal fills time without teaching the viewer more.
3. Check both ends of the change with `keyform still PROJECT --at SECONDS`. Each invocation replaces still.jpg. Align a shared anchor. At a cut preserve its position or exit velocity. For a push, place the next subject in the camera's destination before moving. Track the object through the move, then settle the camera while the audience reads.
4. Compose sound to the same events. Align the audible peak of a recording to contact by starting the cue earlier by its measured lead-in. Leave a gap before a significant impact. Check with headphones and once on a small speaker. Use the Sound plugin for new generation. Keep user-supplied silence.

## Choose a technique by the problem

| Problem | First adjustment | Check |
| --- | --- | --- |
| Text drifts or jitters | Keep the local origin fixed. Reveal the full line through a mask or use word entrances. | Inspect the line near the midpoint and after it settles. Leave the final line long enough to read aloud. |
| Movement feels mechanical | Use linear for constant travel, out for arrival, smooth for a stop at both ends. Put one intermediate key just before contact. | Watch the fastest four frames. Avoid spring on the entire camera. |
| Everything occupies one plane | Separate near and far root depths. Pan slightly and inspect parallax before introducing focus or shutter. | Keep the point of action sharp. Depth changes size as well as drift. |
| Light overwhelms detail | Put bloom on the emitter. Keep lettering and adjacent fine lines separate. Reduce bright area or stroke before reducing contrast everywhere. | Compare the brightest cue with bloom set to zero. A readable core and a fading halo should both survive. |
| Repetition looks synthetic | Use a seeded field when many elements share a physical behavior. Vary density, local phase and spread. | Pause and seek back. Keep the seed fixed and inspect a phone-sized preview for flicker. |
| Everything pulses | Choose a single visible property with a causal link to the sound. Reduce factor. Leave camera and copy steady. | Compare the reactive peak listed in review.json with a quiet frame. |
| Brief calls for a quiet or tactile look | Use restrained color, hard edges, occlusion and relative motion. | Skip emissive effects if the material does not emit light. |

The native renderer makes designed motion graphics. A procedural field produces a stylized surface. Use an authored simulation or 3D plate for accurate collisions, fluid dynamics, physical reflections or perspective. Do not claim that a staged UI is a live product recording.

## Read the result

Check board.jpg across joins. A useful transition hands attention from one particular object to another. If each scene could be reordered without losing meaning, rewrite the causal chain. Validate the strongest beat at actual output size, play normal speed with and without audio, then review the encoded master. Resolve or disclose warnings. A successful encode proves technical properties only.
