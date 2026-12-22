# Directing a short continuous sequence

Use this page for a short feature film, a motion benchmark or a reference with connected transformations. Keep these notes in the project. The audience sees the actions.

## Decide the ending first

Write three short lines before drawing.

- **Change.** What will be visibly different at the end? Give one observable example.
- **Anchor.** What can the eye keep following when the scene changes? Choose a shape, a selected object, a motion direction or a shared edge.
- **Proof.** Which pair of frames would show the change with every caption hidden? Render those two before the transitions.

For a supplied example, identify its fastest move, longest readable pause, material treatment and one handoff. Record the times. Translate those functions to the new subject. Leave the sample's name, copy, icons and soundtrack behind unless specifically requested and available for use.

## Pick the shortest route that fits

| Brief | Start here |
| --- | --- |
| A kinetic lesson in which a letter becomes a physical object | [Bounce and its editable project](../templates/motion/README.md) |
| One control changes a separate visual output in the same viewport | [Focus](../templates/motion/README.md#focus) with registered captures |
| A prompt builds a site, then another instruction changes it | [Forma](../templates/forma/README.md) |
| A real app with several actions, typing or navigation | [Interaction review](review.md#prove-the-interaction-in-a-product-commercial) with real states and the project's native renderer |
| An unrelated brief | Select the relevant [atlas](atlas/README.md) study. Import just the movement that serves the new story. |

## Direct one transition at a time

Study [the rendered Bounce film](../docs/bounce.mp4). Its useful unit is a handoff, which can be as short as eight frames.

| Source moment | What carries across | Transfer to another brief |
| --- | --- | --- |
| 0.95 → 2.24 s | One glyph stays solid while the other letters clear. Its opening closes. | A map marker can become the selected destination photo. Keep the center fixed as the mask opens. |
| 2.55 → 3.95 s | The floor never moves. Smaller arcs keep landing sooner. | Give a released object a physical constraint. Hit sound, deformation and shadow share one clock. |
| 3.54 → 5.94 s | Pulling back reveals the tool that governs the same object. The edited curve drives the visible return. | Show the output, reveal its control, change it and let the viewer see the consequence. |
| 6.21 → 7.35 s | The sphere seats inside the switch. Its center anchors the new radial shape. | Match position, apparent diameter, color and travel direction at the seam. Change one property first. |
| 7.35 → 10.27 s | A close view becomes one part of a larger system. | Visit the relevant details before pulling back. Keep neighbors out of close-up holds. Reveal labels with the overview only if they teach something. |
| 10.37 → 14 s | A moving grid hands off to a measurable ending. | Show a real result or the supplied identity. Use numerals only for a meaningful, verified quantity. |

For a different product, watch [Focus](../docs/focus.mp4). The control stays still while the pointer arrives. The camera travels to the poster before its new palette settles. The final wide shot keeps that change. No title sequence or grid is needed.

## Borrow the implementation

[Motion functions](../templates/motion/motion.py) use seconds, source coordinates and a 1920 × 1080 logical canvas. Copy the file to the project. For a 16:9 board use one transform for all layers.

```python
from motion import fit, travel, ease
size = (2560, 1440)
wide = fit((0, 0, *size), size)
detail = fit((1560, 600, 540, 160), size, fill=.52)
view = travel(wide, detail, ease(t, .35, 1.45))
canvas.save()
view.apply(canvas)
draw_board(canvas, t)
canvas.restore()
cursor_x, cursor_y = view.project(1820, 680)
```

This fragment assumes an existing Skia canvas and drawing function. Use fit at each endpoint. Keep a straight center path for edge controls. A curved path needs an additional bounds check. Animate center with eased time and magnification in log space. With a fixed world point, screen position is the canvas center plus the world offset times zoom. Solve that equation for the incoming object before adding easing.

## Review and repair

1. **Board.** View the opening, change and landing at phone size. Name the subject of each in one breath. Enlarge the action, reduce visible context or remove competing copy if the eye lands elsewhere.
2. **Joins.** Check four frames before, the last frame before, the seam, one after and four after. A jump calls for matching geometry. A flash calls for checking mask coverage and compositing order. Slow the camera into a hold before a click.
3. **Timed preview.** Watch muted once. Can someone predict where the click lands and see what changed? Compare the last frame with the promised state. If only a camera zoom changed, repair the content first. Listen again with sound. Use the most distinctive accent on the consequence.
4. **Master.** Inspect the encoded file. Compare the fastest move and longest hold with the intended beats. If a number, track position, shape or selected state resets, derive every appearance from the same timeline state. Keep a short record of the fault, repair and verification.

When the work feels generic, remove the sample's decorations and read the action list. If the same list could sell a completely different app unchanged, build a beat around a behavior unique to this one.
