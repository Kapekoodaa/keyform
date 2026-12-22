const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas");
const fs = require("node:fs"),
  { spawn } = require("node:child_process"),
  { once } = require("node:events");
const brief = require("./brief.json");
const mode = process.argv[2] || "check";
if (!["check", "preview", "render"].includes(mode))
  throw Error("Choose check, preview or render");
const preview = mode === "preview";
const outputWidth = preview ? 960 : 1920;
const fps = preview ? 24 : 60;
const duration = 17;
const scale = outputWidth / 1920;
const outDir = "out";
fs.mkdirSync(outDir, { recursive: true });
for (const family of ["Inter", "Serif", "Italic"])
  if (!GlobalFonts.registerFromPath(family + ".ttf", "F" + family))
    throw Error("Missing font " + family);
const W = 1920,
  H = 1080,
  canvas = createCanvas(outputWidth, H * scale),
  g = canvas.getContext("2d");
g.scale(scale, scale);
const mix = (a, b, u) => a + (b - a) * u;
const clip = (x) => Math.min(1, Math.max(0, x));
const phase = (t, a, b) => clip((t - a) / (b - a));
function e(t, a, b) {
  let u = phase(t, a, b);
  return u * u * u * (10 + u * (6 * u - 15));
}
const pop = (t, a, b) => 1 - (1 - phase(t, a, b)) ** 4;
const white = "#fffaf6",
  orange = brief.accent,
  dark = "#100e10";
