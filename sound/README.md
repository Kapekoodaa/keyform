# Keyform Sound

Open [index.html](index.html) locally to audition **52 effects with two edited takes each**. Choose **Play demo** to hear [eight seconds of product motion](product.wav). Select a timestamp for its exact take or copy the [full sheet](product.json). Search by action, material or artist. Enable **Play on selection** to listen as you browse. Compare A/B matches short-window energy. Pin any take to compare across effects. Copy JSON and Download WAV preserve the authored level.

Studio and the CLI play these same WAVs offline by default. The collection includes recorded mechanisms, physical Foley, field recordings and artist-designed effects. See [source credits and formats](CREDITS.md) and the [edit manifest](bank.json).

Start with [sound direction](../references/sound-design.md) for staging and [the atlas](../references/atlas/effects.md) for keys. For a Studio animation, see [shot-relative timing](../studio/README.md#sound-timing). These tools also work with any other timeline that accepts WAV.

[Watch the three examples against picture](../studies/sound/sound.mp4) and [rebuild the study](../studies/sound/README.md).

## Quick start

From the checkout root with Python 3.10+ in a virtual environment, install NumPy and SciPy. FFmpeg with ebur128 adds metering, import, provider decoding and inspection. The synthesis and WAV workflows run locally. Use absolute script paths when the skill is installed. Write client files and output outside the installation. Use a fresh output directory for each pass to avoid older stems from an earlier mix.

On Windows, activate the project environment with `.\.venv\Scripts\Activate.ps1` in PowerShell, or invoke `.\.venv\Scripts\python.exe` directly with FFmpeg on PATH. On macOS or Linux use `. .venv/bin/activate`. Create the environment with `python -m venv .venv` if needed.

```sh
python -m pip install -r sound/requirements.txt
python scripts/sfx.py list product
python scripts/sfx.py render sound/product.json ../product
python scripts/sfx.py show impact
python scripts/sfx.py audition impact ../landings --takes 3
python scripts/sfx.py plan sound/track.json ../puck-plan
python scripts/sfx.py render sound/reveal.json ../reveal
python scripts/sfx.py render sound/hybrid.json ../switch
```

The first two takes use the actual A and B edits. Higher counts add variations of those edits. Audition produces matched take WAVs, audition.wav and takes.json with start times, comparison gain and reproducible cues. For custom candidates, use `compare candidates.json OUTPUT` with an array of 2–24 cues at zero. Choose by listening. To deliver a single unadjusted effect, put the chosen cue at zero on a sheet with enough duration for its tail and render it. For the library takes you can also use the WAV directly.

### Python

```python
from sound import Score

sfx = Score(3, fps=60, seed=7)
sfx.whoosh(
    at=1.20, duration=0.48, character="silky", weight=0.35, direction="left_to_right", intensity=0.6
)
sfx.impact(at=1.68, material="soft_glass", weight=0.4, resonance=0.25)
sfx.add("bloom", at=1.72, duration=1.2, intensity=0.28)
sfx.render("../timing-pass")
```

Use `sfx.add(key, **params)` for any named effect. For arbitrary sheets, `from sound import prepare, render` exposes `prepare(sheet, base)` and `render(sheet, out, base)`. The base is the local recording root. The [DSP primitives](dsp.py) operate on mono or channel-last floating point arrays at 48 kHz. See [voices.py](voices.py) for modal strikes, band-shaped air, variable-frequency oscillators and overlapping grains. For a custom pattern, adapt [the ratchet study](../studies/sound/dial.py).

## Sheet contract

[reveal.json](reveal.json) layers action and result, [track.json](track.json) follows sampled motion and [hybrid.json](hybrid.json) combines local Foley with named library effects.

```json
{
  "seconds": 2.5, "fps": 30, "seed": 14,
  "cues": [
    {"effect":"whoosh", "at":0.1, "duration":0.5, "pan":-0.42, "pan_end":0.28},
    {"effect":"wood", "frame":18, "pan":0.28, "weight":0.64, "room":0.2}
  ]
}
```

- `seconds` sets the exact timeline from 0.05 to 600 s. This is an in-memory short-form renderer. Split long pieces into sections. Optional `fps` defaults to 60. Use a decimal frame rate if needed. `seed` defaults to 426. Set `loop` true to fold effect tails back onto the beginning. Use compatible backgrounds and check the seam in the actual player.
- `cues` and `tracks` are arrays. Plan resolves both to a time-sorted cues.json. Render accepts the original sheet or the resolved one. For relocated sample cues supply `--assets ORIGINAL_FOLDER` or copy the recordings with the same relative paths.
- Per cue, choose one of `at` in seconds or zero-based `frame`, and one of `effect` or `sample`. Set `"take":"a"` or `"take":"b"` on a named effect to select the corresponding WAV. A is the default except for the deep whoosh, which starts with B. A stable `id` and `seed` keep random room reflections, grains and procedural layers repeatable. Changing seed alone keeps the chosen master.
- `"engine":"library"` is the default for named effects. Missing or modified masters raise an error. For an explicitly synthetic treatment, use `"engine":"synth"` without a take on one of the [41 procedural voices](voices.py). The Product and Foley families use only the library. Standalone `sample` cues use local WAVs with their own source metadata.
- `duration` is the dry event length from 0.05 to 120 s. The default follows the edited master and pitch. The library fits moving textures to picture with overlap-add, crossfades extended ambience, and lets one-shot contacts decay naturally in longer slots. Supply room and delay separately. For a pre-roll, place the start before the landing. The report lists any cut tails.
- `intensity` 0–1 defaults to 0.7 and scales playback level. `gain_db` −96 to +24 trims independently. `pitch` in semitones −12 to +12. `weight` 0–1 shifts the playback pitch of library takes by up to four semitones. `resonance` 0–1 damps or lifts the tail. Both default to 0.5. Use pitch for musical notes and duration for sweeps.
- `impact` accepts `material` of felt, plastic, wood, glass, soft_glass, ceramic, metal or rubber. For a named surface the library plays the corresponding material contact. Felt uses the landing, plastic uses dock and soft_glass lowers and damps the glass edge. `whoosh` accepts `character` of silky, dry or deep.
- `pan` and optional `pan_end` span −1 left through 0 center to +1 right. Alternatively use `direction` left_to_right or right_to_left. `distance` 0–1 attenuates and darkens the source and adds room. `room` 0–1 controls early reflections and the diffuse stereo tail. `delay` 0–1 seconds adds three diminishing alternating echoes. Leave extra time for the return. This is a stereo perspective model.
- `highpass` and `lowpass` in Hz (20–20000), `drive` for soft saturation and `compress` for stereo-linked peak compression (both 0–1). Processing defaults to off. Edit the clean source first.

## Motion tracks

Export normalized screen-space positions from the actual animation. For example, collect `[frame / fps, centerX / width, centerY / height]` after applying the camera transform. Include stops, extremal positions, rebounds and holds. Keep times strictly increasing. For irregular footage use presentation times. For an interaction, record the actual input and response times.

With Python, sample the same position function that draws the frames. `follow` passes seconds to the function, including both endpoints. NumPy arrays and scalar coordinates work too.

```python
from math import cos, pi
from sound import Score


def tray(t):
    return 0.5 - 0.33 * cos(t * pi), 0.3


sfx = Score(2, fps=30)
sfx.follow("tray", tray, 0, 30, material="wood", events=[{"kind": "collision", "at": 1}])
sfx.render("../tray")
```

Each track has a unique `id`, `points` and optional `size`, `distance` from 0 to 1, plus an optional impact `material`. Set `move` false for contacts only. In `events`, mark `kind` collision, rebound, reveal or dissolve at `at` seconds with optional `intensity`. Use a smaller force for a rebound. A collision marker means the contact actually happened. No collision is inferred from a cut.

For a camera approach or retreat, supply `[seconds, x, y, depth]` at every point instead of a fixed distance. Depth runs from 0 near to 1 far. It changes direct level, air absorption and the reflection send, including on a centered path. The Python position callback can likewise return `(x, y, depth)`. Depth is an optional fifth column on the resolved path.

The planner splits movement at holds and ignores travel below 0.05 normalized units or 50 ms. It samples speed and acceleration for level, brightness and attack. Pan follows horizontal position. Inspect the resolved `path` rows, each giving local seconds, pan, relative speed and acceleration accent. Remove unwanted movement, adjust the cues and render again. `palette` can be product, minimal, brutalist, cinematic, playful, editorial, glass or retro. See [palette choices](../references/sound-design.md#establish-a-palette).

## Recordings and generated sources

For a missing source, try the [free recording workflow](../references/sound-design.md#choose-a-source). Search locally and preserve a source note. The example uses an included recording.

```sh
python scripts/sfx.py find sound/recordings mouse
python scripts/sfx.py import sound/recordings/mouse.wav ../session/mouse.wav --source https://freesound.org/people/Kragnour/sounds/474802/ --credit Kragnour --license CC0-1.0
python scripts/sfx.py audition mouse ../mouse-takes
```

Import writes a float WAV and a JSON sidecar containing a cue. Insert its `cue` into a sheet in the same folder. The source can also be a local WAV at its original sample rate. Each `sample` must resolve inside the asset folder and include `source`, `credit` and `license`. The engine records these and a SHA-256 digest in review.json. Verify actual rights separately. Keep approved original files.

`trim` removes leading seconds before optional `reverse`. `pitch` changes sample playback speed and length. `duration` caps the played length. With `granular` true, windowed grains span the requested duration using the full trimmed material. Recheck transient placement after processing. Dialogue and music can use sample cues on their own stems.

**Optional hosted source.** [ElevenLabs Sound Effects](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert) is a separate, potentially billable operation. Only use it when the user has authorized the provider, prompt transfer and cost. Set ELEVENLABS_API_KEY in the process environment. Never put the key in a brief or command line. The following example makes one request with no automatic retry.

```sh
python scripts/sfx.py generate "One dry brass latch closing in a quiet room, close mic, short decay, no voices or music" ../session/latch.wav --duration 1.4 --allow-paid
```

The output sidecar includes the prompt and model. Keep it private where appropriate. Replace the provisional license note after verifying terms for the intended release. Listen to the result, trim it and use the local WAV from then on. Other providers can supply files via import. No account is needed for synthesis or the bundled library.

## Mix and delivery

`stem` routes cues to foley, movement, accents, atmosphere, music or dialogue. In the top-level `mix`, give a stem name a dB trim. For example, `{"music":-5,"duck_db":6,"ceiling_db":-2}` turns down music and dips other stems under active speech. `duck_db` is optional, 0–24. `ceiling_db` defaults to −2 (range −24 to 0). The engine applies common gain to preserve stem balance and avoid overloading the sum or a stem. It checks a 4× peak estimate. For a specified delivery target, `target_lufs` from −60 to −5 uses FFmpeg integrated loudness to request a static gain change. Very short or silent events may be unmeasurable. A peak constraint takes precedence. Check the actual encoded result.

Render creates **score.wav** and full-length active WAV **stems/** at 48 kHz stereo PCM16, the resolved **cues.json**, and **review.json**. Stem addition matches the mix up to PCM rounding. The report maps each library event to a master, its file hash and source credits in `masters`. Custom recordings appear in `sources`. It includes cue times, onset estimate (4% of peak), tails, repeated events, overlaps in the speech band, mono loss, high-band energy, full-scale samples and an optional EBU reading. These are review clues. A quiet gesture can be intentional. If EBU is missing, leave loudness unverified.

```sh
python scripts/sfx.py inspect ../reveal/score.wav
python scripts/sfx.py inspect finished.mp4 --reference ../reveal/score.wav --report delivery.json
```

Inspect meters the first audio stream and uses a 48 kHz stereo decode for waveform diagnostics. With a matching reference, correlation around its strongest sample estimates a global delay within ±250 ms. Positive means later in the encode. A weak match is inconclusive. Check drift, edits, presentation timestamps and picture sync separately. Use the [listening pass](../references/sound-design.md#audition-and-repair).

## Development checks

Run `python -m unittest discover -s sound/tests -p test_audio.py` and `python studio/test_studio.py`. For the browser tests install Python Playwright, its Chromium runtime and axe-core (set AXE_PATH to axe.min.js or install with `npm install --prefix .venv axe-core`). Run `python sound/tests/test_browser.py`. The offline view uses native keyboard controls, skip links, descriptive notes, visible playback state, reduced motion and system colors. Escape stops audio.

Run `python scripts/sfx.py library sound` to reindex the masters and rebuild the demo, or name a fresh folder to export the offline player. [Remastering](CREDITS.md#rebuilding-the-edits) uses the source cache only when changing the actual audio.
