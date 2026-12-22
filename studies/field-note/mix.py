"""Synthesize a sparse score and place two supplied mono voice cues."""
from pathlib import Path
import math
import struct
import wave

RATE = 48_000
FRAMES = RATE * 10
voice = [0.0] * FRAMES

for filename, start in [('voice-a.wav', .72), ('voice-b.wav', 5.33)]:
    with wave.open(str(Path(filename)), 'rb') as source:
        assert (source.getframerate(), source.getnchannels(), source.getsampwidth()) == (RATE, 1, 2)
        samples = source.readframes(source.getnframes())
    for i, (sample,) in enumerate(struct.iter_unpack('<h', samples)):
        voice[round(start * RATE) + i] = sample / 32768 * .82

bed = [[0.0, 0.0] for _ in range(FRAMES)]
for start, freq, level, pan in [(.05, 174.61, .095, .32), (.49, 261.63, .066, .69),
                                (2.91, 220, .056, .28), (5.16, 293.66, .072, .67),
                                (7.52, 349.23, .086, .40), (8.02, 523.25, .040, .61)]:
    for i in range(min(round(2.6 * RATE), FRAMES - round(start * RATE))):
        t = i / RATE
        attack = 1 - math.exp(-t * 93)
        end = min(1, (2.6 - t) * 12)
        phase = 2 * math.pi * freq * t
        tone = math.sin(phase) + .28 * math.sin(phase * 2.013) * math.exp(-t * 3)
        tone *= attack * end * math.exp(-t * 2.35) * level
        sample = bed[round(start * RATE) + i]
        sample[0] += tone * math.sqrt(1 - pan)
        sample[1] += tone * math.sqrt(pan)

encoded = bytearray()
for i, (left, right) in enumerate(bed):
    t = i / RATE
    # Lower the score gently around speech. Leave both stems editable.
    duck = max(0, *(min((t - a) * 9, (b - t) * 8, 1) for a, b in [(.56, 2.85), (5.17, 7.72)]))
    for channel in (left, right):
        sample = voice[i] + channel * (1 - .7 * duck)
        encoded += struct.pack('<h', round(max(-1, min(1, sample)) * 32767))
with wave.open('mix.wav', 'wb') as output:
    output.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
    output.writeframes(encoded)
