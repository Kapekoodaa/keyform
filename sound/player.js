/* Offline by design. Only use text nodes for cue and attribution data. */
"use strict";
const $ = (id) => document.getElementById(id);
const cards = collection.cards;
const demo = {
  key: "sequence",
  group: "Product",
  title: "Product demo",
  use: "A press, a sliding tray, a film peel and a dial turn lead into the final lock.",
  build:
    "Listen to the clicks between movements. The loudest part of each slide passes before its stop.",
  check:
    "Select any cue above to open its exact take. Copy the full timeline to edit the sequence.",
  takes: [collection.demo],
};
let selected = cards[0],
  side = 0,
  pinned = null,
  queue = [],
  playing = null;
let frame = 0,
  gap = 0,
  serial = 0;
const audio = new Audio();
const small = matchMedia("(max-width: 800px)");
const letter = (index) => (index ? "B" : "A");
const choice = () => ({ card: selected, index: side });
const label = (item) =>
  item.card === demo ? demo.title : item.card.title + " · " + letter(item.index);
const take = (item) => item.card.takes[item.index];
const svgNS = "http://www.w3.org/2000/svg";

function waveform(svg, data, step) {
  const path = document.createElementNS(svgNS, "path");
  let d = "";
  for (let i = 0; i < data.length; i += step) {
    const height = Math.max(1, ...data.slice(i, i + step));
    const x = i * 4 + 2 * step;
    d += "M" + x + " " + (100 - height) + " v" + height * 2 + " ";
  }
  path.setAttribute("d", d);
  path.setAttribute("stroke", "currentColor");
  path.setAttribute("stroke-width", step * (step === 1 ? 2.7 : 2.35));
  svg.replaceChildren(path);
}

for (const group of [...new Set(cards.map((c) => c.group))].sort()) {
  $("category").add(new Option(group, group));
}

