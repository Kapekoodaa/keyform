# Field Note

![A flower time-lapse beside a red illustration and the words “to bloom”](poster.jpg)

[Watch the ten-second study](field-note.mp4) · [English captions](captions.vtt)

The opening asks the viewer to look at the bud. The footage carries the main action. A flat red illustration opens alongside the real flower, and the second line of narration arrives just before the title resolves. The music uses a few plucked notes with gain ramps under the two phrases. The source audio is replaced by the original score and a synthetic voice.

## Rebuild or adapt

Use Node.js, Python 3 and FFmpeg with libx264 and libflite. From the repository root, run these commands.

```sh
npm ci --prefix example
sh studies/field-note/build.sh
```

The build produces a 1280 × 720, 30 fps MP4 with AAC stereo audio and a selectable English subtitle track. It also leaves dialogue WAVs and the assembled mix next to the render. The separate WebVTT is useful when a player expects caption uploads.

Edit the timeline and compositing in `build.sh`, graphics in `graphics.cjs`, and cue placement and gain in `mix.py`. If you change the spoken lines, update both the caption text and cue times. Check the two passages at playback speed before locking the edit. The included Flite voice makes this study reproducible offline after dependencies are installed. For a finished production, audition the performance with the intended audience in mind.

## Source and credits

The original flower footage comes from [MDN's CC0 video assets](https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4). This edit slows the footage, holds the last frame, and replaces the source audio. The illustrations and synthesized score were made for this study. Voice synthesis uses Flite's SLT voice. Inter and Space Mono use the font licenses in [the example folder](../../example/).
