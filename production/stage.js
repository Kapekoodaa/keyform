// Pure frame evaluation. All times are absolute seconds.
const clamp = (x) => Math.max(0, Math.min(1, x));
function ease(x, curve) {
  switch (curve) {
    case "hold":
      return 0;
    case "linear":
      return x;
    case "in":
      return x ** 3;
    case "out":
      return 1 - (1 - x) ** 3;
    case "anticipate":
      return x * x * (2.7 * x - 1.7);
    case "spring":
      return 1 - (1 - x) ** 3 * Math.cos(10 * x);
    case "bounce": {
      let a = 7.5625,
        b = 2.75;
      if (x < 1 / b) return a * x * x;
      if (x < 2 / b) return a * (x - 1.5 / b) ** 2 + 0.75;
      if (x < 2.5 / b) return a * (x - 2.25 / b) ** 2 + 0.9375;
      return a * (x - 2.625 / b) ** 2 + 0.984375;
    }
    default:
      return x * x * (3 - 2 * x);
  }
}
function mix(a, b, u) {
  if (typeof a === "number") return a + (b - a) * u;
  if (/^#[a-f0-9]{6}(?:[a-f0-9]{2})?$/i.test(a) && b.startsWith("#")) {
    const parts = (v) =>
      v
        .slice(1)
        .padEnd(8, "f")
        .match(/../g)
        .map((x) => parseInt(x, 16));
    let end = parts(b);
    return (
      "#" +
      parts(a)
        .map((v, i) =>
          Math.round(mix(v, end[i], clamp(u)))
            .toString(16)
            .padStart(2, "0"),
        )
        .join("")
    );
  }
  return a;
}
function value(track, t) {
  if (!Array.isArray(track)) return track;
  // Audio curves can be thousands of keys long.
  let lo = 0, hi = track.length;
  if (t <= track[0][0]) return track[0][1];
  while (lo + 1 < hi) {
    const mid = (lo + hi) >>> 1;
    if (track[mid][0] <= t) lo = mid;
    else hi = mid;
  }
  const prev = track[lo], next = track[hi];
  if (!next) return prev[1];
  return mix(prev[1], next[1], ease((t-prev[0])/(next[0]-prev[0]), next[2]));
}
function sample(obj, t) {
  let o = {};
  for (let [k, v] of Object.entries(obj))
    o[k] = ["points", "morph", "clip"].includes(k) ? v : value(v, t);
  for (let [k, spec] of Object.entries(obj.bind || {})) {
    let n =
      value(T.signals[spec.signal], t) * (spec.factor ?? 1) + (spec.bias ?? 0);
    o[k] =
      k === "text"
        ? (obj.text === "{}" ? "" : obj.text) +
          Math.round(n) +
          (spec.suffix || "")
        : n;
  }
  return o;
}
let W,
  H,
  T,
  canvas,
  c,
  scale,
  media = {},
  noise;
