# Motion studies

Two short, silent studies with editable source. Both render at 1920 × 1080 and 60 fps.

## Breathing Room

![Purple lettering separated by a widening gap](breathe.jpg)

[Watch the eight-second loop](breathe.mp4)

The headline and its surrounding space expand together. Start with `breathe()` in the renderer to change the reading hold, widen the gap, or adapt the layout to another phrase. The resting pose at the end matches the opening. Use repeat playback to see the seam.

## A Queue

![Lettered tiles moving through arrival, waiting and departure](queue.jpg)

[Watch the nine-second explainer](queue.mp4)

Three tiles preserve their labels and colors as they move from left to right. A arrives first, waits at the front, then leaves first. In `queue()`, change the arrival and departure times to see how quickly the sequence stops being readable.

## Render locally

From the repository root, use Node.js and FFmpeg with libx264.

```sh
npm ci --prefix example
node studies/render.cjs breathe breathe.mp4
node studies/render.cjs queue queue.mp4
```

Add a time in seconds after a PNG output path to render a single frame.

```sh
node studies/render.cjs breathe frame.png 3.5
```
