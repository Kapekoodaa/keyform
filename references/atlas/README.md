# Motion atlas

Select one row from each relevant table. Read a row as a starting hypothesis. The user's brief, real content, available tools and delivery requirements take priority. A specific style or technique can change from shot to shot if the story motivates it.

| Decision | Table | Question |
| --- | --- | --- |
| Purpose | [Jobs](jobs.md) | What must a viewer understand, feel or do? |
| Art direction | [Looks](looks.md) | What makes a paused frame recognizable? |
| Animation | [Methods](methods.md) | Which property changes and what stays fixed? |
| Destination | [Surfaces](surfaces.md) | Where must this play and what can fail there? |
| Audio | [Sounds](sounds.md) | What sets the timing and what needs space? |
| Individual cues | [Effects](effects.md) | What can we hear move, touch or change? |

Read directly or run the zero-dependency Python lookup from the checkout. Use --list all for exact keys. Repeat a flag to compare approaches. Search is literal and case-insensitive.

```sh
python scripts/atlas.py --list looks
python scripts/atlas.py --search silhouette
python scripts/atlas.py --effect tap --effect mouse
python scripts/atlas.py --job documentary --look paper-collage --method multiplane --surface vertical-short --sound voice-led
```

## From choices to a cut

Write a short working plan. Fill every shot with a real subject, an initial pose, an action, a final pose, duration, sound cue and a specific reason to reject the shot. Decide what can be removed. For an open brief, compare two directions with different staging and timing, choose the stronger one, then build it. Alternate directions need not become extra deliverables.

**Conflict order.** Protect factual meaning, safety, accessibility and required content first. Meet the destination's technical limits. Preserve the subject's legibility and the timing of the performance. Adapt style and effects last. For example, put the grit of a distressed print on the scenery and keep the chart's labels clean.

**Unknown styles.** Identify the period or material, composition, shape vocabulary, edge quality, palette, lighting, texture scale, temporal cadence and editing pattern. Study appropriate references if available. Reproduce the mechanism with original content. Test a representative two-second fragment. Document which characteristics survived at delivery size. Use this same process for local traditions, emerging styles and hybrids the tables do not name.

**Pick an implementation.** Use the project's existing renderer if it supports the needed output. SVG and CSS work well for scalable controls. Canvas and Pillow suit deterministic frame rendering. Blender handles occlusion, lenses, material response and dynamics. Use a compositor for mattes and tracked footage, an editor for speech-led cuts and a runtime for user-driven states. A rendered mockup of an interaction is a different deliverable from an interactive file. Identify which one was built.

## Worked combinations

### Archive portrait for a phone

Use documentary, paper collage, multiplane, vertical short and voice led. Obtain the actual narration and two cleared photographs. At 0–2 s, show the full first photograph while the speaker identifies the place. At 2–5 s, follow the speaker's gaze into the second image with a hard match cut. At 5–8 s, shift a separated foreground 24 px and the background 6 px to expose a detail. Keep documentary evidence intact. At 8–11 s return to the full photograph and let room tone continue. Replace times with the recording's phrase boundaries. Check the crop with captions enabled. See [footage](../footage.md).

### Music poster on an LED wall

Use animated poster, Swiss grid, procedural geometry, LED wall and music led. At 120 BPM one 4/4 bar spans two seconds. At 30 fps block four bars over 240 frames. Hold the event name on the first, phase a shape across the second, invert figure and ground once on the third and return by the fourth. Keep date and venue stationary. Run at venue resolution and remove strokes that shimmer. Use [layout or typecut](../../studies/atlas/) for the first timing test.

### Physical mechanism in an exhibit

Use technical assembly, photoreal CG, 3D object, kiosk and silent. Begin assembled. One visitor action exposes the mechanism along actual axes. Stop at an intermediate position to explain a physical constraint. Permit reversal from any point. Reset after inactivity without trapping focus. Use actual dimensions, test for collisions and inspect from seated height. Start with the [Blender study](../../studies/atlas/sculpture.py) for lighting only.

### New hybrid with no exact entry

For a woven weather map, choose map journey, organic, path following and the actual destination. Treat each strand as one path sampled at equal distance. Alternate over and under with short masks at crossings. Keep thread width independent of wind speed unless it encodes a documented unit. Set reveal speed from the data time base. Test a dense crossing and a calm interval first. Supply a legend and a still alternative. This adapts the method without implying a new stock template exists.

## Review and handoff

Inspect the starting, busiest and finishing states. Then inspect the weakest transition at full cadence. On interactive work also check cancellation, replay, focus and a still alternative. Avoid rapid flashes and large high-contrast oscillations. Use appropriate analysis where photosensitivity compliance is required. Never claim broadcast, installation or device acceptance from a desktop proxy alone. Follow [review](../review.md) and [delivery](../delivery.md).
