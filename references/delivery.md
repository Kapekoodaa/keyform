# Export and hand off

Plan for the recipient and destination. Use a review MP4 (H.264, yuv420p and AAC when audio is present) for broad compatibility. For editing, carry a higher-quality master and use an alpha-capable codec or image sequence when transparency is required. For loops without audio, choose MP4 or WebM for efficiency and GIF when the destination specifically calls for it.

Check actual output properties and decode the entire file. Commands below work with FFmpeg and ffprobe.

```sh
ffprobe -v error -show_streams -show_format output.mp4
ffmpeg -v error -xerror -i output.mp4 -map 0:v:0 -map '0:a?' -f null -
ffmpeg -hide_banner -i output.mp4 -map 0:a:0 -af ebur128=peak=true -f null -
```

Review the final encode at normal speed and reduced size, then inspect difficult frames. Check beginning and ending, caption timing, audio sync and levels, even dimensions for subsampled video, color shifts, dropped frames, and aspect ratio. For vertical or square delivery, inspect the reflowed composition and captions together.

For Keyform effects, keep the authored brief, resolved cues.json, referenced recordings and credits, score.wav, review.json and time-aligned stems together. See [mix and delivery](../sound/README.md#mix-and-delivery) for encoded checks. Verify that the recipient can rerender with the supplied paths and has the rights needed for included sources.

Provide the render, source, reproducible commands, asset credits and captions as applicable. Include stems or a clean feed when someone else will re-edit or localize it. Mark any checks that were measured without a playback or listening pass.
