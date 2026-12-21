const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');

async function test() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM || (fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined)
  });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    await page.setContent(fs.readFileSync('Tempo.html', 'utf8'));
    const b = await page.locator('canvas').boundingBox();
    // X, Y, expected screen, range, day, track, plays and Helsinki count.
    const steps = [
      [1461,211,0,30,-1,-1,55222,19888],
      [1328,491,1,30,26,-1,3840,1439],
      [425,351,2,30,26,0,2112,887],
      [508,54,0,30,-1,-1,55222,19888],
      [710,51,1,30,-1,-1,55222,19888],
      [900,51,2,30,-1,-1,55222,19888],
      [508,54,0,30,-1,-1,55222,19888],
      [1300,211,0,7,-1,-1,19949,7223]
    ];
    for (const [x,y,...expected] of steps) {
      await page.mouse.click(b.x+x*b.width/1600, b.y+y*b.height/900);
      await page.waitForFunction(() => now() - state.changed > 1.15);
      const actual = await page.evaluate(() => {
        const d = data(state.day);
        return [state.view,state.range,state.day,state.track,d.total,d.location[0]];
      });
      assert.deepEqual(actual, expected, 'Unexpected result at '+x+', '+y);
    }
    assert.deepEqual(errors, []);
    console.log('Passed all eight dashboard interactions.');
  } finally {
    await browser.close();
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });
