# Sound design against action

Start from the event the audience needs to believe. For a mechanical button, a spring moves under a cap, hits a stop, then returns. For a successful upload, the important event may be a change of state with no implied physical source. Give those moments different sounds. For an audio-only request, work from its intended use, playback device, length and loop constraints.

## Establish a palette

Identify the listening position, material, dynamic range, one sound to remember and the quietest interval. Borrow one motion or texture from the identity. Keep that relationship through variations. Compare [recipe cards](atlas/effects.md) by ear before committing to a family.

| Direction | Start with | Leave out first |
| --- | --- | --- |
| Product | Felt slide, one precise dock or detent, then a soft confirmation on success | Constant ticks, long tails and a second hit on a stop already in the recording |
| Minimal | Short felt contact, low air, a single plucked result | Routine sub drops and hover sounds |
| Brutalist | Dry stamp, abrupt gaps, a heavy support only on the biggest word | Long reverbs |
| Cinematic | Soft movement into a weighted landing and a delayed chord | Full-range hits on every cut |
| Playful | Rubber compression, elastic pitch and smaller rebounds | Identical bounce samples |
| Editorial | Page fibers, sleeve movement or a shutter tied to the image | Mechanical sounds without a source |
| Glass | Brief edge, restrained inharmonic ring, a diffuse tail | Stacked high bells |
| Retro | Key travel, stepped packets and tightly gated interruptions | Constant glitch beds |

Use these as listening directions. The engine's `palette` option supplies initial choices for tracks and Studio automation. Custom cues always keep their explicit choices.

## Put markers on the right clock

- **Contact.** Find the frame of compression or first visible resistance. Place the sharp attack there. If a recording has 40 ms of lead-in, trim it or start 40 ms earlier. Preserve a useful pre-contact scrape. Check the attack against the frame at full speed.
- **Travel.** Mark start, maximum screen speed and stop. A whoosh peaks near maximum speed. For a reverse swell, subtract its duration from the arrival time. Pan with the subject in screen coordinates after camera motion. Reduce travel on small UI moves.
- **Consequence.** Time confirmation to the visible result, even if it is delayed from input. For typing, mark phrase boundaries and emphasize changes of rhythm. Avoid a fixed-rate tick under every glyph.
- **Release.** Put a second, smaller strike on a visible rebound. Let a true hold settle. When the room changes, carry only the tail that belongs across the cut.

Use the animation's clock whenever available. [Studio](../studio/README.md) resolves effects after layout and duration repairs. For other renderers, sample transforms or export event markers to a [cue sheet](../sound/README.md#motion-tracks). Footage analysis can suggest a region to inspect. A large pixel change alone cannot identify a collision.

## Build a sound from the inside out

Start dry with the defining layer. Solo it, then add only what the picture still lacks. A convincing attack often survives after the weight and space are removed.

| Job | Starting point | Tune by ear |
| --- | --- | --- |
| Contact | A clean, close recording of the object meeting its surface | Harder surfaces tend to keep upper partials longer. A soft pad absorbs them. Vary strike point and pressure before adding pitch sweeps. |
| Body | A lower resonance a few milliseconds behind the tip | Adjust the size of the support separately from the edge. For a small switch, try removing everything below 120 Hz. |
| Motion | Low turbulence with a shorter upper band, or a close fabric recording | Crest the upper band slightly earlier. Narrow the stereo excursion if the whole mix lurches. |
| Space | A direct sound, then quiet early reflections and a darker return | Move distant sources back with reduced direct level, softened highs and a greater proportion of room. Keep one coherent space per scene. |
| Identity | An interval, breathing envelope or distinctive rhythm | Tune to the existing music. Check the silhouette with the music muted and on a phone. |

**Worked reveal.** In [reveal.json](../sound/reveal.json), the lens comes into focus at frame 49. The reverse swell starts at 1.25 s and ends at 1.70 s. Frame 102 at 60 fps is the edge contact. A padded support follows at +5 ms and the harmonic bloom enters at +40 ms. The impact already contains low weight. Try removing the glass, then the chord, at matched volume. Retain the layers that clarify the edge and scale. Do not copy this timing onto another cut.

