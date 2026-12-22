const { createCanvas, GlobalFonts } = require('../../example/node_modules/@napi-rs/canvas');
const path = require('node:path');
const { once } = require('node:events');
GlobalFonts.registerFromPath(path.join(__dirname, '../../example/fonts/Inter.ttf'), 'Inter');
GlobalFonts.registerFromPath(path.join(__dirname, '../../example/fonts/SpaceMono.ttf'), 'Mono');

const canvas = createCanvas(1280, 720);
const ctx = canvas.getContext('2d');
const paper = '#f2eee4';
const ink = '#292620';
const red = '#b92d27';
const clamp = x => Math.max(0, Math.min(1, x));
function ease(x) {
  const u = clamp(x);
  return u ** 3 * (10 + u * (6 * u - 15));
}
function text(value, x, y, size, color, family = 'Inter', weight = 600) {
  ctx.font = `${weight} ${size}px ${family}`;
  ctx.fillStyle = color;
  ctx.fillText(value, x, y);
}
function rect(x, y, w, h, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
}

async function render() {
  for (let frame = 0; frame < 300; frame++) {
    const t = frame / 30;
    ctx.globalAlpha = 1;
    rect(0, 0, 1280, 720, paper);
    ctx.clearRect(52, 126, 768, 432);

    text('FIELD NOTE', 52, 83, 21, ink, 'Mono', 400);
    text('TIME-LAPSE', 1109, 83, 19, ink, 'Mono', 400);
    rect(52, 101, 1176, 2, ink);
    const open = ease((t - 1.9) / 5.2);
    ctx.save();
    ctx.translate(1033, 250);
    ctx.rotate(open * .32);
    ctx.fillStyle = red;
    for (let i = 0; i < 7; i++) {
      ctx.rotate(Math.PI * 2 / 7);
      ctx.beginPath();
      ctx.ellipse(17 + 27 * open, 0, 39 + 10 * open, 16 + 4 * open, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    const opened = ease((t - 5.5) / .55);
    ctx.globalAlpha = 1 - opened;
    text('From bud', 865, 425 - 12 * opened, 68, ink);
    ctx.globalAlpha = opened;
    text('to bloom', 865, 425 + 12 * (1 - opened), 68, ink);
    ctx.globalAlpha = 1;

    rect(52, 584, 768, 2, '#c6bdb0');
    rect(52, 583, 768 * clamp(t / 8.25825), 4, red);
    text('BUD', 52, 629, 17, ink, 'Mono', 400);
    text('BLOOM', 769, 629, 17, ink, 'Mono', 400);
    if (!process.stdout.write(canvas.data())) await once(process.stdout, 'drain');
  }
}
render().catch(error => { console.error(error); process.exitCode = 1; });
