# Sound, narration and captions

## Write for a voice

Read the words aloud. Keep one idea per breath, use phrasing a speaker would say, and write units, acronyms and names in a pronunciation guide when useful. Give the picture time to show what the voice mentions. Let speech add context while the image demonstrates.

Use scratch narration to find timing, then lock the script and record or synthesize the final take before finishing animation. Choose an authorized voice and label synthesized speech in the handoff. Treat baseline TTS as a preview when the voice quality falls below the brief. Verify language, accent, names, breaths, emphasis and pacing by listening when available.

Record or export dry 48 kHz dialogue when practical. Edit at phrase boundaries and preserve natural pauses. Keep voice, music, ambience and effects as separate stems for revision and localization.

## Audition speech before animating

Use the actual script for an audition. Render two or three takes of the same line, level match them, and compare them dry with normal playback volume. Check stressed words, phrase endings, consonants, names and the space between sentences. Generate complete phrases so the voice has context. Try punctuation and phrasing changes before time-stretching a rushed take. Keep a dry reference take alongside the mix.

- **ElevenLabs.** A hosted choice when a connection is available. Compare v3 for expressiveness and Multilingual v2 for steady narration. Check current plan and publication terms before choosing a voice for release. [Model documentation](https://elevenlabs.io/docs/overview/models)
- **Kokoro.** A free local option with preset voices and Apache-licensed model weights. Keyform tested Kokoro v1.0 through kokoro-onnx on CPU. Compare multiple presets with the same line and pace. [Model and voice documentation](https://huggingface.co/hexgrad/Kokoro-82M) · [ONNX runtime](https://github.com/thewh1teagle/kokoro-onnx)
- **Chatterbox.** An open-weight alternative when style controls or reference-voice workflows matter. Use a permitted reference recording and check the specific model's terms and hardware requirements. [Model documentation](https://github.com/resemble-ai/chatterbox)

Fit the cuts to the chosen performance and leave space for the viewer to hear key effects. If the environment can measure an audio file but cannot play it back to the reviewer, label the video a draft and share the auditions. A scratch voice is useful for timing.

## Give audio a job

For individual effects, Foley, layered transitions or sound against picture, use the [sound design guide](sound-design.md) and [renderer](../sound/README.md). Put dry narration on the dialogue stem to check competing cues. A sound-led animation can work without a music bed.

Mark cue times against the rough cut. Use transient sounds for contact and softer textures for movement. Place recurring cues consistently when the same action recurs. For emphasis, vary pitch, envelope and material. Use silence before a key event if it helps the beat. Allow room tone when it belongs to the source scene.

Balance dialogue first. Remove low rumble or distracting resonance where needed, compress gently if phrases vary too much, then bring music and effects up underneath. Use gain automation with ramps for a small number of phrases or a tuned sidechain for a dense edit. Listen through dips and recoveries for pumping. Check mono and small speakers. Measure final encoded integrated loudness and true peak against the destination's specs. Platforms and broadcasters call for different targets.

## Make captions part of the edit

Time captions to the final audible speech. Use natural phrase breaks, preserve meaningful sound cues, and allow time to read. Check line length and safe placement at the destination size. Review again after retiming the final video.

Export a WebVTT or SRT sidecar and embed a selectable track where supported. Make a separate burned-in variant when the destination or brief calls for it. Verify language tags and test the track in the actual player when possible.