**Worked interface.** In [hybrid.json](../sound/hybrid.json), trim the recorded switch to the tooth, let a sleeve follow the drawer and put a muted stop at the end of travel. Confirmation follows the state change, well after contact. Compare the dry [switch](../sound/library/mouse-a.wav) with the layered [press](../sound/library/tap-a.wav) and choose based on the visible mechanism.

**Product motion.** [Listen to the sequence](../sound/product.wav) and read [product.json](../sound/product.json). The tray travels from 0.40 to 0.91 s and the dock lands at 0.89 s. Dial A rolls into a stop. Dial B separates four detents. When the teeth occur at different times, [place individual recorded contacts](../studies/sound/dial.py) on the actual frames. For a quieter cut, first remove the confirmation, then the second air pass.

## Choose a source

1. **Audition the library or approved project recordings first.** Run `python scripts/sfx.py show dock` and `python scripts/sfx.py audition dock ../dock-test --takes 2` from the skill root. Listen to both WAVs and to the chosen edit in context. Set `take` explicitly. A and B use different cuts, performances or source combinations.
2. **Find a free recording or record Foley** for recognizable materials, rooms, people or irregular action. Search by object, verb, size and perspective, such as “small ceramic cup set on oak close dry”. Search [Freesound](https://freesound.org/) or [Openverse](https://openverse.org/) with the CC0 filter for portable sounds. Check the original file page and license. Free downloads can have limits on sharing individual files. Prefer an original WAV when available. Label compressed previews honestly. Import a cleared file with [the local tools](../sound/README.md#recordings-and-generated-sources). For a recording session, capture a few takes at different force levels and a quiet room bed. Keep the original file. Audition clean attacks, noise, clipping, tails and background voices. Check permission for the intended use and redistribution. Preserve the source URL or session ID, creator, license and edits. When source distribution is restricted, supply relinking instructions instead of packaging that recording.
3. **Synthesize deliberately** for an abstract tone or a missing supporting layer. Use `engine: "synth"` only after deciding what that layer contributes. A pitch sweep alone rarely describes moving fabric, a switch or an impact.
4. **Generate a candidate** if authorized and a suitable recording is unavailable. Describe one isolated event, material, action, perspective, duration and decay. For example, “A small brass latch closes once, dry close microphone, short spring release, quiet room, no music or voices.” Send only the needed description. Check cost and usage rights. Audition the return like any recording, label it generated and save the selected file. Repeated prompts can return different audio. [Optional provider workflow](../sound/README.md#recordings-and-generated-sources).

## Audition and repair

For a signature event, render two or three distinct takes, compare at similar loudness and test the strongest against picture. Keep the winning cue settings and seed. The browser's Compare button and the CLI audition reel match a short-window energy estimate. Check perceived balance too.

| Symptom | First repair |
| --- | --- |
| Same electronic ping everywhere | Solo the attack. Replace pitched oscillation with a recorded mechanism or shorter, irregular noise. Reserve melody for a state change. |
| Low thump on a weightless object | Remove the support layer. Compare a dry material cue with impact. |
| Effects seem late | Compare the first audible attack with contact. Check sample lead-in, preview frame rate and encoded alignment. |
| Relentless transitions | Mute every second movement and all accents under ordinary holds. Reinstate only those that improve the read. |
| Harsh on repeat | Shorten high decay, soften the tip or lower the bright band. Vary repeats while retaining the same object. |
| Voice disappears | Move a hit into a gap, lower competing presence frequencies, or duck the other stems. Check recovery between words. |
| Headphones work but phone fails | Fold to mono, check cancellation and leave a moderate midrange cue above the sub. Test on a real device when possible. |
| Loop clicks or breathes | Wrap tails, check ambience continuity and encoder padding, then listen across ten repeats. A fade to zero can expose a gap. |

Review effects solo, with music and speech, and against the muted cut. Compare opening, peak and last held frame. Read [review.json and the encoded checks](../sound/README.md#mix-and-delivery). Listen to the final encode where supported. If listening is unavailable, supply a labeled draft and the audition material, naming what remains unverified.
