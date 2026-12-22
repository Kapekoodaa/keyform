const { createCanvas, GlobalFonts } = require('../example/node_modules/@napi-rs/canvas');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const path = require('node:path');
const assert = require('node:assert/strict');

GlobalFonts.registerFromPath(path.join(__dirname, '../example/fonts/Inter.ttf'), 'Inter');
GlobalFonts.registerFromPath(path.join(__dirname, '../example/fonts/SpaceMono.ttf'), 'Mono');

const canvas = createCanvas(1920, 1080);
const ctx = canvas.getContext('2d');
const fps = 60;
const [study, output, frameTime] = process.argv.slice(2);
const clamp = x => Math.max(0, Math.min(1, x));
const ease = x => x ** 3 * (10 + x * (6 * x - 15));
const between = (t, start, end) => ease(clamp((t - start) / (end - start)));
const mix = (a, b, amount) => a + (b - a) * amount;

function box(x, y, w, h, color, radius = 0) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, radius);
  ctx.fill();
}

function type(value, x, y, size, color, options = {}) {
  const { weight = 700, family = 'Inter', align = 'left', tracking = 0 } = options;
  ctx.font = `${weight} ${size}px ${family}`;
  ctx.letterSpacing = tracking + 'px';
  ctx.textAlign = align;
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = color;
  ctx.fillText(value, x, y);
}

function line(x, y, x2, y2, color, width = 2) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(x2, y2);
  ctx.stroke();
}

// The growing gap between the lines supplies the meaning of the words.
function breathe(t) {
  const air = between(t, 0.65, 3.25) - between(t, 4.55, 7.35);
  const gradient = ctx.createLinearGradient(0, 0, 1920, 1080);
  gradient.addColorStop(0, '#f4e3fa');
  gradient.addColorStop(1, '#e8baf2');
  box(0, 0, 1920, 1080, gradient);
  const purple = '#361344';
  const slit = 226 * air;
  if (slit >= 1) box(0, 540 - slit, 1920, slit * 2, '#351443');
  for (const [word, sign] of [['BREATHING', -1], ['ROOM', 1]]) {
    ctx.save();
    const stretch = word === 'ROOM' ? mix(1.4, 1.68, air) : mix(.99, 1.05, air);
    ctx.translate(960, 540 + sign * (41 + slit));
    ctx.scale(stretch, 1);
    type(word, 0, sign < 0 ? 0 : 186, 239, purple, { align: 'center', weight: 880, tracking: -10 });
    ctx.restore();
  }
  ctx.save();
  ctx.globalAlpha = between(t, 1.7, 2.85) - between(t, 4.8, 5.85);
  line(960 - 130 * air, 540, 960 + 130 * air, 540, '#d6a5e3', 2);
  ctx.restore();
}

const tileColors = ['#d3fa69', '#e4a6f6', '#9ce0f5'];
const tileLabels = ['A', 'B', 'C'];
const paper = '#f6f5ee';
const ink = '#172821';

function queue(t) {
  box(0, 0, 1920, 1080, paper);
  type('A queue', 118, 212, 150, ink, { tracking: -9 });
  type('The first item in is the first out.', 126, 292, 46, ink, { weight: 490 });
  const panels = [{ x: 118, title: 'ARRIVE' }, { x: 609, title: 'WAIT' }, { x: 1427, title: 'LEAVE' }];
  const active = t < 3.55 ? 0 : t < 5 ? 1 : 2;
  for (const [i, panel] of panels.entries()) {
    const color = i === active ? ink : '#59675e';
    type(panel.title, panel.x, 473, 30, color, { family: 'Mono', weight: 400, tracking: 4 });
  }
  box(572, 508, 776, 256, '#e1e6db', 36);
  for (let i = 0; i < 3; i++) {
    const x = 611 + i * 251;
    ctx.strokeStyle = '#9aa99b';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(x, 550, 196, 172, 24);
    ctx.stroke();
  }
  for (const x of [459, 1374]) {
    line(x, 636, x + 61, 636, '#657368', 4);
    line(x + 43, 619, x + 61, 636, '#657368', 4);
    line(x + 43, 653, x + 61, 636, '#657368', 4);
  }
  const pos = [0, 1, 2].map(i => {
    const arrive = between(t, .7 + i * .8, 1.35 + i * .8);
    const leave = between(t, 5 + i * .75, 5.62 + i * .75);
    const slot = 1113 - i * 251;
    return mix(mix(203, slot, arrive), 1427 + i * 132, leave);
  });
  for (let i = 2; i >= 0; i--) {
    const inTime = .40 + i * .8;
    if (t <= inTime) continue;
    const compact = between(t, 5 + i * .75, 5.62 + i * .75);
    const parked = between(t, 5.53 + i * .75, 5.88 + i * .75);
    const y = mix(550, 744, parked);
    ctx.save();
    ctx.globalAlpha = between(t, inTime, inTime + .28);
    box(pos[i], y, mix(196, 110, compact), mix(172, 130, compact), tileColors[i], 24);
    type(tileLabels[i], pos[i] + mix(98, 55, compact), y + mix(113, 90, compact), mix(78, 64, compact), ink, { align: 'center' });
    ctx.restore();
  }
  const message = t < 3.55 ? 'A arrives first.' : t < 5 ? 'A is at the front.' : 'A leaves first.';
  type(message, 122, 930, 61, ink, { tracking: -2 });
}

const entries = { breathe: [breathe, 8], queue: [queue, 9] };
async function render() {
  assert(entries[study] && output, 'Usage: node studies/render.cjs breathe|queue output.mp4 [seconds-for-still]');
  const [draw, duration] = entries[study];
  if (frameTime !== undefined) {
    draw(Number(frameTime));
    require('node:fs').writeFileSync(output, canvas.toBuffer('image/png'));
    return;
  }
  const ffmpeg = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
    '-s', '1920x1080', '-r', String(fps), '-i', '-', '-c:v', 'libx264', '-preset',
    'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', output],
    { stdio: ['pipe', 'ignore', 'inherit'] });
  const done = once(ffmpeg, 'exit');
  for (let frame = 0; frame < duration * fps; frame++) {
    draw(frame / fps);
    if (!ffmpeg.stdin.write(canvas.data())) await once(ffmpeg.stdin, 'drain');
  }
  ffmpeg.stdin.end();
  const [code] = await done;
  assert.equal(code, 0, 'FFmpeg render failed');
}
render().catch(error => { console.error(error); process.exitCode = 1; });
