# Where will it play?

Get the recipient's actual spec when possible. Canvas dimensions below are starting points. Review at target size and in the destination player. See [delivery](../delivery.md) for stream and audio checks.

| Surface | Author for | Acceptance test |
| --- | --- | --- |
| Landscape video | 1920×1080 with square pixels for typical reviews. Use native source cadence for footage. Pick 60 fps for crisp fast digital work where supported. | Decode the final encode and check full-screen playback. |
| Vertical short | Begin at 1080×1920. Reblock along the tall axis. Check current platform overlays with a screenshot from the intended viewer. | Turn sound off and inspect captions with the controls visible. |
| Square feed | Recompose around a central action at 1080×1080. Redraw lateral comparisons as stacked views when needed. | Cropping the preview thumbnail still conveys the idea. |
| Multi-format campaign | Keep a shared semantic timeline and define anchor, font size, crop and caption region per ratio. | Compare the busiest frame side by side across ratios. |
| GIF | Budget palette and file size early. Generate a palette from the final scaled frames and use paletteuse. Choose delays representable in centiseconds. | Inspect dithering, transparency and the first loop in the destination. |
| Transparent overlay | Use RGBA PNG sequences or a compatible alpha codec such as ProRes 4444. Agree on straight or premultiplied alpha. | Composite on black, white and saturated backgrounds in the receiving application. |
| Web hero | Supply a poster and efficient muted inline video. Pause offscreen, provide a static alternative and handle autoplay refusal. | Test slow load, resizing, pause and reduced motion. |
| SVG or CSS | Define a viewBox and explicit transform origins. Prefer transform and opacity. Preserve accessible labels and usable DOM order. | Test focus, zoom, high contrast and reduced motion in the target browsers. |
| Canvas or WebGL | Separate CSS dimensions from drawing pixels. Cap resolution when frame time spikes. Recreate resources on context restore. | Test a slow device, hidden tab recovery and loss of GPU context. |
| Lottie | Check features against the actual player. Favor simple paths and transforms. Bake unsupported expressions or use an alternate format. | Compare exported JSON on each target runtime, including masks and text. |
| Rive | Define typed inputs, state transitions and interruption behavior. Give controls meaningful names and document defaults. | Exercise invalid event order, rapid changes and fallback when loading fails. |
| Native app | Bind animation to real platform states and system motion preferences. Keep tap targets usable while content changes. | Test screen reader order, touch cancellation and large text. |
| Game engine | Choose world or screen coordinates, scaled or unscaled time and an explicit cleanup condition. Pool repeated effects when warranted. | Profile frame time during simultaneous events and pauses. |
| Livestream | Match production frame rate and canvas. Keep alpha, audio routing and replay behavior explicit in the scene setup. | Trigger twice, change scenes and check transparency over live video. |
| Broadcast | Request exact rate, scan order, safe areas, loudness, channel layout, timecode and slate requirements. | Run recipient QC including fields, legal range, sync and photosensitivity. |
| Cinema | Confirm container, frame rate, color conversion, audio mapping and subtitle format with the theater or mastering house. | Validate the actual package and project a test. An MP4 is a review copy. |
| HDR | Preserve transfer, primaries and scene or display intent through a managed pipeline. Prepare a dedicated SDR trim. | Inspect on appropriate displays. Tags alone do not convert pixels. |
| Editorial master | Agree on mezzanine codec or image sequence, frame numbering, handles, timecode, stems and clean plates. | Relink in a fresh project and verify first and last frames. |
| Digital signage | Use venue pixel dimensions, viewing distance and ambient light. Assume viewers arrive midway and sound may be absent. | Check from the farthest seat and after a player restart. |
| LED wall | Request a pixel map, panel joins, processor routing and refresh details. Place key subjects clear of gaps. | Test camera shutter, scan bands, moiré and viewing angle on location. |
| Projection mapping | Measure surfaces, build masks and calibrate warps with a grid. Account for overlap, occlusion and projector black levels. | Check registration from audience positions on site. |
| Stage cue | Provide loopable holds and explicit go points. Agree on first visible frame, timecode offset and a graceful exit. | Rehearse late start, missed cue and backup playback. |
| Kiosk | Define attract, interaction, timeout and reset states. Keep a usable offline mode. | Interrupt every state and confirm the next visitor starts clean. |
| 360 panorama | Use equirectangular output for compatible players. Keep text away from poles and guide attention with spatial cues. | Inspect seam, poles and initial viewing direction in a spherical viewer. |
| AR or VR | Set physical scale and comfortable viewing distance. Keep the horizon stable and offer low-motion navigation. | Check tracking loss, occlusion, legibility and comfort in the headset. |
| Email | Design a meaningful first frame, concise alt text and a linked fallback. Limit file weight and motion. | Test in a client that displays only the first frame. |
| Presentation | Match slide ratio. Embed a compatible local file and provide a still fallback with equivalent information. | Rehearse on the actual presentation computer without a network. |
