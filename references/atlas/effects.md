# Effects atlas

[Listen to the library](../../sound/index.html) or open the WAV links below. The 52 effects use 104 edited, [credited takes](../../sound/CREDITS.md). The first command shows the design and a listening test. The second prints artist links and exact cue JSON. The third renders matched alternatives.

```sh
python scripts/atlas.py --effect tap --effect mouse
python scripts/sfx.py show mouse
python scripts/sfx.py audition mouse ../switch-test
```

| Family | Keys | Compare |
| --- | --- | --- |
| Product | dock, dial, slide, latch, peel, snap | [Padded seat](../../sound/library/dock-a.wav) vs [hard stop](../../sound/library/dock-b.wav). [Hear the sequence](../../sound/product.wav) and change its [timing](../../sound/product.json). |
| Interface | tap, toggle, select, confirm, error, shutter | [One press](../../sound/library/tap-a.wav) vs [a detent](../../sound/library/toggle-a.wav). Acknowledge the action once. Reserve the melodic interval for a result. |
| Type | key, stamp, stretch, scatter | [Hard landing](../../sound/library/stamp-a.wav) vs [pull and recoil](../../sound/library/stretch-b.wav). Follow the stressed word. |
| Transition | whoosh, whip, reverse, suction, dissolve | [Soft pass](../../sound/library/whoosh-a.wav) vs [wide sweep](../../sound/library/whoosh-b.wav). Match the crest to the speed curve. |
| Cinematic | impact, sub, riser, tension, bloom | [Padded landing](../../sound/library/impact-a.wav) vs [metal stop](../../sound/library/impact-b.wav). Remove sub before deciding whether contact reads. |
| Material | glass, wood, metal, rubber, ceramic, paper, fabric | [Rim](../../sound/library/glass-a.wav) vs [porcelain](../../sound/library/ceramic-a.wav). Compare the sound after the attack. |
| Digital | glitch, scan, grain, stream | [Individual packets](../../sound/library/stream-a.wav) vs [unpitched grains](../../sound/library/grain-a.wav). Decide whether a pulse would suggest a false count. |
| Organic | drop, wind, breath, tide | [Fast intake](../../sound/library/breath-b.wav) vs [slow retreat](../../sound/library/tide-a.wav). Keep the crest and release distinct. |
| Brand | resonance, resolve, signature | [Sustained tone](../../sound/library/resonance-b.wav) vs [rhythmic mark](../../sound/library/signature-a.wav). Develop an original interval or gesture for the identity. |
| Environment | room, rain, distant | [Near rain](../../sound/library/rain-a.wav) vs [city rain](../../sound/library/rain-b.wav). Maintain perspective through edits. |
| Recorded Foley | mouse, cloth, twig, blade, sand | [Dry snap](../../sound/library/twig-a.wav) vs [bent stick](../../sound/library/twig-b.wav). Choose A or B with `take`. |

Use [sound direction](../sound-design.md) to choose layers and [the sound engine](../../sound/README.md) to build the cut. For a renderer-independent implementation, export timing and poses from the actual animation. Preserve a brief's existing music, assets and mix conventions.
