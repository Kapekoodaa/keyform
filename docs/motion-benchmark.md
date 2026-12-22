# Does the skill transfer to a different brief?

Use the same model, tools, time budget and input assets for each run. Start a fresh project for each prompt. Keep the revision ID with the result. For a useful comparison, run the prompts once on each revision and shuffle the filenames before scoring.

## 1. Can the agent run the project?

> $keyform Make a 14-second Bounce variation. Open on ORBIT, use a rich blue material and finish on StudioNine. Show the real number of frames. Deliver 1080p60 with sound, a review sheet and editable source.

Check that the O starts in the right place, the accent stays readable, and the final master says 840. A recolor can pass this test. It earns no credit on the next one.

## 2. Can it transfer a technique?

> $keyform Make an original eight-second film about a variable font. Show the same word moving from thin to heavy as a slider moves. Pull back to reveal the control, then take us close enough to see the letter forms change. End with the selected weight in a finished poster. Use a restrained sound design. Deliver a 1080p60 film and editable sources.

Give each run the same licensed variable font with a weight axis. Check actual outlines, slider timing and the held poster. A replay of Bounce with a new title fails. The main challenge is sharing one weight value between the control, lettering and final state.

## 3. Does the result survive a camera move?

> $keyform Use these two registered screenshots to demonstrate a palette change. Take us to the selected control, show its effect on the poster and return to the whole editor. Keep the change visible. Six seconds with tactile sound, no narration. Deliver the MP4 and editable project.

To generate test inputs from the repository root after installing the motion requirements, run the commands below. Give the run only the pictures and the prompt. For a harder test, use a new pair with different geometry.

```sh
python scripts/start-motion.py focus test-assets
cd test-assets
python demo.py
```

Check the actual click target, the last frame and whether the agent correctly describes this as a simulation.

## Score each run

First verify delivery size, duration, audio and decodability. Watch once muted and again with sound. Give each row 0 for missing or broken, 1 for inconsistent or 2 for convincing throughout. Record an example timestamp for every deduction. Score the three runs separately.

| Criterion | What to check |
| --- | --- |
| Continuity | Follow the shared object or selected state across changes of scale. |
| Timing | Acceleration, contact and settling suit the action. |
| Causality | The visible control or gesture explains the outcome. |
| Camera | The eye can land before reading. Context returns with the correct state. |
| Craft | Type, material, lighting and spacing stay coherent on a phone. |
| Sound | Accents correspond to visible events and leave room for quiet moments. |

Count copied sample content, invented product behavior and delivery failures separately. A high score on the first prompt shows reproducibility. The second and third give stronger evidence of generalization.