function selectCard(card, index = 0, play = $("preview").checked) {
  stop();
  selected = card;
  side = index;
  const results = $("results");
  results.querySelector("[aria-current]")?.removeAttribute("aria-current");
  results.querySelector('[data-key="' + card.key + '"]')?.setAttribute("aria-current", "true");
  show();
  $("player").scrollTop = 0;
  if (small.matches || document.activeElement?.closest("#sequence")) {
    $("player").focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
  if (play) start(false);
}

const events = collection.demo.cue.cues.map((cue) => {
  const card = cards.find((c) => c.key === cue.effect);
  const index = cue.take === "b" ? 1 : 0;
  const button = document.createElement("button");
  const stamp = document.createElement("span");
  stamp.textContent = cue.at.toFixed(2) + "s";
  stamp.className = "mono";
  button.append(stamp, " " + card.title + " " + letter(index));
  button.onclick = () => selectCard(card, index);
  $("chapters").append(button);
  return { at: cue.at, button, card, index };
});

function eventAt(time) {
  const index = events.findLastIndex((event) => event.at <= time);
  const active = events[index];
  if (active?.button.classList.contains("current")) return;
  $("chapters").querySelector(".current")?.classList.remove("current");
  active?.button.classList.add("current");
  $("takeName").textContent = active
    ? label(active) + " · " + take(active).label
    : collection.demo.label;
}

function list() {
  const family = $("category").value;
  const terms = $("query").value.toLowerCase().trim().split(/\s+/);
  const hits = cards.filter(
    (c) =>
      (!family || c.group === family) &&
      terms.every((word) =>
        [
          c.title,
          c.key,
          c.use,
          c.group,
          c.build,
          ...c.takes.flatMap((t) => [t.label, ...t.sources.map((s) => s.credit + " " + s.title)]),
        ]
          .join(" ")
          .toLowerCase()
          .includes(word),
      ),
  );
  $("count").textContent = hits.length + " of " + cards.length;
  const results = $("results");
  results.replaceChildren();
  if (!hits.length) {
    const empty = document.createElement("p");
    empty.textContent = "No matches. Try a material or choose All sounds.";
    results.append(empty);
  }
  hits.forEach((card) => {
    const row = document.createElement("button");
    const glyph = document.createElementNS(svgNS, "svg");
    glyph.setAttribute("viewBox", "0 0 768 200");
    glyph.setAttribute("preserveAspectRatio", "none");
    glyph.setAttribute("aria-hidden", "true");
    waveform(glyph, card.takes[0].waveform, 8);
    const title = document.createElement("span");
    title.textContent = card.title;
    const desc = document.createElement("small");
    desc.textContent = card.group;
    title.append(desc);
    const time = document.createElement("span");
    time.className = "mono";
    time.textContent = card.takes[0].seconds.toFixed(2) + "s";
    row.append(glyph, title, time);
    row.dataset.key = card.key;
    if (card === selected) row.setAttribute("aria-current", "true");
    row.onclick = () => selectCard(card);
    results.append(row);
  });
}

function display(item) {
  const sample = take(item);
  $("takeName").textContent = sample.label;
  waveform($("wave"), sample.waveform, 1);
  $("meter").textContent = sample.seconds.toFixed(3) + " s  /  " + sample.peak.toFixed(1) + " dBFS";
  $("ticks").replaceChildren();
  for (let i = 0; i <= 4; i++) {
    const tick = document.createElement("span");
    tick.textContent = ((sample.seconds * i) / 4).toFixed(2);
    $("ticks").append(tick);
  }
}

function show() {
  const current = choice();
  const sample = take(current);
  const sequence = selected === demo;
  $("family").textContent = selected.group + " / " + selected.key;
  for (const id of ["pin", "sides", "compare", "sample"]) $(id).hidden = sequence;
  $("sequence").hidden = !sequence;
  $("codeTitle").textContent = sequence ? "Full timeline" : "Timeline cue";
  for (const id of ["title", "use", "build", "check"]) $(id).textContent = selected[id];
  $("a").setAttribute("aria-pressed", String(side === 0));
  $("b").setAttribute("aria-pressed", String(side === 1));
  $("download").href = sample.file;
  $("cue").textContent = JSON.stringify(sample.cue, null, 2);
  $("sample").replaceChildren("CC0 sources · ");
  sample.sources.forEach((credit, i) => {
    const source = document.createElement("a");
    source.href = credit.source;
    source.textContent = credit.credit;
    source.title = credit.title;
    source.setAttribute("aria-label", credit.credit + " · " + credit.title);
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    $("sample").append(i ? ", " : "", source);
  });
  const same = pinned && pinned.card === selected && pinned.index === side;
  $("pin").setAttribute("aria-pressed", String(!!same));
  $("pin").textContent = same ? "Pinned" : "Pin take";
  $("pinned").hidden = !pinned || sequence;
  $("pin-label").textContent = pinned ? "Pinned · " + label(pinned) : "";
  $("compare").textContent = pinned && !same ? "Compare pinned" : "Compare A/B";
  $("status").textContent = label(current) + " ready";
  display(current);
}

function playButton(active) {
  const demoPlaying = active && selected === demo;
  $("demo").textContent = demoPlaying ? "Stop demo" : "Play demo";
  $("play").querySelector("span").textContent = active ? "Stop" : "Play";
  $("play")
    .querySelector("path")
    .setAttribute("d", active ? "M2 2H14V14H2Z" : "M3 1L15 8L3 15Z");
}

function level() {
  audio.volume = (Number($("volume").value) / 100) * (playing?.gain ?? 1);
}

function progress() {
  if (!playing) return;
  if (playing.card === demo) eventAt(audio.currentTime);
  const percent = audio.duration ? Math.min(1, audio.currentTime / audio.duration) : 0;
  $("needle").style.left = 100 * percent + "%";
  frame = requestAnimationFrame(progress);
}

function stop(message = "") {
  serial++;
  audio.onended = null;
  audio.onerror = null;
  audio.pause();
  clearTimeout(gap);
  cancelAnimationFrame(frame);
  $("needle").style.visibility = "hidden";
  playing = null;
  queue = [];
  $("chapters").querySelector(".current")?.classList.remove("current");
  playButton(false);
  display(choice());
  $("status").textContent = message || label(choice()) + " ready";
}

function next() {
  const token = ++serial;
  playing = queue.shift();
  const sample = take(playing);
  display(playing);
  $("status").textContent = (playing.pair ? "Matched · " : "Playing · ") + label(playing);
  $("needle").style.visibility = "visible";
  audio.src = sample.file;
  audio.loop = !playing.pair && $("loop").checked;
  level();
  playButton(true);
  audio.onended = () => {
    if (token !== serial) return;
    cancelAnimationFrame(frame);
    if (queue.length) gap = setTimeout(next, 320);
    else stop("Playback complete");
  };
  const failed = () => {
    if (token === serial) stop("Cannot play " + sample.file + ". Check the library folder.");
  };
  audio.onerror = failed;
  audio
    .play()
    .then(() => {
      if (token === serial) progress();
    })
    .catch(failed);
}

function start(pair) {
  stop();
  if (pair) {
    const cross = pinned && (pinned.card !== selected || pinned.index !== side);
    const items = cross ? [pinned, choice()] : [0, 1].map((index) => ({ card: selected, index }));
    const target = Math.min(...items.map((item) => take(item).energy));
    queue = items.map((item) => ({
      ...item,
      pair: true,
      gain: 10 ** ((target - take(item).energy) / 20),
    }));
  } else queue = [choice()];
  next();
}

$("play").onclick = () => (playing ? stop("Stopped") : start(false));
$("demo").onclick = () => (playing?.card === demo ? stop("Stopped") : selectCard(demo, 0, true));
$("compare").onclick = () => start(true);
$("loop").onchange = () => {
  audio.loop = $("loop").checked && !playing?.pair;
};
$("volume").oninput = level;
$("pin").onclick = () => {
  stop();
  pinned = pinned && pinned.card === selected && pinned.index === side ? null : choice();
  show();
  $("status").textContent = pinned ? "Pinned " + label(pinned) : "Pin removed";
};
$("clear").onclick = () => {
  stop();
  pinned = null;
  show();
  $("pin").focus();
};
["a", "b"].forEach(
  (id, index) =>
    ($(id).onclick = () => {
      const replay = playing && !playing.pair;
      stop();
      side = index;
      show();
      if (replay) start(false);
    }),
);
$("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText($("cue").textContent);
    $("status").textContent = "Cue copied";
    $("copy").textContent = "Copied";
    setTimeout(() => ($("copy").textContent = "Copy JSON"), 1600);
  } catch {
    getSelection().selectAllChildren($("cue"));
    $("status").textContent = "Cue selected. Use your device’s Copy command.";
  }
};
$("query").oninput = list;
$("category").onchange = list;
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && playing) stop("Stopped");
});
list();
show();