window.prepare = async ({ brief, timeline, fonts, urls, ratio }) => {
  W = brief.width;
  H = brief.height;
  T = timeline;
  noise = null;
  media = {};
  canvas = document.createElement("canvas");
  canvas.width = Math.ceil((W * ratio) / 2) * 2;
  canvas.height = Math.ceil((H * ratio) / 2) * 2;
  scale = canvas.width / W;
  c = canvas.getContext("2d", { alpha: false });
  for (let [name, url] of Object.entries(fonts)) {
    let face = new FontFace(name, "url(" + url + ")", {
      weight: name === "Inter" ? "100 900" : "normal",
    });
    document.fonts.add(await face.load());
  }
  for (let o of T.layers.filter((o) => o.src)) {
    let el = o.kind === "video" ? document.createElement("video") : new Image();
    if (o.kind === "video") el.muted = true;
    await new Promise((ok, fail) => {
      el[o.kind === "video" ? "onloadeddata" : "onload"] = ok;
      el.onerror = () => fail(Error("Cannot decode " + o.src));
      el.src = urls[o.src];
    });
    media[o.id] = el;
  }
  if (T.grain) {
    let n = document.createElement("canvas");
    n.width = n.height = 256;
    let ctx = n.getContext("2d"),
      im = ctx.createImageData(256, 256),
      seed = 37;
    for (let i = 0; i < im.data.length; i += 4) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      im.data.set([seed >>> 24, seed >>> 24, seed >>> 24, 255], i);
    }
    ctx.putImageData(im, 0, 0);
    noise = c.createPattern(n, "repeat");
  }
  return [canvas.width, canvas.height];
};
function draw(o, t, cam, boxes) {
  let {
    id,
    kind,
    w = 100,
    h = 100,
    x = 0,
    y = 0,
    fill = "#ffffff",
    size = 80,
    opacity = 1,
    scale: z = 1,
    progress = 1,
  } = o;
  let depth = o.depth || 0;
  if (!o.parent) {
    let parallax = 1 / (1 + Math.max(-0.95, depth));
    x = W / 2 + (x - cam.x) * parallax;
    y = H / 2 + (y - cam.y) * parallax;
    z *= parallax;
  }
  c.translate(x, y);
  c.rotate(((o.rotate || 0) * Math.PI) / 180);
  c.scale(
    z * (o.sx ?? 1) * Math.cos(((o.tilt || 0) * Math.PI) / 180),
    z * (o.sy ?? 1),
  );
  c.globalAlpha *= clamp(opacity);
  if (o.clip) {
    c.beginPath();
    c.rect(...o.clip);
    c.clip();
  }
  if (o.blend) c.globalCompositeOperation = o.blend;
  if (o.glow || o.shadow) {
    c.shadowColor = o.glow ? fill : "#00000099";
    c.shadowBlur = (o.glow || o.shadow) * scale;
    c.shadowOffsetY = (o.shadow || 0) * scale * 0.4;
  }
  let blur =
    (o.blur || 0) + (cam.focus != null ? Math.abs(depth - cam.focus) * 12 : 0);
  if (blur > 0.1) c.filter = "blur(" + blur * scale + "px)";
  let left = -w / 2,
    top = -h / 2,
    baseline = 0;
  if (kind === "text") {
    c.direction = o.direction || "ltr";
    c.font =
      (o.weight || 400) +
      " " +
      size +
      'px "' +
      (o.font || "Inter").replace(/["\\]/g, "") +
      '"';
    c.letterSpacing = (o.tracking || 0) + "px";
    c.textAlign = "left";
    let m = c.measureText(o.text);
    w = m.width;
    h = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
    left = o.align === "left" ? 0 : o.align === "right" ? -w : -w / 2;
    top = -h / 2;
    baseline = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2;
  }
  let mat = c.getTransform(),
    corners = [
      [left, top],
      [left + w, top],
      [left, top + h],
      [left + w, top + h],
    ].map(([x, y]) => mat.transformPoint({ x, y }));
  let xs = corners.map((v) => v.x / scale),
    ys = corners.map((v) => v.y / scale);
  if (c.globalAlpha > 0.15)
    boxes.push({
      id,
      rect: [
        Math.min(...xs),
        Math.min(...ys),
        Math.max(...xs),
        Math.max(...ys),
      ],
      fill,
      opacity: c.globalAlpha,
      text: o.text,
    });
  if (o.reveal != null) {
    c.beginPath();
    c.rect(
      left - size * 0.02,
      top - h * 0.1,
      (w + size * 0.04) * clamp(o.reveal),
      h * 1.2,
    );
    c.clip();
  }
  const main = o.bloom > 0 && !geometryOnly ? isolateLight() : null;
  if (main && kind === "text") {
    c.direction = main.direction;
    c.font = main.font;
    c.letterSpacing = main.letterSpacing;
  }
  c.fillStyle = fill;
  if (o.gradient) {
    let g = o.radial
      ? c.createRadialGradient(0, 0, 0, 0, 0, Math.max(w, h) / 2)
      : c.createLinearGradient(left, top, left + w, top + h);
    g.addColorStop(0, fill);
    g.addColorStop(1, o.gradient);
    c.fillStyle = g;
  }
  c.strokeStyle = o.outline || fill;
  c.lineWidth = o.stroke || 1;
  c.lineCap = "round";
  c.lineJoin = "round";
  if (kind === "field") {
    if (!geometryOnly) drawField(o, t);
  } else if (kind === "text") {
    if (o.unit) {
      let segments =
        o.unit === "word"
          ? o.text.split(/(\s+)/)
          : Array.from(new Intl.Segmenter().segment(o.text), (s) => s.segment);
      let offset = left;
      segments.forEach((s, i) => {
        let u = clamp((t - o.start - i * (o.stagger ?? 0.04)) / 0.28);
        c.save();
        c.globalAlpha *= u;
        c.fillText(s, offset, baseline + (1 - u) ** 2 * size * 0.6);
        c.restore();
        offset += c.measureText(s).width;
      });
    } else {
      let str =
        o.progress == null
          ? o.text
          : Array.from(new Intl.Segmenter().segment(o.text), (s) => s.segment);
      c.fillText(
        typeof str === "string"
          ? str
          : str.slice(0, Math.round(str.length * progress)).join(""),
        left,
        baseline,
      );
    }
  } else if (o.src) c.drawImage(media[id], left, top, w, h);
  else {
    c.beginPath();
    if (kind === "rect")
      c.roundRect(left, top, w, h, Math.max(0, o.radius || 0));
    if (kind === "ellipse")
      c.ellipse(0, 0, Math.abs(w) / 2, Math.abs(h) / 2, 0, 0, 2 * Math.PI);
    if (kind === "cursor") {
      c.moveTo(0, 0);
      for (let p of [
        [4, 38],
        [13, 28],
        [20, 44],
        [28, 40],
        [21, 25],
        [35, 25],
      ])
        c.lineTo(...p);
      c.closePath();
    }
    if (kind === "path") {
      let pts = o.points.map((p, i) =>
        o.morph ? p.map((v, j) => mix(v, o.morph[i][j], progress)) : p,
      );
      c.moveTo(...pts[0]);
      let count = (pts.length - 1) * (o.morph ? 1 : clamp(progress));
      for (let i = 1; i <= Math.ceil(count); i++)
        c.lineTo(
          ...pts[i].map((v, j) =>
            mix(pts[i - 1][j], v, Math.min(1, count - i + 1)),
          ),
        );
      if (o.closed) c.closePath();
    }
    if (kind !== "path" || o.closed) c.fill();
    if (o.stroke || (kind === "path" && !o.closed)) c.stroke();
  }
  if (main) emitLight(main, o.bloom);
}
let geometryOnly = false;
function paint(t) {
  let layers = T.layers.map((l) => sample(l, t)),
    cam = { x: W / 2, y: H / 2, zoom: 1, ...sample(T.camera || {}, t) },
    boxes = [];
  if (cam.follow) {
    let target = layers.find((o) => o.id === cam.follow);
    cam.x = target.x ?? 0;
    cam.y = target.y ?? 0;
  }
  let shake = cam.shake || 0;
  c.save();
  c.scale(scale, scale);
  c.fillStyle = value(T.background, t);
  c.fillRect(0, 0, W, H + 2 / scale);
  c.translate(
    W / 2 + shake * Math.sin(t * 53),
    H / 2 + shake * Math.cos(t * 67),
  );
  c.scale(cam.zoom, cam.zoom);
  c.translate(-W / 2, -H / 2);
  function visit(parent) {
    for (let o of layers)
      if (o.parent === parent && t >= o.start && t < o.end) {
        c.save();
        draw(o, t, cam, boxes);
        c.filter = "none";
        c.shadowColor = "transparent";
        c.globalCompositeOperation = "source-over";
        visit(o.id);
        c.restore();
      }
  }
  visit(undefined);
  c.restore();
  if (noise) {
    c.save();
    c.globalAlpha = T.grain;
    c.fillStyle = noise;
    c.translate(-Math.floor(t * 978) % 255, 0);
    c.fillRect(0, 0, canvas.width + 256, canvas.height);
    c.restore();
  }
  return { boxes, cam };
}
window.frame = async ([time, fps, only]) => {
  geometryOnly = only;
  for (let o of T.layers.filter(
    (o) => o.kind === "video" && time >= o.start && time < o.end,
  )) {
    let v = media[o.id],
      next = Math.min(time - o.start + (o.offset || 0), v.duration - 0.001);
    if (Math.abs(v.currentTime - next) > 0.00001)
      await new Promise((ok) => {
        v.onseeked = ok;
        v.currentTime = next;
      });
  }
  let blurred;
  if (T.shutter && !only) {
    paint(Math.max(0, time - T.shutter / fps));
    blurred = await createImageBitmap(canvas);
  }
  let result = paint(time);
  if (blurred) {
    c.globalAlpha = 0.35;
    c.drawImage(blurred, 0, 0);
    blurred.close();
    c.globalAlpha = 1;
  }
  if (!only) result.image = canvas.toDataURL("image/jpeg", 0.98).split(",")[1];
  return result;
};