function layer(alpha, x, y, z, angle, fn, skew = 0) {
  if (alpha <= 0) return;
  g.save();
  g.globalAlpha *= alpha;
  g.translate(x, y);
  g.rotate(angle);
  g.transform(z, 0, z * skew, z, 0, 0);
  fn();
  g.restore();
}
function box(x, y, w, h, r, c, stroke, lw = 2) {
  g.beginPath();
  g.roundRect(x, y, w, h, r);
  if (c) {
    g.fillStyle = c;
    g.fill();
  }
  if (stroke) {
    g.strokeStyle = stroke;
    g.lineWidth = lw;
    g.stroke();
  }
}
function dot(x, y, r, c) {
  g.fillStyle = c;
  g.beginPath();
  g.arc(x, y, r, 0, Math.PI * 2);
  g.fill();
}
function line(x, y, u, v, c, w = 3) {
  g.lineCap = "round";
  g.beginPath();
  g.moveTo(x, y);
  g.lineTo(u, v);
  g.strokeStyle = c;
  g.lineWidth = w;
  g.stroke();
}
function txt(
  s,
  x,
  y,
  size,
  color = white,
  family = "Inter",
  weight = 500,
  tracking = -0.035,
  align = "left",
) {
  g.font = weight + " " + size + "px F" + family;
  g.letterSpacing = tracking * size + "px";
  g.textAlign = align;
  g.fillStyle = color;
  g.fillText(s, x, y);
  return g.measureText(s).width;
}
function kineticWidth(s, size, family) {
  g.font = "400 " + size + "px F" + family;
  g.letterSpacing = -size * 0.038 + "px";
  return Array.from(s).reduce(
    (total, letter) => total + g.measureText(letter).width,
    0,
  );
}
function validateBrief() {
  const errors = [];
  for (const [key, count] of [
    ["art", 2],
    ["light", 2],
    ["navigation", 2],
    ["tools", 3],
  ]) {
    if (
      !Array.isArray(brief[key]) ||
      brief[key].length !== count ||
      brief[key].some((s) => typeof s !== "string" || !s.trim())
    )
      throw Error("Expected " + count + " strings in " + key);
  }
  if (!/^#[a-f0-9]{6}$/i.test(brief.accent))
    errors.push("Use a six-digit hex accent");
  function check(name, value, size, width, weight, tracking, family) {
    if (typeof value !== "string" || !value.trim() || /[\r\n]/.test(value))
      throw Error("Expected one line for " + name);
    g.font = weight + " " + size + "px FInter";
    g.letterSpacing = size * tracking + "px";
    const measured = family
      ? kineticWidth(value, size, family)
      : g.measureText(value).width;
    if (measured > width)
      errors.push(
        name +
          " needs " +
          Math.ceil(measured) +
          "px, available " +
          width +
          "px. Shorten it or adjust the layout.",
      );
  }
  check("brand", brief.brand, 208, 530, 400, -0.038, "Serif");
  check("title", brief.title, 224, 745, 400, -0.038, "Italic");
  check("signoff", brief.signoff, 99, 1400, 400, -0.038, "Serif");
  check("request", brief.request, 54, 1064, 490, -0.035);
  check("revision", brief.revision, 54, 1064, 490, -0.035);
  check("description", brief.description, 31, 680, 440, -0.018);
  check("action", brief.action, 26, 125, 610, -0.035);
  brief.tools.forEach((s) => check("tool " + s, s, 39, 168, 540, -0.035));
  brief.navigation.forEach((s, i) =>
    check("navigation " + i, s, 25, [125, 204][i], 500, -0.035),
  );
  if (errors.length) throw Error(errors.join("\n"));
}
function kinetic(s, x, y, size, t, family = "Serif", weight = 400) {
  g.font = weight + " " + size + "px F" + family;
  g.letterSpacing = -size * 0.038 + "px";
  let pen = x;
  for (let i = 0; i < s.length; i++) {
    const k = pop(t, i * 0.041, i * 0.041 + 0.62),
      w = g.measureText(s[i]).width;
    layer(
      k,
      pen + size * (1 - k) * 0.54,
      y + (1 - k) * size * 0.75,
      1,
      -0.28 * (1 - k),
      () => txt(s[i], 0, 0, size, white, family, weight, -0.038),
    );
    pen += w;
  }
}
function flower(x, y, r, c, t, unfold = 1) {
  layer(1, x, y, r / 100, t, () => {
    for (let i = 0; i < 9; i++) {
      g.rotate((Math.PI * 2) / 9);
      g.beginPath();
      g.moveTo(0, 0);
      g.bezierCurveTo(14, -70 * unfold, 95, -64 * unfold, 94, -30 * unfold);
      g.bezierCurveTo(92, 2, 47, -25 * unfold, 0, 0);
      g.fillStyle = c;
      g.fill();
    }
  });
}
function cursor(x, y, t, at) {
  const press = Math.exp(-((t - at) ** 2) / 0.003);
  layer(1, x, y, 1 - 0.21 * press, -0.16, () => {
    g.beginPath();
    g.moveTo(0, 0);
    for (const p of [
      [1, 52],
      [14, 39],
      [25, 59],
      [35, 54],
      [24, 34],
      [43, 32],
    ])
      g.lineTo(...p);
    g.closePath();
    g.fillStyle = "white";
    g.strokeStyle = "#1b1617";
    g.lineWidth = 3;
    g.lineJoin = "round";
    g.stroke();
    g.fill();
  });
}
let silk, land;
// Independent light plate. It begins changing 100 ms before the artwork.
function background(t) {
  const intro = e(t, 0, 1.56),
    zoom = e(t, 2.52, 3.54) - e(t, 5.28, 7.88),
    exit = e(t, 14.55, 15.46);
  const z = 1.28 + 0.58 * (1 - intro) + zoom * 0.55 + 0.12 * Math.sin(t * 0.86);
  box(0, 0, W, H, 0, "#060507");
  layer(
    (1 - exit) * (0.81 - 0.37 * e(t, 1.3, 2.09) + 0.15 * e(t, 5.3, 6.6)),
    960 + 145 * Math.sin(t * 0.88),
    540 + 99 * Math.cos(t * 1.35),
    z,
    -0.42 + 0.24 * Math.sin(t * 0.73),
    () => {
      g.drawImage(silk[0], -1200, -720, 2400, 1440);
      const k = e(t, 12.13, 12.92);
      if (k) {
        g.globalAlpha *= k;
        g.drawImage(silk[1], -1200, -720, 2400, 1440);
      }
    },
  );
}
function logo(t) {
  const start = pop(t, -0.06, 0.9),
    exit = e(t, 1.16, 1.6);
  layer(1 - exit, 960, 540, 1.03 + 0.25 * (1 - start) - 0.06 * t, 0, () => {
    flower(
      -235 * start + 235 * exit,
      0,
      94,
      white,
      -1.7 + 1.6 * start + t * 0.23 + exit * 1.5,
      0.4 + 0.6 * start,
    );
    layer(1 - e(t, 1.14, 1.46), exit * 75, 0, 1, 0, () =>
      kinetic(brief.brand, -109, 71, 208, t - 0.15),
    );
  });
}
// The selected pill hands off to the white prompt shell at 2.71 s.
function tools(t) {
  const expand = e(t, 1.4, 2.01),
    select = e(t, 2.27, 2.62),
    focus = e(t, 2.67, 3.45);

  layer(
    (1 - focus) * expand,
    960,
    540,
    1 + 0.07 * select,
    -0.085 * focus,
    () => {
      for (const [i, s] of brief.tools.entries()) {
        const x = (i - 1) * 300 * expand;
        layer(1, x, 0, 1, 0, () => {
          const active = i === 0 && t > 2.42;
          if (i === 0 && t >= 2.71) return;
          box(
            -140,
            -50,
            280,
            100,
            31,
            active ? white : "#1d1313d9",
            "#ffdbc4",
            2.4,
          );
          const c = active ? dark : white;
          if (i === 0) g.globalAlpha *= 1 - e(t, 2.57, 2.71);
          if (i === 0) {
            box(-105, -17, 40, 34, 6, null, c, 3);
            line(-104, -7, -66, -7, c);
          }
          if (i === 1) {
            box(-100, -21, 31, 42, 3, null, c, 3);
            dot(-85, -7, 7, c);
            line(-94, 12, -77, 12, c);
          }
          if (i === 2) flower(-87, 0, 23, c, t * 0.47);
          txt(s, -44, 14, 39, c, "Inter", 540);
        });
      }
    },
  );
  const p = e(t, 1.96, 2.54);
  layer((1 - e(t, 2.71, 2.91)) * p, 0, 0, 1, 0, () =>
    cursor(
      mix(1220, 666, p),
      mix(817, 564, p) - 40 * Math.sin(p * Math.PI),
      t,
      2.7,
    ),
  );
}
function prompt(t, second) {
  let a = second ? 10.04 : 3.18,
    b = second ? 11.55 : 5.03,
    send = second ? 12.14 : 5.55;
  const message = second ? brief.revision : brief.request;
  const f = phase(t, a, b),
    n = Math.floor(message.length * f);
  const inK = second ? e(t, 9.12, 9.99) : e(t, 2.62, 3.29);
  const leave = second ? e(t, 12.16, 12.94) : e(t, 5.57, 6.33);
  const dolly = second ? e(t, 10.71, 12.16) : e(t, 3.3, 5.14);
  const width = mix(280, 1220, inK),
    height = mix(100, 304, inK);
  let x = second
    ? 958 - 172 * dolly
    : mix(639, 960, inK) + 310 * inK * (1 - dolly) - leave * 1500;
  let y = second ? 740 + 607 * (1 - inK) + 795 * leave : 540 - 120 * leave;
  let scale = second
    ? 1.06 + 0.19 * dolly
    : 1.04 + 0.66 * (1 - dolly) * inK + 0.22 * leave;
  layer(
    (second ? 1 : e(t, 2.65, 2.71)) * (1 - leave),
    x,
    y,
    scale,
    second ? -0.035 + 0.035 * dolly : -0.07 * (1 - dolly) - leave * 0.17,
    () => {
      box(
        -width / 2,
        -height / 2,
        width,
        height,
        36,
        "#100d10",
        "#f5bd984f",
        2,
      );
      if (!second && t < 2.96)
        layer(1 - e(t, 2.71, 2.96), 0, 0, 1, 0, () =>
          box(-width / 2, -height / 2, width, height, 36, white),
        );
      layer(e(t, a - 0.2, a + 0.13), 0, 0, 1, 0, () => {
        const s = message.slice(0, n),
          cut = Math.max(0, n - 5);
        const w = txt(s.slice(0, cut), -544, -42, 54, white, "Inter", 490);
        const tail = txt(
          s.slice(cut),
          -544 + w,
          -42,
          54,
          n < message.length ? "#ff8b57" : white,
          "Inter",
          490,
        );
        if (n < message.length) box(-540 + w + tail, -87, 3, 56, 1, orange);
        line(-544, 72, -500, 72, white, 3);
        line(-522, 50, -522, 94, white, 3);
        for (let i = 0; i < 7; i++) {
          const h = 7 + (i % 3) * 6 + 5 * Math.sin(i + t * 6);
          line(348 + 9 * i, 71 - h, 348 + 9 * i, 71 + h, white, 4);
        }
        layer(
          1,
          513,
          70,
          1 - 0.17 * Math.exp(-((t - send) ** 2) / 0.0025),
          0,
          () => {
            box(-42, -42, 84, 84, 23, orange);
            line(0, 18, 0, -18, white, 5);
            line(-15, -3, 0, -18, white, 5);
            line(0, -18, 15, -3, white, 5);
          },
        );
        let k = e(t, b - 0.15, send - 0.08);
        if (k)
          layer(k, 0, 0, 1, 0, () =>
            cursor(
              650 - 128 * k,
              216 - 136 * k - 45 * Math.sin(k * Math.PI),
              t,
              send,
            ),
          );
      });
    },
    -0.04 * (1 - dolly),
  );
}
function code(t) {
  const enter = e(t, 5.49, 6.34),
    exit = e(t, 6.52, 7.54),
    y = 540 - 440 * (t - 6.46);
  layer(
    enter * (1 - exit),
    960 + 1480 * (1 - enter) - 420 * exit,
    y,
    1.16 - 0.24 * exit,
    0.16 * (1 - enter) - 0.11 - 0.13 * exit,
    () => {
      const rows = [
        "<main>",
        "  <header>",
        "    <nav>" + brief.navigation[0] + "</nav>",
        "  </header>",
        '  <section class="hero">',
        "    <h1>" + brief.title + "</h1>",
        "    <p>" + brief.description + "</p>",
        "    <button>" + brief.action + "</button>",
        "  </section>",
        "  <style>",
        "    color: ivory;",
        "    background: var(--sky);",
        "  </style>",
        "</main>",
      ];
      rows.forEach((s, i) => {
        const u = pop(t, 5.38 + i * 0.071, 5.98 + i * 0.071);
        layer(u, (1 - u) * 300, (i - 6) * 65, 1, 0, () => {
          let x = -415;
          for (const word of s.split(/([<>/"])/)) {
            x += txt(
              word,
              x,
              0,
              44,
              /^[<>/"]$/.test(word)
                ? "#ff9f70"
                : [
                      brief.title,
                      brief.description,
                      brief.action,
                      "hero",
                    ].includes(word)
                  ? "#c2ffa0"
                  : "#fff4d8",
              "Inter",
              580,
              -0.02,
            );
          }
        });
      });
    },
    -0.17,
  );
}
// All content shares the page transform, including the moving clip mask.
function scene(t) {
  const appear = e(t, 6.65, 7.86),
    pan = e(t, 9.08, 10.12),
    returning = e(t, 12.1, 13.07),
    move = pan - returning,
    exit = e(t, 14.25, 15.23);
  const scale =
    0.46 +
    0.64 * appear +
    0.26 * move +
    0.16 * returning +
    0.065 * Math.sin((t - 7) * 0.81);
  layer(
    appear * (1 - exit),
    960 + 730 * (1 - appear) + 210 * move - 145 * exit,
    534 - 413 * move - 1220 * exit,
    scale,
    -0.25 * (1 - appear) - 0.042 * move + 0.036 * Math.sin((t - 8.6) * 1.15),
    () => {
      const w = 1260,
        h = 724;
      box(-630, -362, w, h, 34, "#130d13");
      g.save();
      g.clip();
      g.drawImage(land[0], -630, -362, w, h);
      const p = e(t, 12.23, 13.04);
      if (p) {
        g.save();
        const x = 1690 - 2620 * p;
        g.beginPath();
        g.moveTo(x, -400);
        g.lineTo(1700, -400);
        g.lineTo(1700, 400);
        g.lineTo(x - 345, 400);
        g.closePath();
        g.clip();
        g.drawImage(land[1], -630, -362, w, h);
        g.restore();
      }
      flower(-538, -274, 34, white, t * 0.17);
      txt(brief.title, -484, -260, 38, white, "Inter", 630);
      txt(brief.navigation[0], 212, -265, 25);
      txt(brief.navigation[1], 354, -265, 25);
      kinetic(brief.title, -548, 56, 224, t - 7.12, "Italic");
      layer(pop(t, 7.42, 8.05), 0, 25 * (1 - pop(t, 7.42, 8.05)), 1, 0, () => {
        txt(brief.description, -538, 149, 31, white, "Inter", 440, -0.018);
        box(-538, 207, 218, 64, 32, white);
        txt(brief.action, -505, 248, 26, dark, "Inter", 610);
        line(-374, 245, -355, 226, dark);
        line(-370, 226, -355, 226, dark);
        line(-355, 226, -355, 241, dark);
      });
      g.restore();
      box(-630, -362, w, h, 34, null, p > 0.54 ? "#aecaffad" : "#ffce98ad", 2);
    },
    -0.24 * (1 - appear) + 0.053 * move,
  );
}
function draw(t) {
  background(t);
  if (t < 1.9) logo(t);
  if (t >= 1.27 && t < 3.45) tools(t);
  if (t >= 2.62 && t < 6.33) prompt(t, false);
  if (t >= 5.49 && t < 7.54) code(t);
  if (t >= 6.65 && t < 15.23) scene(t);
  if (t >= 9.08 && t < 12.94) prompt(t, true);
  if (t >= 14.68) {
    const f = pop(t, 14.68, 15.65);
    layer(f, 960, 512 + 270 * (1 - f), 0.62 + 0.38 * f, 0, () => {
      flower(0, -73, 91, "#ffc397", t * 0.31 + 1.56 * (1 - f));
      kinetic(
        brief.signoff,
        -kineticWidth(brief.signoff, 99, "Serif") / 2,
        121,
        99,
        t - 14.95,
        "Serif",
      );
    });
  }
}
async function run() {
  validateBrief();
  const imgs = await Promise.all(
    [...brief.light, ...brief.art].map((s) => loadImage(s)),
  );
  silk = imgs.slice(0, 2);
  land = imgs.slice(2);
  if (mode === "check") {
    // Optional argument samples 15 instants around a contact or mask boundary.
    const center = Number(process.argv[3]);
    const step = Number(process.argv[4] ?? 1 / 60);
    if (process.argv[3] !== undefined &&
        (!(step > 0) || !(center >= 7 * step && center + 7 * step < duration)))
      throw Error("Choose a center and positive spacing in seconds inside the film");
    const detail = Number.isFinite(center);
    const times = detail
      ? Array.from({ length: 15 }, (_, i) => +(center + (i - 7) * step).toFixed(5))
      : [
      0.86, 2.52, 2.78, 4.99, 5.55, 6.46, 7.36, 8.52, 9.64, 11.86, 12.62, 13.84,
      14.74, 15.28, 16.3,
    ];
    const sheet = createCanvas(1440, 1350),
      grid = sheet.getContext("2d");
    for (const [i, t] of times.entries()) {
      draw(t);
      grid.drawImage(canvas, (i % 3) * 480, Math.floor(i / 3) * 270, 480, 270);
      fs.writeFileSync("out/" + t + ".jpg", canvas.toBuffer("image/jpeg", 92));
    }
    const name = detail ? "out/strip-" + center + ".jpg" : "out/frames.jpg";
    fs.writeFileSync(name, sheet.toBuffer("image/jpeg", 92));
    console.log("Inspect", name, "and individual stills in out/", times);
    return;
  }
  const ff = spawn(
    "ffmpeg",
    [
      "-v",
      "error",
      "-y",
      "-f",
      "rawvideo",
      "-pix_fmt",
      "rgba",
      "-s",
      outputWidth + "x" + H * scale,
      "-r",
      String(fps),
      "-i",
      "-",
      "-i",
      "score.wav",
      "-c:v",
      "libx264",
      "-preset",
      "veryfast",
      "-crf",
      "16",
      "-pix_fmt",
      "yuv420p",
      "-c:a",
      "aac",
      "-b:a",
      "256k",
      "-movflags",
      "+faststart",
      "out/" + mode + ".mp4",
    ],
    { stdio: ["pipe", "ignore", "inherit"] },
  );
  const done = once(ff, "exit");
  const accumulated = createCanvas(canvas.width, canvas.height),
    a = accumulated.getContext("2d");
  const glow = createCanvas(240, 135),
    small = glow.getContext("2d");
  for (let i = 0; i < duration * fps; i++) {
    const t = i / fps;
    const fast = [
      [1.28, 1.92],
      [2.65, 3.2],
      [5.58, 6.45],
      [6.71, 7.53],
      [9.18, 9.97],
      [12.17, 12.94],
      [14.36, 15.08],
    ].some(([x, y]) => t > x && t < y);
    const count = fast && !preview ? 3 : 1;
    for (let j = 0; j < count; j++) {
      draw(t + (j - (count - 1) * 0.5) * 0.0057);
      a.globalAlpha = 1 / (j + 1);
      a.drawImage(canvas, 0, 0);
    }
    small.drawImage(accumulated, 0, 0, 240, 135);
    a.globalCompositeOperation = "screen";
    a.globalAlpha = 0.16;
    a.drawImage(glow, 0, 0, canvas.width, canvas.height);
    a.globalCompositeOperation = "source-over";
    a.globalAlpha = 1;
    if (!ff.stdin.write(accumulated.data())) await once(ff.stdin, "drain");
  }
  ff.stdin.end();
  process.exitCode = (await done)[0];
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
