# Tempo

![Tempo dashboard walkthrough](../docs/tempo.gif)

A scripted ChatGPT conversation opens a functional music analytics demo with fictional listening data. No API key or network connection is needed for playback.

On Linux use Node 22+, Python 3 with numpy and scipy, and FFmpeg with libx264. Run `npm ci` here, then `sh build.sh check` to make Tempo.html and preview stills. Run `sh build.sh` for the film. The build overwrites generated outputs in this folder. Fonts are included under the SIL Open Font License.

After building the HTML, run `node test.cjs`. Playwright uses /usr/bin/chromium if present. Otherwise run `npx playwright install chromium` first or set CHROMIUM to the path of a local browser executable. The test checks eight interactions, including the path from 3,840 plays on June 27 to 2,112 plays for After Hours and 887 in Helsinki.

Edit dashboard.js for drawing, hit areas and data, player.js for browser controls, movie.js for the camera stops, cues, type and pointer, and sound.py for the score. Keep the 2,010 frames and 1,608,000 stereo samples in sync when changing duration. The film uses a scripted sequence of actions. The HTML responds to real pointer input.
