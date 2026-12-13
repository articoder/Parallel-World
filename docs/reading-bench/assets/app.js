const $ = selector => document.querySelector(selector);
const app = $("#app");
const localSnapshot = window.readingBenchSnapshot;
const state = {sets: [], set: "v1", windows: [], layer: null, repeat: 1, hover: null, canvases: [], key: null, showKey: true, aboutImages: false, epoch: 0, coder: "", enter: "page"};
let disposeScoreHelp, disposeDocToc;
const escape = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const number = value => value == null ? "—" : Number(value).toFixed(3);
const probability = value => value != null && value < 0.001 ? "<0.001" : number(value);
const percent = value => value == null ? "—" : `${(value * 100).toFixed(1)}%`;
const dataset = () => state.sets.find(s => s.id === state.set);
const rounds = {
  v1: {
    tab: "Round 1",
    title: "First trial",
    added: "The first version of the test: four everyday AI assistants, one visual matching model and a simple rule that picks unusually bright or dark squares read 19 images of the 10 mapped features and 8 background images, from two map layers.",
    why: "To check that the test works: every tool answers the same blind question, and each answer is scored against the archaeologists' map.",
    gained: "A working test and an early warning: three of the four AI assistants marked squares on at least 7 in 10 background images. None of the 19 feature images came from a layer where the survey report says the feature can be seen.",
  },
  v2: {
    tab: "Round 2",
    title: "More image layers",
    added: "The same features, tools and instructions, with more map layers added, including figures extracted from ASE Report 2024128. Feature images rose from 19 to 58.",
    why: "To compare winter with spring and one map type with another, and to include images where the survey report says the feature is visible (now 9 of the 10 features).",
    gained: "The winter and spring comparison showed no clear difference for the AI assistants. A follow-up check showed that half of all mapped feature squares sit in the middle four squares, so a tool that favours the centre looks good on raw scores without reading the image.",
  },
  v3: {
    tab: "Round 3",
    title: "Main results",
    tag: "Main",
    added: "The same 66 images. The three main AI assistants read each image with the original short instructions and again with longer guided instructions (site background, notes on map types and two examples), all at Extra High thinking effort. Three newer visual matching models joined the original. Each main assistant therefore appears twice; Gemini 3.8 Flash and GPT-6.2-Astra Max were added later for reference.",
    why: "To test whether longer instructions, more thinking time or a newer visual matching model helps.",
    gained: "A clear answer: longer instructions, heavier AI settings and newer visual models made no clear difference on 10 features from one site, showing that real progress depends on broader multi-site data and paired colour photos rather than longer instructions. The original instructions and ConvNeXt visual baseline were kept for the final report.",
    further: "posthoc.md",
    findings: [
      ["Everyday AI assistants spot clear visible marks, but their overall score across all images is still uncertain.",
        "On the 14 images where the survey report marks a feature as visible, the strongest assistants scored well (+18.9 points for GPT-6-Astra and +13.3 points for GPT-6.1-Sol). Across all 58 mixed test images, however, their main scores (+2.3 to +7.5 points) had wide likely ranges crossing 0, showing no clear overall gain beyond guessing by position."],
      ["They flag everyday ground marks outside mapped archaeology very often.",
        "On background images taken at least 10 metres outside the mapped features, the AI assistants still marked squares on 70.8% to 95.8% of images (roughly 7 to 10 out of every 10). Teaching future tools what everyday modern features look like is essential to cut false alarms."],
      ["Their descriptions match real shapes in the image, but mistake modern paths and fences for archaeology.",
        "In an AI-assisted review of 264 descriptions (not independently checked by an archaeologist), the assistants almost never invented shapes (0% to 3%) and never wrote vague filler (0%). Instead, they mistook real footpaths, tracks and fences for buried features in 7.6% to 53.0% of replies."],
      ["Visual matching models picked up subtle patterns in open grass, yet left nearly all visible specialist maps blank.",
        "All five visual matching models beat both guessing by position (+6.3 to +10.1 points) and blind picks inside open grass (+6.0 to +9.8 points). However, specialist plant health and ground height maps had too few separate mapped features to compare against, leaving 13 or all 14 visible images blank, and results relied heavily on a few photos of the same grass field ({further})."],
      ["Longer instructions and heavier AI settings did not help, while pairing a specialist map with a normal colour photo showed real promise.",
        "Compared with the original settings, longer instructions with examples (score change −0.2 points), more thinking time (+0.3 to +0.6 points) and newer visual models (+0.0 to +1.9 points) made no clear difference. In a single exploratory check on GPT-6.1-Sol, showing a specialist map beside a normal colour photo from the same flight was the only change that cut background false alarms (from 7 of 8 down to 3 of 8) without losing hits on visible features (64.3%)."],
    ],
    meaning: "current AI is not a standalone archaeology detector on 10 features from one site. Even so, the assistants' grounded visual observations are ready to spark workshop discussions alongside archaeologists, and these tests point directly to multi-site data and paired colour imagery for future work.",
  },
};
const findingsKey = "Each test image is divided into a 4×4 grid of 16 squares, and each tool picks up to three squares where it thinks a feature lies, or leaves the image blank. Because half of the mapped feature squares sit in the middle four squares, our main score subtracts what a tool's chosen grid positions alone would earn on the other features: 0 means no better than guessing by position, positive scores are better and negative scores are worse. Because this test covers 10 features at one site, scores come with wide margins of uncertainty.";
const setLabel = id => rounds[id] ? `${rounds[id].tab} (${rounds[id].title.toLowerCase()})` : id;
const aboutImages = [
  ["Where the images come from", "Archaeology South-East recorded two drone surveys of Whitehawk Camp, in December 2023 and April 2024: colour photos plus near-infrared and plant health maps. Missing layers came from the less detailed figures in ASE Report 2024128. All layers share the same map coordinates."],
  ["How each area was cut", "Each mapped feature has one square area, about three times its length (60 to 150 metres across), placed at random over it. The same square is cut from every date and layer. Background areas lie at least 10 metres from any mapped feature."],
  ["What each tool receives", "Everyday AI assistants receive the gridded image at a fixed size with fixed written instructions. Visual matching models (ConvNeXt and DINOv3) receive the same ground patch without grid lines or text instructions, comparing each square against example squares from other separate features on the same layer. No file name, feature number or answer for the target image is ever given."],
  ["Why a grid", "It turns ‘where is the feature?’ into one question every tool can answer: choose up to three squares, or none. Each square is a known patch of ground, about 15 to 37 metres across, so answers can be checked against the archaeologists’ outline. On mapped feature images, Matched map is the share of chosen squares that overlap the feature, and Blind-guess chance is the hit rate expected from picking squares blindly."],
];
const layerTypes = {
  RGB: "Ordinary colour drone photograph",
  NIR: "Near-infrared greyscale map showing subtle differences in grass moisture and vigour",
  DEM: "Shaded ground height map showing slight bumps and hollows",
};
function layerSummary(layer) {
  const base = layerTypes[layer.index] || "Plant health map highlighting subtle grass differences";
  return layer.source === "report_figure"
    ? `${base} (extracted from ASE Report 2024128, lower detail than raw survey files)`
    : base;
}
const kindNames = {
  feature: "Mapped feature",
  background: "Background area",
  dev: "Practice image",
};
const kindLabel = kind => kindNames[kind] || kind;
const windowLabel = windowId => {
  const match = /^w_0*(\d+)$/.exec(String(windowId));
  return match ? `Area ${match[1]} (${windowId})` : String(windowId);
};
const resultURL = name => localSnapshot
  ? `assets/results/${encodeURIComponent(state.set)}/${name.split("?", 1)[0]}`
  : `/api/results/${encodeURIComponent(state.set)}/${name}`;

async function api(path, options = {}) {
  if (localSnapshot) {
    if (path === "/api/sets") return localSnapshot.sets;
    if (path.startsWith("/api/documents/")) {
      const docId = decodeURIComponent(path.slice("/api/documents/".length));
      if (localSnapshot.documents && Object.hasOwn(localSnapshot.documents, docId)) {
        return localSnapshot.documents[docId];
      }
      throw new Error("This document is not included in the offline copy.");
    }
    const responses = localSnapshot.responses[state.set];
    if (responses && Object.hasOwn(responses, path)) return responses[path];
    throw new Error("This result is not included in the offline copy.");
  }
  const url = new URL(path, location.origin);
  if (!path.startsWith("/api/documents/")) url.searchParams.set("set", state.set);
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed (${response.status})`);
  }
  return response.json();
}
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const easing = {standard: "cubic-bezier(0.25, 1, 0.5, 1)", settle: "cubic-bezier(0.22, 1, 0.36, 1)"};

function motionIn(element, {y = 4, duration = 220, delay = 0} = {}) {
  if (!element?.animate) return null;
  const still = reducedMotion.matches || !y;
  return element.animate(still
    ? [{opacity: 0}, {opacity: 1}]
    : [{opacity: 0, transform: `translateY(${y}px)`}, {opacity: 1, transform: "none"}], {
    duration: reducedMotion.matches ? Math.min(duration, 150) : duration,
    delay: reducedMotion.matches ? 0 : delay,
    easing: easing.settle,
    fill: "backwards",
  });
}

function motionOut(element, {y = 0, duration = 140} = {}) {
  if (!element?.animate) return Promise.resolve();
  const still = reducedMotion.matches || !y;
  const animation = element.animate(still
    ? [{opacity: 1}, {opacity: 0}]
    : [{opacity: 1, transform: "none"}, {opacity: 0, transform: `translateY(${y}px)`}],
  {duration, easing: easing.standard, fill: "forwards"});
  // A background tab can pause animations; the timer makes sure a closing element still closes.
  return Promise.race([animation.finished, new Promise(resolve => setTimeout(resolve, duration + 80))]).catch(() => {});
}

function toggleShown(element, show) {
  if (!element) return;
  const token = String(Math.random());
  element.dataset.motion = token;
  element.getAnimations?.().forEach(animation => animation.cancel());
  if (show) {
    if (!element.hidden) return;
    element.hidden = false;
    motionIn(element, {y: -3, duration: 200});
  } else if (!element.hidden) {
    motionOut(element, {duration: 130}).then(() => {
      if (element.dataset.motion !== token) return;
      element.hidden = true;
      element.getAnimations?.().forEach(animation => animation.cancel());
    });
  }
}

function rememberRows(nodes, keyOf) {
  return new Map([...nodes].map(node => [keyOf(node), node.getBoundingClientRect().top]));
}

function slideRows(before, nodes, keyOf, duration = 380) {
  if (!before?.size || reducedMotion.matches) return;
  const list = [...nodes];
  // Rows that are still sliding from an earlier sort are measured at their resting place.
  list.forEach(node => node.getAnimations?.().forEach(animation => { if (animation.id === "row-slide") animation.cancel(); }));
  for (const node of list) {
    const start = before.get(keyOf(node));
    if (start === undefined || !node.animate) continue;
    const offset = start - node.getBoundingClientRect().top;
    if (Math.abs(offset) >= 1) node.animate([{transform: `translateY(${offset}px)`}, {transform: "none"}], {duration, easing: easing.settle, id: "row-slide"});
  }
}

const thumbPlaces = {};
// Tracks change size without a window resize, for example when a scrollbar appears and the
// stretched header links narrow, so each track is watched directly and resynced in place.
const thumbObserver = typeof ResizeObserver === "function"
  ? new ResizeObserver(entries => entries.forEach(({target}) => {
    if (target.isConnected) syncThumb(target, target.dataset.thumb, {animate: false});
  }))
  : null;
const watchedTracks = new Set();
function watchTrack(track) {
  if (!thumbObserver || watchedTracks.has(track)) return;
  for (const old of watchedTracks) if (!old.isConnected) { thumbObserver.unobserve(old); watchedTracks.delete(old); }
  thumbObserver.observe(track);
  watchedTracks.add(track);
}
function syncThumb(track, name, {animate = true} = {}) {
  if (!track) return;
  track.classList.add("has-thumb");
  track.dataset.thumb = name;
  watchTrack(track);
  let thumb = track.querySelector(":scope > .segment-thumb");
  if (!thumb) {
    thumb = document.createElement("span");
    thumb.className = "segment-thumb";
    thumb.setAttribute("aria-hidden", "true");
    track.prepend(thumb);
  }
  const active = track.querySelector(':scope > .active, :scope > .selected, :scope > [aria-pressed="true"]');
  if (!active || !active.offsetParent) {
    thumb.style.opacity = "0";
    delete thumbPlaces[name];
    return;
  }
  const place = {x: active.offsetLeft, y: active.offsetTop, w: active.offsetWidth, h: active.offsetHeight};
  const previous = thumbPlaces[name];
  Object.assign(thumb.style, {width: `${place.w}px`, height: `${place.h}px`, transform: `translate(${place.x}px, ${place.y}px)`, opacity: "1"});
  if (animate && previous && !reducedMotion.matches && thumb.animate
      && (previous.x !== place.x || previous.y !== place.y || previous.w !== place.w || previous.h !== place.h)) {
    thumb.animate([
      {transform: `translate(${previous.x}px, ${previous.y}px) scale(${previous.w / place.w}, ${previous.h / place.h})`},
      {transform: `translate(${place.x}px, ${place.y}px)`},
    ], {duration: 340, easing: easing.settle});
  }
  thumbPlaces[name] = place;
}
if (!thumbObserver) addEventListener("resize", () => {
  document.querySelectorAll(".has-thumb").forEach(track => syncThumb(track, track.dataset.thumb, {animate: false}));
}, {passive: true});

function notice(message = "") {
  const box = $("#notice");
  if (box.textContent === message) return;
  box.textContent = message;
  if (message) motionIn(box, {y: -4, duration: 220});
}
function selectedReader(reader, runs) {
  return runs.find(r => r.reader_id === reader.id && r.repeat === state.repeat)
    || (["brightness", "cnn_prototype"].includes(reader.route) ? runs.find(r => r.reader_id === reader.id) : null);
}
function cellBox(cell, item, size) {
  const col = cell.charCodeAt(0) - 65, row = Number(cell[1]) - 1;
  const margin = (size - item.px) / 2, step = item.px / 4;
  return [margin + col * step, margin + row * step, step, step];
}
function clearedContext(canvas, image) {
  if (canvas.width !== image.naturalWidth || canvas.height !== image.naturalHeight) {
    canvas.width = image.naturalWidth; canvas.height = image.naturalHeight;
  }
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  return ctx;
}
function paintKey(panel) {
  const {keyCanvas, image, item} = panel;
  if (!image.complete || !image.naturalWidth) return;
  const ctx = clearedContext(keyCanvas, image);
  if (!state.key) return;
  for (const cell of state.key.key_strict) {
    const [x,y,w,h] = cellBox(cell, item, keyCanvas.width);
    ctx.fillStyle = "#ffb00024"; ctx.fillRect(x,y,w,h);
    ctx.strokeStyle = "#ffb000"; ctx.lineWidth = 5; ctx.strokeRect(x+4,y+4,w-8,h-8);
  }
  for (const ring of state.key.polygons) {
    for (const [stroke,width] of [["white",7],["#c0262d",4]]) {
      ctx.beginPath(); ring.forEach(([x,y],i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
      ctx.closePath(); ctx.strokeStyle = stroke; ctx.lineWidth = width; ctx.stroke();
    }
  }
}
function paintMarks(panel) {
  const {canvas, image, item, run, colour} = panel;
  if (!image.complete || !image.naturalWidth) return;
  const ctx = clearedContext(canvas, image);
  (run?.cells || []).forEach((pick,index) => {
    const [x,y,w,h] = cellBox(pick.cell,item,canvas.width);
    ctx.strokeStyle = "white"; ctx.lineWidth = index === 0 ? 11 : 8; ctx.strokeRect(x+11,y+11,w-22,h-22);
    ctx.strokeStyle = colour; ctx.lineWidth = index === 0 ? 7 : 4; ctx.strokeRect(x+11,y+11,w-22,h-22);
  });
  if (state.hover) {
    const [x,y,w,h] = cellBox(state.hover,item,canvas.width);
    ctx.fillStyle = "#ffffff35"; ctx.fillRect(x,y,w,h);
    ctx.strokeStyle = "#163e3b"; ctx.lineWidth = 3; ctx.strokeRect(x+1,y+1,w-2,h-2);
  }
}
function paint(panel) { paintKey(panel); paintMarks(panel); }
function redraw() { state.canvases.forEach(paint); }
function redrawMarks() { state.canvases.forEach(paintMarks); }
function mountImage(container, item, run, colour) {
  container.innerHTML = `<img src="${escape(item.image_url)}" alt="${escape(item.layer.survey)} ${escape(item.layer.index)} image with a four by four grid"><canvas class="key-layer" aria-hidden="true"></canvas><canvas class="marks-layer" aria-label="AI selections and mapped archaeology overlay"></canvas>`;
  const image = container.querySelector("img"), keyCanvas = container.querySelector(".key-layer"), canvas = container.querySelector(".marks-layer");
  const panel = {image,canvas,keyCanvas,item,run,colour}; state.canvases.push(panel);
  const ready = () => { paint(panel); container.classList.remove("is-loading"); };
  image.onload = ready;
  image.onerror = () => container.classList.remove("is-loading");
  if (image.complete && image.naturalWidth) ready(); else container.classList.add("is-loading");
  canvas.onpointermove = event => {
    const bounds = canvas.getBoundingClientRect(), size = image.naturalWidth;
    const margin = (size - item.px) / 2, step = item.px / 4;
    const x = (event.clientX - bounds.left) / bounds.width * size;
    const y = (event.clientY - bounds.top) / bounds.height * size;
    const col = Math.floor((x-margin)/step), row = Math.floor((y-margin)/step);
    state.hover = col >= 0 && col < 4 && row >= 0 && row < 4 ? `${String.fromCharCode(65+col)}${row+1}` : null;
    redrawMarks();
  };
  canvas.onpointerleave = () => { state.hover = null; redrawMarks(); };
}

async function compare(windowId, epoch) {
  const window = state.windows.find(w => w.window_id === windowId) || state.windows[0];
  if (!window) { app.innerHTML = '<p class="empty">No site areas are available in this round.</p>'; return; }
  const item = window.items.find(i => i.layer_id === state.layer) || window.items.find(i => i.layer_id === "apr_rgb") || window.items[0];
  state.layer = item.layer_id;
  const mapped = item.kind === "feature";
  const keyURL = `/api/items/${encodeURIComponent(item.item_id)}/key`;
  const [runs, key] = await Promise.all([
    api(`/api/runs?item_id=${encodeURIComponent(item.item_id)}`),
    mapped && state.showKey ? api(keyURL).catch(error => { notice(error.message); return null; }) : null,
  ]);
  if (epoch !== state.epoch) return;
  state.key = key;
  const areaNote = item.kind === "dev"
    ? " This is an unscored practice image used to check formatting."
    : item.kind === "background"
      ? " This background area lies away from the mapped features, so there is no outline to show. Squares marked here count as false alarms."
      : " The amber squares and red line show the feature as mapped by archaeologists; the button above turns them off and on.";
  app.innerHTML = `
    <div class="workspace">
      <aside class="sidebar">
        <div class="sidebar-inner">
          <h2>Site areas <span class="badge">${state.windows.length}</span></h2>
          <div class="window-list">${state.windows.map(w => {
            const active = w.window_id === window.window_id;
            return `<button class="window-button ${active ? "active" : ""}" data-window="${escape(w.window_id)}" aria-pressed="${active}">
              <span>${escape(windowLabel(w.window_id))}<small>${escape(kindLabel(w.kind))}</small></span>
              <span class="size">${w.size_m.toFixed(0)} m</span>
            </button>`;
          }).join("")}</div>
        </div>
      </aside>
      <section class="content">
        <div class="eyebrow">${escape(setLabel(state.set))} · ${escape(kindLabel(window.kind))}</div>
        <h1>Compare how each AI read this image</h1>
        <p class="subtitle">${escape(item.layer.label)} · ground area ${item.size_m.toFixed(0)} by ${item.size_m.toFixed(0)} metres</p>
        <p class="layer-note">${escape(layerSummary(item.layer))}</p>
        <details class="about-images" id="about-images"${state.aboutImages ? " open" : ""}>
          <summary>How these test images were made, and why they have a grid</summary>
          <dl>${aboutImages.map(([title, text]) => `<div><dt>${title}</dt><dd>${text}</dd></div>`).join("")}</dl>
          <p class="about-images-more">For a fuller walkthrough of how everyday AI assistants, visual matching models (ConvNeXt and DINOv3) and the brightness rule were tested, see <a href="#/report/9">Section 9 of the Report</a>.</p>
        </details>
        <div class="toolbar">
          <div class="layer-tabs" role="group" aria-label="Image layer">${window.items.map(i => {
            const selected = i.layer_id === item.layer_id;
            return `<button data-layer="${escape(i.layer_id)}" class="${selected ? "selected" : ""}" aria-pressed="${selected}">${escape(i.layer.label)}</button>`;
          }).join("")}</div>
          <div class="attempt-control">
            <span class="repeat-label" id="attempt-label">Attempt</span>
            <div class="attempt-tabs" role="group" aria-labelledby="attempt-label">${[1, 2, 3].map(n =>
              `<button type="button" data-repeat="${n}" aria-pressed="${n === state.repeat}" aria-label="Attempt ${n}">${n}</button>`
            ).join("")}</div>
          </div>
          ${mapped ? `<button type="button" id="reveal">${state.showKey ? "Hide mapped feature" : "Show mapped feature"}</button>` : ""}
        </div>
        <p class="hint">Move your pointer over any square to compare it across all tools. The thickest coloured outline marks each tool's first choice.${areaNote} The AI assistants read each image up to three times: switch Attempt to see their other readings.</p>
        <div class="legend" id="answer-legend"${state.key ? "" : " hidden"}><span>Squares the mapped feature covers</span><span>Feature outline mapped by archaeologists</span></div>
        <div class="panel-grid" id="panels"></div>
      </section>
    </div>`;
  document.querySelectorAll("[data-window]").forEach(button => button.onclick = () => { state.key=null; location.hash=`#/compare/${button.dataset.window}`; });
  document.querySelectorAll("[data-layer]").forEach(button => button.onclick = () => { state.layer=button.dataset.layer; render(); });
  const about = $("#about-images");
  about.addEventListener("toggle", () => { state.aboutImages = about.open; });
  about.querySelector("summary").addEventListener("click", event => {
    if (reducedMotion.matches || !about.animate) return;
    event.preventDefault();
    const body = [...about.children].filter(child => child.tagName !== "SUMMARY");
    if (!about.open) {
      about.open = true;
      body.forEach((child, index) => motionIn(child, {y: -4, duration: 280, delay: index * 40}));
    } else if (!about.dataset.closing) {
      about.dataset.closing = "true";
      Promise.all(body.map(child => motionOut(child, {y: -3, duration: 150}))).then(() => {
        about.open = false;
        delete about.dataset.closing;
        body.forEach(child => child.getAnimations().forEach(animation => animation.cancel()));
      });
    }
  });
  document.querySelectorAll("[data-repeat]").forEach(button => button.onclick = () => {
    const repeat = Number(button.dataset.repeat);
    if (repeat !== state.repeat) { state.repeat = repeat; render(); }
  });
  const reveal = $("#reveal");
  if (reveal) reveal.onclick = async () => {
    const epochAtClick = state.epoch;
    const show = !state.showKey;
    reveal.disabled = true;
    try {
      if (show && !state.key) {
        const key = await api(keyURL);
        if (epochAtClick === state.epoch) state.key = key;
      }
      state.showKey = show;
    } catch (error) {
      state.showKey = false;
      notice(error.message);
    }
    if (epochAtClick !== state.epoch) return;
    reveal.disabled = false;
    reveal.textContent = state.showKey ? "Hide mapped feature" : "Show mapped feature";
    const visible = Boolean(state.showKey && state.key);
    if (visible) redraw();
    document.querySelectorAll("#panels .image-stack").forEach(stack => stack.classList.toggle("key-off", !visible));
    toggleShown($("#answer-legend"), visible);
  };
  state.canvases=[];
  for (const reader of dataset().readers) {
    const run = selectedReader(reader, runs);
    const panel = document.createElement("article");
    panel.className = "reader-panel";
    const deterministic = ["brightness", "cnn_prototype"].includes(reader.route);
    const readingLabel = reader.route === "brightness" ? "This rule's output"
      : reader.route === "cnn_prototype" ? "This visual matching model's output"
      : `${reader.label.split(" · ")[0]}'s interpretation`;
    const excluded = run && (!run.valid || run.tool_used || run.error);
    const picks = (run?.cells || []).map(p =>
      `<li><strong>${escape(p.cell)}</strong> · ${escape(p.shape)}</li>`
    ).join("");
    const metrics = [];
    if (run) {
      if (mapped) {
        metrics.push(`<div><dt>Matched map</dt><dd>${percent(run.precision)}</dd></div>`);
        metrics.push(`<div><dt>Blind-guess chance</dt><dd>${percent(run.chance)}</dd></div>`);
      } else if (item.kind === "background") {
        const bgResult = excluded
          ? "Not scored (excluded)"
          : !run.cells?.length
            ? "No false alarm (left blank)"
            : run.cells.length === 1
              ? "False alarm (1 square marked)"
              : `False alarm (${run.cells.length} squares marked)`;
        metrics.push(`<div><dt>Result</dt><dd>${bgResult}</dd></div>`);
      }
      if (!deterministic) {
        metrics.push(`<div><dt>Stated confidence</dt><dd>${escape(run.confidence || "—")}</dd></div>`);
      }
    }
    panel.innerHTML = `
      <div class="panel-heading">
        <h2>${escape(reader.label)}</h2>
        <span class="badge">${deterministic ? "Same every run" : `Attempt ${state.repeat}`}</span>
      </div>
      <div class="image-stack"></div>
      <div class="panel-copy">
        ${run ? `
          ${excluded ? '<p class="warning">This reply was excluded from scoring because of an error, invalid format or disallowed tool call.</p>' : ""}
          ${metrics.length ? `<dl class="metric-line">${metrics.join("")}</dl>` : ""}
          ${picks ? `<ul class="picks" aria-label="Selected squares">${picks}</ul>` : '<p class="abstention">No squares marked (the tool chose to stay silent)</p>'}
          ${run.description ? `<figure class="reading">
            <figcaption>${escape(readingLabel)}</figcaption>
            <blockquote><p>${escape(run.description)}</p></blockquote>
          </figure>` : ""}
        ` : '<p class="muted">No saved reply for this image and attempt.</p>'}
      </div>`;
    $("#panels").append(panel);
    mountImage(panel.querySelector(".image-stack"), item, run, reader.colour);
  }
  const keyVisible = Boolean(state.showKey && state.key);
  document.querySelectorAll("#panels .image-stack").forEach(stack => stack.classList.toggle("key-off", !keyVisible));
  syncThumb($(".layer-tabs"), "layer", {animate: state.enter === "soft"});
  syncThumb($(".attempt-tabs"), "attempt", {animate: state.enter === "soft"});
}

const scoreViews = {
  beyond: {
    kind: "lift",
    best: "the highest score at the top",
    optional: true,
    title: "Main score",
    short: "above guessing by position",
    question: "After removing position habits, such as picking the centre.",
    guide: "0 means no better than guessing by position (blank replies also count as 0). Each horizontal line shows the likely range across the 10 features: if it crosses 0, there is no clear gain yet.",
    unit: "Main score (0 = no better than guessing by position)",
    value: row => row.beyond_zero?.value,
    interval: row => row.beyond_zero?.ci95,
  },
  L: {
    kind: "lift",
    best: "the highest score at the top",
    short: "above blind guessing (unadjusted)",
    value: row => row.L,
    interval: row => row.ci95,
    title: "Raw score",
    question: "Score above blind guessing before removing position habits.",
    guide: "Score on images where the tool marked at least one square, before subtracting position habits. 0 matches blind guessing, positive is better and negative is worse; favouring the middle four squares can inflate this raw score.",
    unit: "Raw score above blind guessing (0 = blind guessing)",
  },
  abstention_rate: {
    title: "Left blank",
    question: "How often did it leave a mapped feature image blank?",
    guide: "Share of feature images where the tool marked zero squares. A shorter bar means it answered on more features; a long bar means it stayed silent often (for example when a visual model had too few other examples to compare against).",
    unit: "Feature images left blank (%)",
    kind: "rate",
    best: "the fewest blank images at the top",
    short: "of feature images left blank",
    // How a blank attempt enters the main score, which is the adjusted score where a round has one.
    explain: mainLift => mainLift === "beyond"
      ? "Each blank reply counts as 0 in the main score, the same as guessing by position, so frequent blanks pull that score towards 0."
      : "The raw score counts only attempts where the tool marked squares, so blank replies do not enter that score.",
    value: row => row.abstention_rate,
  },
  false_alarm_rate: {
    title: "Background false alarms",
    question: "How often did it flag images outside mapped features?",
    guide: "Share of background images (at least 10 metres away from any mapped feature) where the tool still marked squares. A shorter bar is better; a long bar means it often flags ordinary grass, footpaths, tracks or fences.",
    unit: "Background images marked (%)",
    kind: "rate",
    best: "the fewest false alarms at the top",
    short: "of background images marked",
    explain: () => "Background images lie at least 10 metres from any mapped feature. Every attempt that marked a square there counts as a false alarm.",
    value: row => row.false_alarm_rate,
  },
};

const points = (value, digits = 1) => {
  if (!Number.isFinite(value)) return "—";
  const rounded = Number((value * 100).toFixed(digits));
  return `${rounded > 0 ? "+" : rounded < 0 ? "−" : ""}${Math.abs(rounded).toFixed(digits)}`;
};
const rangePoints = bounds => {
  const [low, high] = bounds || [];
  return Number.isFinite(low) && Number.isFinite(high) ? `[${points(low)}, ${points(high)}]` : "—";
};

function compareNumbers(a, b, descending) {
  if (!Number.isFinite(a)) return Number.isFinite(b) ? 1 : 0;
  if (!Number.isFinite(b)) return -1;
  return descending ? b - a : a - b;
}

function mountScoreExplorer(section, entries, labelFor, viewKeys) {
  if (!entries.length) {
    section.innerHTML = '<p class="empty">No results are available yet for this round.</p>';
    return;
  }
  let metric = viewKeys[0];
  const liftKeys = viewKeys.filter(key => scoreViews[key].kind === "lift");
  const mainLift = liftKeys[0];
  const primaryAssistants = entries
    .filter(([, row]) => Number.isFinite(scoreViews[mainLift].value(row))
      && !["brightness", "cnn_prototype"].includes(row.route)
      && (!row.n_expected || row.n_records >= row.n_expected))
    .sort(([, a], [, b]) => compareNumbers(scoreViews[mainLift].value(a), scoreViews[mainLift].value(b), true));
  let selected = primaryAssistants[0]
    || entries.find(([, row]) => Number.isFinite(scoreViews[mainLift].value(row)) && !["brightness", "cnn_prototype"].includes(row.route))
    || entries[0];
  const limitFor = view => {
    const bounds = entries.flatMap(([, row]) => [view.value(row), ...(view.interval(row) || [])]).filter(Number.isFinite);
    return Math.max(0.2, Math.ceil(Math.max(0, ...bounds.map(Math.abs)) * 5) / 5);
  };
  const controls = [...section.querySelectorAll("[data-score-view]")];
  const rows = section.querySelector(".score-rows");
  const detail = section.querySelector(".score-reader");

  // The card answers the question of the chart on show. A score chart's card leads with that score and its
  // uncertainty range. A rate chart's card leads with that rate and its count of attempts, and gives the
  // round's main score among the evidence below.
  function showReader() {
    const [id, row] = selected;
    const view = scoreViews[metric];
    const lift = view.kind === "lift";
    const scoreKey = lift ? metric : mainLift;
    const scoreView = scoreViews[scoreKey];
    const score = scoreView.value(row);
    const [low, high] = scoreView.interval(row) || [];
    const interval = Number.isFinite(low) && Number.isFinite(high);
    const isAdjusted = scoreKey === "beyond";
    const unit = Number.isFinite(score) ? '<span class="reader-lift-unit"> points</span>' : "";
    const range = interval ? `Likely range (95%): ${points(low)} to ${points(high)} points` : "Likely range unavailable";
    let interpretation = "Not enough usable replies to calculate a score yet.";
    if (interval) {
      if (low > 0) {
        interpretation = isAdjusted
          ? "Clear gain: even at the low end of its likely range, this tool beat guessing by position. Read this alongside blank images and false alarms below."
          : mainLift === "beyond"
            ? "Scored above blind guessing before removing position habits. Switch to Main score for the fairer position-adjusted result."
            : 'Scored above blind guessing before removing position habits. For the fairer position-adjusted result, open the Full scorecard in <a href="#/reference">Reference</a>.';
      } else if (high < 0) {
        interpretation = isAdjusted
          ? "Below guessing: it scored worse than guessing by position across these 10 features."
          : "Below blind guessing across these 10 features.";
      } else {
        interpretation = isAdjusted
          ? "No clear gain yet: with only 10 features tested, the likely range is wide enough to cross 0."
          : "Too uncertain to separate from blind guessing across these 10 features.";
      }
    }
    const attemptNote = (rate, total, verb) => Number.isFinite(rate) && total > 0
      ? `${verb} in ${Math.round(rate * total)} of ${total} attempts` : "No usable attempts";
    const counts = {
      abstention_rate: attemptNote(row.abstention_rate, row.n_feature_runs, "Left blank"),
      false_alarm_rate: attemptNote(row.false_alarm_rate, row.n_background_runs, "Marked squares"),
    };
    const coverageNote = row.n_features
      ? `Marked at least one square on ${row.n_features_with_lift} of ${row.n_features} features` : "";
    const partial = row.n_expected > 0 && row.n_records < row.n_expected
      ? `<p class="reader-partial">Partial run: ${row.n_valid} usable replies saved out of ${row.n_expected} planned, so attempt counts are lower than for complete runs.</p>`
      : "";
    const evidence = {
      score: `<div><dt>${scoreView.title}</dt><dd>${points(score)}${unit}<small>${range}</small></dd></div>`,
      answered: `<div><dt>Mapped features answered</dt><dd>${row.n_features ? `${row.n_features_with_lift} of ${row.n_features}` : "—"}${coverageNote ? `<small>${coverageNote}</small>` : ""}</dd></div>`,
      abstention_rate: `<div><dt>Feature images left blank</dt><dd>${percent(row.abstention_rate)}<small>${counts.abstention_rate}</small></dd></div>`,
      false_alarm_rate: `<div><dt>Background false alarms</dt><dd>${percent(row.false_alarm_rate)}<small>${counts.false_alarm_rate}</small></dd></div>`,
    };
    const shown = lift ? ["answered", "abstention_rate", "false_alarm_rate"]
      : ["score", "answered", ...["abstention_rate", "false_alarm_rate"].filter(key => key !== metric)];
    detail.innerHTML = `
      <div class="eyebrow">Selected tool or model</div>
      <h3>${labelFor(id)}</h3>
      <div class="reader-lift">
        <strong>${lift ? points(score) : percent(view.value(row))}</strong>${lift ? unit : ""}
        <span class="reader-lift-label">${view.short}</span>
      </div>
      <p class="reader-interval">${lift ? range : counts[metric]}</p>
      <p class="reader-interpretation">${lift ? interpretation : view.explain(mainLift)}</p>
      <dl class="reader-evidence">${shown.map(key => evidence[key]).join("")}</dl>${partial}`;
    [...detail.children].forEach(child => motionIn(child, {y: 3, duration: 240}));
    for (const button of rows.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.dataset.reader === id));
    }
  }

  function draw() {
    const view = scoreViews[metric];
    const lift = view.kind === "lift";
    const limit = lift ? limitFor(view) : 1;
    const chartEntries = [...entries].sort(([, a], [, b]) => compareNumbers(view.value(a), view.value(b), lift));
    const before = rows.children.length ? rememberRows(rows.children, node => node.dataset.reader) : null;
    const position = value => lift ? (value + limit) / (2 * limit) * 100 : value * 100;
    const ticks = lift ? [-limit, -limit / 2, 0, limit / 2, limit] : [0, .25, .5, .75, 1];
    section.querySelector("#score-chart-title").textContent = view.title;
    section.querySelector("#score-chart-guide").textContent = `${view.guide} Sorted with ${view.best}.`;
    section.querySelector(".score-axis-unit").textContent = view.unit;
    section.querySelector(".score-ticks").innerHTML = ticks.map(value =>
      `<span style="left:${position(value)}%">${lift ? points(value, 0) : `${value * 100}%`}</span>`
    ).join("");
    for (const button of controls) {
      button.setAttribute("aria-pressed", String(button.dataset.scoreView === metric));
    }
    rows.innerHTML = chartEntries.map(([id, row], index) => {
      const value = view.value(row);
      const [low, high] = (lift && view.interval(row)) || [];
      const interval = lift && Number.isFinite(low) && Number.isFinite(high);
      const label = Number.isFinite(value) && lift ? `${points(value)} pts` : percent(value);
      let marks = "";
      if (Number.isFinite(value)) {
        marks = lift
          ? `${interval ? `<span class="plot-interval" style="left:${position(low)}%;width:${position(high) - position(low)}%"></span>` : ""}
             <span class="plot-point" style="left:${position(value)}%"></span>`
          : `<span class="plot-bar" style="width:${position(value)}%"></span>`;
      }
      return `<button class="score-row${lift && value < 0 ? " score-row-below" : ""}" type="button" data-reader="${escape(id)}" aria-pressed="false" style="--i:${Math.min(index, 10)}">
        <span class="score-row-name">${labelFor(id)}</span>
        <span class="plot-track" aria-hidden="true">${lift ? '<span class="plot-zero"></span>' : ""}${marks}</span>
        <span class="score-row-value">${label}</span>
      </button>`;
    }).join("");
    slideRows(before, rows.children, node => node.dataset.reader);
    if (before) ["#score-chart-title", "#score-chart-guide", ".score-axis-unit", ".score-ticks"]
      .forEach(selector => motionIn(section.querySelector(selector), {y: 0, duration: 220}));
    [...rows.children].forEach((button, index) => {
      button.onclick = () => { selected = chartEntries[index]; showReader(); };
    });
    showReader();
  }

  for (const button of controls) {
    button.onclick = () => { metric = button.dataset.scoreView; draw(); };
  }
  draw();
}

const scoreColumns = [
  ["Tool or model", "Name of AI or baseline", "The everyday AI assistant, visual matching model or simple rule that read the images.",
    {value: (_, label) => label}],
  ["Main score", "↑ Higher is better (position-adjusted)", "Our main score after removing what a tool's chosen grid positions alone would earn on the other features, in percentage points (blank replies count as 0). 0 means no better than guessing by position, positive is better and negative is worse. The 95% likely range sits underneath.",
    {value: row => row.beyond_zero?.value, descending: true, optional: true}],
  ["Raw score", "↑ Higher is better (unadjusted)", "How much better the marked squares matched the archaeologists' map than blind guessing, in percentage points (0 = blind guessing). Does not subtract position habits such as favouring the centre. The count below shows how many of the 10 features were scored.",
    {value: row => row.L, descending: true}],
  ["Likely range (95%)", "↑ A higher range is better", "Range of plausible raw scores across the 10 mapped features (in percentage points). If the range includes 0, the raw score cannot be separated from blind guessing. Ranking uses the bottom of the range: the higher it sits above 0, the clearer the result.",
    {value: row => {
      const [low, high] = row.ci95 || [];
      return Number.isFinite(low) && Number.isFinite(high) ? low : null;
    }, descending: true}],
  ["Blind-guess check (p)", "↓ Smaller is less likely by blind guessing", "How often blind guessing would score this high. Because half of the mapped squares sit near the centre of the grid, a tool that favours centre squares can get a small number here without reading the image. Check Main score or the Full scorecard for adjusted results.",
    {value: row => row.p_value}],
  ["Left blank", "↓ Lower means fewer blank answers", "Share of valid feature images where the tool chose zero squares. Read this alongside scores and background false alarms.",
    {value: row => row.abstention_rate}],
  ["Background false alarms", "↓ Lower is better", "Share of valid background images where the tool marked at least one square. High values mean frequent false alarms on empty grass or modern traces.",
    {value: row => row.false_alarm_rate}],
  ["First choice", "↑ Higher is better", "How much better the tool's single top-ranked square matched the archaeologists' map than blind guessing, in percentage points. 0 means no better than blind guessing.",
    {value: row => row.top1_lift, descending: true}],
  ["Consistency", "↑ Higher means steadier repeats", "How closely a tool picked the same squares across three attempts on the same image, from 0 (no overlap) to 1 (identical). A dash means only one fixed run applies.",
    {value: row => row.stability, descending: true}],
  ["Shape match", "↑ Higher is better", "Among correctly chosen squares, how often the tool's described shape (such as a ring, curve or straight line) matched the mapped archaeological shape.",
    {value: row => row.shape_match, descending: true}],
  ["Completed", "Aim for full coverage", "Number of saved replies out of all planned replies for that tool. Check Excluded to see whether any saved replies had to be left out.",
    {value: row => row.n_expected > 0 ? row.n_records / row.n_expected : null, descending: true}],
  ["Excluded", "↓ Lower is better", "Saved replies left out of scoring because of an unreadable format, a disallowed tool call or a service error.",
    {value: row => row.excluded.total}],
];

function mountScoreTableSort(table, entries, readerLabel, columns) {
  const body = table.tBodies[0];
  const originalRows = [...body.rows];
  let activeButton;

  table.querySelectorAll("[data-score-sort]").forEach(button => {
    const header = button.closest("th");
    const {value, descending = false} = columns[header.cellIndex][3];
    button.onclick = () => {
      if (button === activeButton) return;
      activeButton?.closest("th").removeAttribute("aria-sort");
      activeButton = button;
      header.setAttribute("aria-sort", descending ? "descending" : "ascending");
      const before = rememberRows(body.rows, node => node.dataset.reader);
      const orderedRows = entries.map(([id, row], index) => ({node: originalRows[index], key: value(row, readerLabel(id))}));
      orderedRows.sort((a, b) => typeof a.key === "string" ? a.key.localeCompare(b.key, "en-GB") : compareNumbers(a.key, b.key, descending));
      body.append(...orderedRows.map(row => row.node));
      slideRows(before, body.rows, node => node.dataset.reader, 420);
    };
  });
}

function mountScoreColumnHelp(table, tooltip, columns) {
  const events = new AbortController();
  const {signal} = events;
  let activeCell;
  let closeTimer;

  let closing = false;
  function close() {
    clearTimeout(closeTimer);
    activeCell = null;
    if (tooltip.hidden || closing) return;
    closing = true;
    motionOut(tooltip, {y: 2, duration: 120}).then(() => {
      if (!closing) return;
      closing = false;
      tooltip.hidden = true;
      tooltip.getAnimations?.().forEach(animation => animation.cancel());
    });
  }

  function show(cell) {
    clearTimeout(closeTimer);
    if (activeCell === cell && !closing) return;
    activeCell = cell;
    const entering = tooltip.hidden || closing;
    closing = false;
    tooltip.getAnimations?.().forEach(animation => animation.cancel());
    const [label, direction, description] = columns[cell.cellIndex];
    tooltip.innerHTML = `<strong>${label}</strong><span>${direction}</span><p>${description}</p>`;
    tooltip.hidden = false;

    const anchor = cell.getBoundingClientRect();
    const {width, height} = tooltip.getBoundingClientRect();
    const inset = 8;
    const topEdge = Math.max(inset, $(".masthead").getBoundingClientRect().bottom + inset);
    const above = anchor.top - height - 4;
    const top = above >= topEdge ? above : anchor.bottom + 4;
    tooltip.style.top = `${Math.max(topEdge, Math.min(top, innerHeight - height - inset))}px`;
    tooltip.style.left = `${Math.max(inset, Math.min(anchor.left + (anchor.width - width) / 2, innerWidth - width - inset))}px`;
    if (entering) motionIn(tooltip, {y: 4, duration: 180});
  }

  function queueClose() {
    clearTimeout(closeTimer);
    closeTimer = setTimeout(() => {
      if (!tooltip.matches(":hover") && !activeCell?.matches(":hover")
          && !activeCell?.querySelector(":focus-visible")) close();
    }, 150);
  }

  table.addEventListener("pointerover", event => {
    const cell = event.target.closest("th, td");
    const helpButton = event.target.closest(".score-column-trigger");
    if (event.pointerType === "touch" || !cell) return;
    if (event.target.closest("[data-score-sort]")) { close(); return; }
    if (helpButton || (!cell.querySelector("[data-score-sort]") && !cell.contains(event.relatedTarget))) show(cell);
  }, {signal});
  table.addEventListener("pointerout", event => {
    if (event.pointerType !== "touch" && activeCell?.contains(event.target)
        && !activeCell.contains(event.relatedTarget)) queueClose();
  }, {signal});
  table.addEventListener("focusin", event => {
    if (event.target.matches("[data-score-sort]")) close();
    if (event.target.matches(".score-column-trigger:focus-visible")) show(event.target.closest("th"));
  }, {signal});
  table.addEventListener("focusout", queueClose, {signal});
  table.addEventListener("click", event => {
    const cell = event.target.closest(".score-column-trigger")?.closest("th");
    if (cell) show(cell);
  }, {signal});
  tooltip.addEventListener("pointerenter", () => clearTimeout(closeTimer), {signal});
  tooltip.addEventListener("pointerleave", queueClose, {signal});
  window.addEventListener("keydown", event => { if (event.key === "Escape") close(); }, {signal});
  window.addEventListener("pointerdown", event => {
    if (!activeCell?.contains(event.target) && !tooltip.contains(event.target)) close();
  }, {signal});
  window.addEventListener("scroll", close, {signal, capture: true, passive: true});
  window.addEventListener("resize", close, {signal, passive: true});
  return () => { close(); events.abort(); };
}

function roundGuide() {
  const ids = state.sets.map(s => s.id).filter(id => rounds[id]);
  if (ids.length < 2) return "";
  const main = ids.findLast(id => rounds[id].tag);
  const viewing = rounds[state.set];
  const lead = state.set === main
    ? `You are viewing ${viewing.tab}, the main results for the project; the earlier rounds show how the test developed.`
    : `You are viewing ${escape(viewing?.tab || state.set)}. ${main ? `For the main results, <button type="button" class="link-button" data-set="${main}">open ${rounds[main].tab}</button>.` : ""}`;
  return `
    <section class="round-guide" aria-labelledby="round-guide-title">
      <h2 id="round-guide-title">What each test round added</h2>
      <p class="round-guide-lead">${lead} A tool's score can change between rounds because the images or settings changed, so compare tools within one round.</p>
      <ol class="round-list">${ids.map(id => {
        const round = rounds[id];
        const current = id === state.set;
        return `
        <li${current ? ' class="current" aria-current="true"' : ""}>
          <div class="round-name">
            <strong>${round.tab}</strong>
            <span>${round.title}</span>
            ${current ? '<span class="badge">Viewing</span>' : ""}
          </div>
          <dl>
            <div><dt>What it added</dt><dd>${round.added}</dd></div>
            <div><dt>Why</dt><dd>${round.why}</dd></div>
            <div><dt>What we gained</dt><dd>${round.gained}</dd></div>
          </dl>
        </li>`;
      }).join("")}</ol>
    </section>`;
}

function roundFindings() {
  const round = rounds[state.set];
  if (!round) return "";
  const main = state.sets.map(s => s.id).filter(id => rounds[id]).findLast(id => rounds[id].tag);
  if (round.findings) {
    const further = round.further ? `<a href="${resultURL(round.further)}">technical checks</a>` : "technical checks";
    return `
    <section class="findings" aria-labelledby="findings-title">
      <h2 id="findings-title">What we found</h2>
      <p class="findings-key">${findingsKey}</p>
      <ol class="finding-list">${round.findings.map(([claim, evidence]) => `
        <li><p class="finding-claim">${claim}</p><p class="finding-evidence">${evidence.replace("{further}", further)}</p></li>`).join("")}</ol>
      ${round.meaning ? `<p class="finding-meaning"><strong>What this means:</strong> ${round.meaning}</p>` : ""}
    </section>`;
  }
  return `
    <section class="findings" aria-labelledby="findings-title">
      <h2 id="findings-title">What this round showed</h2>
      <p class="findings-summary">${round.gained}</p>
      ${main && main !== state.set ? `<p class="findings-pointer">This earlier round is kept as background. For the main results, <button type="button" class="link-button" data-set="${main}">open ${rounds[main].tab}</button>.</p>` : ""}
    </section>`;
}

async function switchRound(id) {
  if (!id || id === state.set || !state.sets.some(s => s.id === id)) return;
  state.set = id;
  syncRoundTabs();
  if (!localSnapshot) sessionStorage.setItem("readbench-set", state.set);
  try {
    state.windows = await api("/api/windows");
  } catch (error) {
    notice(error.message);
    return;
  }
  state.layer = null;
  state.repeat = 1;
  render();
}

function syncRoundTabs() {
  document.querySelectorAll("#round-tabs [data-set]").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.set === state.set));
  });
  syncThumb($("#round-tabs"), "round");
}

function matrixSectionHTML(card, entries, labelFor) {
  return `
    <section aria-labelledby="features-and-layers">
      <h2 id="features-and-layers">Results by archaeological feature and image layer</h2>
      <p class="subtitle matrix-intro">Each grid shows one tool or model. Rows are the 10 mapped Whitehawk features and columns are different drone or report image layers. Values show raw scores (before removing position habits) averaged over replies that marked at least one square.</p>
      <dl class="matrix-guide">
        <div>
          <dt>Blue versus amber</dt>
          <dd>Blue means the tool beat blind guessing on that feature and layer; amber means it scored worse than blind guessing. In these charts, +0.10 equals +10 percentage points.</dd>
        </div>
        <div>
          <dt>Grey and dashed boxes</dt>
          <dd>Abstained means the tool chose zero squares on every valid attempt. No valid runs means no usable reply was saved. No image means that feature did not have a test image on that layer.</dd>
        </div>
        <div>
          <dt>Survey visibility notes</dt>
          <dd>Small labels record whether ASE Report 2024128 says the feature is visible on that layer. An asterisk flags nearby distractions listed in the downloadable notes (CSV), such as paths, tracks or fences.</dd>
        </div>
      </dl>
      <div class="matrix-grid">${entries.map(([id]) => {
        const label = labelFor(id);
        const key = encodeURIComponent(id);
        const chart = resultURL(`figures/matrix_${key}.png?v=2`);
        const figureChart = resultURL(`figures/matrix_${key}_figure.png?v=2`);
        return `<figure>
          <figcaption>${label}</figcaption>
          <img src="${chart}" alt="Feature and layer accuracy chart for ${label}. Full scores and survey notes are available in the CSV.">
          ${card.has_figure_layers ? `<img src="${figureChart}" alt="Report figure accuracy chart for ${label}.">` : ""}
          <div class="matrix-links">
            <a href="${chart}" aria-label="${label} survey chart PNG">Survey chart (PNG)</a>
            ${card.has_figure_layers ? `<a href="${figureChart}" aria-label="${label} report figure chart PNG">Report figures chart (PNG)</a>` : ""}
            <a href="${resultURL(`matrix_${key}.csv`)}" aria-label="${label} scores and survey notes CSV">Scores and notes (CSV)</a>
          </div>
        </figure>`;
      }).join("")}</div>
    </section>`;
}

function scoreTableHTML(entries, labelFor, columns, hasMainScore) {
  return `
      <div class="score-data-heading">
        <h2 id="detailed-scores">Full numbers and downloads</h2>
        <div class="downloads">
          <a href="${resultURL("scorecard.md")}">Full scorecard</a>
          <a href="${resultURL("runs_scored.csv")}">Every scored reply (CSV)</a>
          <a href="${resultURL("figures/lift_by_reader.png")}">Raw score chart (PNG)</a>
          <a href="${resultURL("methods.md")}">Methods and limits</a>
          ${rounds[state.set]?.further ? `<a href="${resultURL(rounds[state.set].further)}">Technical checks</a>` : ""}
        </div>
      </div>
      <p class="hint score-table-hint">Scores are shown in percentage points (0 = no better than guessing; downloaded files keep raw decimals). Select any column heading to rank the tools from best to worst, or ? for an explanation.</p>
      <div class="table-wrap">
        <table class="detailed-score-table" aria-labelledby="detailed-scores">
          <thead><tr>${columns.map(([label, direction, description], index) => `
            <th scope="col">
              <div class="score-column-controls">
                <button type="button" class="score-column-sort" data-score-sort aria-describedby="score-column-${index}">
                  ${label}<span class="score-column-order" aria-hidden="true">↓</span>
                </button>
                <button type="button" class="score-column-trigger" aria-label="About ${label}" aria-describedby="score-column-${index}">
                  <span aria-hidden="true">?</span>
                </button>
              </div>
              <span id="score-column-${index}" hidden>${direction}. ${description}</span>
            </th>`).join("")}</tr></thead>
          <tbody>${entries.map(([id, r]) => `
            <tr data-reader="${escape(id)}">
              <th scope="row"><span class="reader-name" style="--reader:${escape(r.colour)}">${labelFor(id)}</span></th>
              ${hasMainScore ? `<td>${points(r.beyond_zero?.value)}<small class="score-coverage">${rangePoints(r.beyond_zero?.ci95)}</small></td>` : ""}
              <td>${points(r.L)}<small class="score-coverage">${r.n_features_with_lift}/${r.n_features} features</small></td>
              <td>${rangePoints(r.ci95)}</td>
              <td>${escape(probability(r.p_value))}</td>
              <td>${percent(r.abstention_rate)}</td><td>${percent(r.false_alarm_rate)}</td>
              <td>${points(r.top1_lift)}</td><td>${number(r.stability)}</td><td>${percent(r.shape_match)}</td>
              <td>${r.n_records}/${r.n_expected}</td><td>${r.excluded.total}</td>
            </tr>`).join("")}</tbody>
        </table>
      </div>
      <div class="score-column-tooltip" role="tooltip" hidden></div>
`;
}

async function scores(epoch) {
  let card;
  try { card=await api("/api/scorecard"); } catch (error) { app.innerHTML=`<div class="page"><h1>Results summary</h1><p class="empty">${escape(error.message)}</p></div>`; return; }
  if (epoch!==state.epoch) return;
  const entries = Object.entries(card.readers);
  const viewKeys = Object.keys(scoreViews).filter(key => !scoreViews[key].optional
    || entries.some(([, row]) => Number.isFinite(scoreViews[key].value(row))));
  const readerLabel = id => dataset().readers.find(reader => reader.id === id)?.label || id;
  const labelFor = id => escape(readerLabel(id));

  app.innerHTML = `
    <section class="page">
      <div class="eyebrow">${escape(setLabel(state.set))} · compared with archaeologists' map</div>
      <h1>How the AI tools performed</h1>
      <p class="subtitle">Compare how well each everyday AI assistant, visual matching model or brightness rule scored on mapped features, how often it left feature images blank, and how often it raised false alarms on background areas.</p>
      ${roundFindings()}
      <p class="method-note">${viewKeys[0] === "beyond"
        ? "<strong>How to read these charts:</strong> start with <strong>Main score</strong>. Simply picking the middle four squares earns +18.8 points on the raw score without looking at the image; our main score removes that position shortcut. Always read it alongside how often a tool left feature images blank and how often it flagged background areas."
        : "<strong>How to read these charts:</strong> always read the raw score alongside background false alarms. Simply picking the middle four squares earns +18.8 points above blind guessing without looking at the image. For position-adjusted scores, open the Full scorecard in <a href=\"#/reference\">Reference</a>."}</p>
      <section class="score-explorer" aria-label="Explore reader results">
        <div class="score-views" data-count="${viewKeys.length}" role="group" aria-label="Metric to display">
          ${viewKeys.map(key => [key, scoreViews[key]]).map(([key, view]) => `
            <button type="button" data-score-view="${key}" aria-pressed="false">
              <strong>${view.title}</strong><span>${view.question}</span>
            </button>`).join("")}
        </div>
        <div class="score-figure">
          <section class="score-plot" aria-labelledby="score-chart-title" aria-describedby="score-chart-guide">
            <h2 id="score-chart-title"></h2>
            <p id="score-chart-guide"></p>
            <p class="score-axis-unit"></p>
            <div class="score-axis" aria-hidden="true"><span></span><div class="score-ticks"></div></div>
            <div class="score-rows" role="group" aria-label="Select a tool or model"></div>
            <p class="hint score-interaction">Click any row to see its plain-English breakdown on the right.</p>
          </section>
          <aside class="score-reader" aria-label="Selected tool details" aria-live="polite"></aside>
        </div>
      </section>

      <p class="hint reference-pointer">Read the full findings and future survey checklists in <a href="#/report">Report</a>, inspect individual image readings in <a href="#/compare">Compare readings</a>, or view the full tables in <a href="#/reference">Reference</a>.</p>

      ${roundGuide()}
    </section>`;
  app.querySelectorAll(".round-guide [data-set], .findings [data-set]").forEach(button => { button.onclick = () => switchRound(button.dataset.set); });
  mountScoreExplorer(app.querySelector(".score-explorer"), entries, labelFor, viewKeys);
}

const sectionNumber = /^(\d+)\.\s+/;
const splitSection = title => {
  const match = sectionNumber.exec(title);
  return match ? [match[1], title.slice(match[0].length)] : ["", title];
};

// Gives the rendered Markdown its reading layout: a dated byline paragraph becomes the header's
// meta line, the opening paragraph becomes the lead, section numbers and figure labels get their
// own hooks, and numbers written as inline code read as figures in the running text.
function shapeDocument(article) {
  let meta = [];
  const first = article.firstElementChild;
  if (first?.tagName === "P" && /^\d{1,2}\s+[A-Z][a-z]+\s+\d{4}\b/.test(first.textContent.trim())) {
    meta = first.innerHTML.split(/<br\s*\/?>/i).map(part => part.trim()).filter(Boolean);
    first.remove();
  }
  if (article.firstElementChild?.tagName === "P") article.firstElementChild.classList.add("doc-lead");
  article.querySelectorAll("h2").forEach(heading => {
    heading.tabIndex = -1;
    const text = heading.firstChild;
    const match = text?.nodeType === Node.TEXT_NODE && sectionNumber.exec(text.textContent);
    if (!match) return;
    text.textContent = text.textContent.slice(match[0].length);
    const number = document.createElement("span");
    number.className = "doc-section-number";
    number.textContent = match[1];
    heading.prepend(number, " ");
  });
  article.querySelectorAll(".doc-figure").forEach(figure => {
    const image = figure.querySelector(":scope > img");
    if (image) {
      const frame = document.createElement("div");
      frame.className = "doc-figure-frame";
      image.replaceWith(frame);
      frame.append(image);
    }
    const caption = figure.querySelector("figcaption");
    const text = caption?.firstChild;
    const match = text?.nodeType === Node.TEXT_NODE && /^Figure\s+\d+\.\s*/.exec(text.textContent);
    if (!match) return;
    text.textContent = text.textContent.slice(match[0].length);
    const label = document.createElement("span");
    label.className = "doc-figure-label";
    label.textContent = match[0].trim();
    caption.prepend(label, " ");
  });
  article.querySelectorAll("code:not(.doc-source-path)").forEach(code => {
    if (/^[+\-−]?\d[\d,]*(?:\.\d+)?%?$/.test(code.textContent.trim())) code.classList.add("doc-number");
  });
  return meta;
}

// The height in the window at which a document section counts as the one being read. Closing sections
// can be too short for their headings to reach the usual line, so over the last stretch of the page the
// line slides down to the bottom of the window and they become current in turn.
function readingLine() {
  const header = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--header-height")) || 0;
  const base = header + Math.min(innerHeight * 0.3, 180);
  const scrollable = document.documentElement.scrollHeight - innerHeight;
  const stretch = Math.min(innerHeight * 0.5, scrollable);
  const left = Math.max(scrollable - scrollY, 0);
  return left < stretch ? base + (innerHeight - base) * (1 - left / stretch) : base;
}

// The contents list follows the reader: the entry for the section in view is highlighted and a
// marker slides beside it. Returns a function that removes the window listeners.
function mountDocToc(nav) {
  const links = [...nav.querySelectorAll("[data-scroll-to]")];
  const sections = links.map(link => document.getElementById(link.dataset.scrollTo));
  if (!links.length || sections.some(section => !section)) return null;
  const marker = nav.querySelector(".doc-toc-marker");
  const events = new AbortController();
  const {signal} = events;
  let active = -1, frame = 0, chosen = -1, landedAt = null, settle = 0;

  const place = animate => {
    const link = links[active];
    if (!marker || !link) return;
    marker.classList.toggle("is-still", !animate);
    marker.style.transform = `translateY(${link.offsetTop}px) scaleY(${link.offsetHeight / 100})`;
    marker.style.opacity = "1";
  };
  const keepInView = link => {
    if (nav.scrollHeight <= nav.clientHeight + 1) return;
    const top = link.getBoundingClientRect().top - nav.getBoundingClientRect().top + nav.scrollTop;
    const room = 24;
    if (top < nav.scrollTop + room) nav.scrollTo({top: Math.max(0, top - room)});
    else if (top + link.offsetHeight > nav.scrollTop + nav.clientHeight - room) nav.scrollTo({top: top + link.offsetHeight - nav.clientHeight + room});
  };
  const show = index => {
    if (index === active) return;
    const animate = active >= 0 && !reducedMotion.matches;
    links[active]?.removeAttribute("aria-current");
    active = index;
    links[active].setAttribute("aria-current", "location");
    place(animate);
    keepInView(links[active]);
  };
  const read = () => {
    frame = 0;
    // An entry the reader clicked stays current until they scroll on from where the jump landed,
    // even when the page ends before its heading can reach the top of the window.
    if (chosen >= 0) {
      if (landedAt === null || Math.abs(scrollY - landedAt) < 2) return;
      chosen = -1;
    }
    const line = readingLine();
    let index = 0;
    sections.forEach((section, i) => { if (section.getBoundingClientRect().top <= line) index = i; });
    show(index);
  };
  const queue = () => { if (!frame) frame = requestAnimationFrame(read); };
  // The jump has landed when the page stops scrolling, or after 1.2 s if it never moved.
  const land = () => {
    clearTimeout(settle);
    if (chosen >= 0 && landedAt === null) landedAt = scrollY;
  };
  links.forEach((link, index) => link.addEventListener("click", () => {
    chosen = index;
    landedAt = null;
    clearTimeout(settle);
    settle = setTimeout(land, 1200);
    show(index);
    sections[index].scrollIntoView({behavior: reducedMotion.matches ? "auto" : "smooth", block: "start"});
    sections[index].focus({preventScroll: true});
  }, {signal}));
  addEventListener("scroll", queue, {passive: true, signal});
  addEventListener("scrollend", () => { land(); queue(); }, {signal});
  addEventListener("resize", () => { place(false); queue(); }, {passive: true, signal});
  // Wait a frame so the view switch has reset the scroll position before the first reading.
  queue();
  return () => { events.abort(); cancelAnimationFrame(frame); clearTimeout(settle); };
}

async function documentView(docId, epoch, targetSection = "") {
  let doc;
  try {
    doc = await api(`/api/documents/${encodeURIComponent(docId)}`);
  } catch (error) {
    const label = docId === "progress" ? "Project progress" : "Full report";
    app.innerHTML = `<section class="page doc-page"><h1>${label}</h1><p class="empty">${escape(error.message)}</p></section>`;
    return;
  }
  if (epoch !== state.epoch) return;
  const showToc = Array.isArray(doc.toc) && doc.toc.length > 2;
  const tocHTML = showToc
    ? `<nav class="doc-toc" aria-labelledby="doc-toc-title">
        <p class="doc-toc-title" id="doc-toc-title">Contents</p>
        <div class="doc-toc-track">
          <span class="doc-toc-marker" aria-hidden="true"></span>
          <ol>${doc.toc.map(item => {
            const [number, text] = splitSection(item.title);
            return `<li><button type="button" class="doc-toc-link" data-scroll-to="${escape(item.id)}">${number ? `<span class="doc-toc-number">${escape(number)}</span> ` : ""}<span class="doc-toc-text">${escape(text)}</span></button></li>`;
          }).join("")}</ol>
        </div>
      </nav>`
    : "";
  const footerHTML = docId === "report"
    ? `<div class="doc-footer-actions">
        <span class="hint">Browse interactive scores in <a href="#/scores">Results summary</a> or per-image selections in <a href="#/compare">Compare readings</a>.</span>
        <button type="button" class="doc-back-top">Back to top</button>
      </div>`
    : "";
  app.innerHTML = `
    <section class="page doc-page doc-page-${escape(docId)}">
      <div class="doc-layout">
        <header class="doc-header">
          <div class="eyebrow">${escape(doc.eyebrow)}</div>
          <h1>${escape(doc.title)}</h1>
        </header>
        ${tocHTML}
        <article class="doc-article">${doc.html}</article>
        ${footerHTML}
      </div>
    </section>`;
  const meta = shapeDocument(app.querySelector(".doc-article"));
  if (meta.length) {
    app.querySelector(".doc-header").insertAdjacentHTML("beforeend", `<p class="doc-meta">${meta.map(part => `<span>${part}</span>`).join("")}</p>`);
  }
  if (showToc) disposeDocToc = mountDocToc(app.querySelector(".doc-toc"));
  const backTop = app.querySelector(".doc-back-top");
  if (backTop) {
    backTop.onclick = () => window.scrollTo({top: 0, behavior: reducedMotion.matches ? "auto" : "smooth"});
  }
  app.querySelectorAll(".doc-figure img").forEach(image => {
    if (image.complete) return;
    image.classList.add("is-loading");
    const done = () => image.classList.remove("is-loading");
    image.addEventListener("load", done, {once: true});
    image.addEventListener("error", done, {once: true});
  });
  if (targetSection && arrival.get("section") === null) {
    jumpToDocSection(targetSection, epoch);
  }
}

async function reference(epoch) {
  let card;
  try { card = await api("/api/scorecard"); } catch (error) { app.innerHTML = `<div class="page"><h1>Detailed results</h1><p class="empty">${escape(error.message)}</p></div>`; return; }
  if (epoch !== state.epoch) return;
  const entries = Object.entries(card.readers);
  const hasMainScore = entries.some(([, row]) => Number.isFinite(row.beyond_zero?.value));
  const columns = hasMainScore ? scoreColumns : scoreColumns.filter(col => !col[3].optional);
  const readerLabel = id => dataset().readers.find(reader => reader.id === id)?.label || id;
  const labelFor = id => escape(readerLabel(id));
  app.innerHTML = `
    <section class="page">
      <div class="eyebrow">${escape(setLabel(state.set))} · reference</div>
      <h1>Detailed results</h1>
      <p class="subtitle">The full score table for every tool, results for each feature and image layer, and the files they come from.</p>
      ${scoreTableHTML(entries, labelFor, columns, hasMainScore)}
      ${matrixSectionHTML(card, entries, labelFor)}
    </section>`;
  const table = $(".detailed-score-table");
  mountScoreTableSort(table, entries, readerLabel, columns);
  disposeScoreHelp = mountScoreColumnHelp(table, $(".score-column-tooltip"), columns);
  app.querySelectorAll(".matrix-grid img").forEach(image => {
    if (image.complete) return;
    image.classList.add("is-loading");
    const done = () => image.classList.remove("is-loading");
    image.addEventListener("load", done, {once: true});
    image.addEventListener("error", done, {once: true});
  });
}

async function coding(epoch) {
  const queued=await api("/api/coding/next"); if(epoch!==state.epoch) return;
  if(queued.done) { app.innerHTML=`<section class="page"><div class="done"><div class="eyebrow">Review descriptions</div><h2>${queued.total ? "All available descriptions have been reviewed" : "No descriptions are ready to review yet"}</h2><p class="muted">${queued.coded} of ${queued.total} complete.</p><p class="hint">${queued.coding_source?.ai || 0} AI-reviewed · ${queued.coding_source?.human || 0} human-reviewed.</p><a href="#/scores">Back to results summary</a></div></section>`; return; }
  const item=queued.item;
  app.innerHTML=`<section class="page"><div class="eyebrow">Blind description review · ${queued.coded} / ${queued.total} complete</div><h1>Check the image and AI description</h1><p class="subtitle">The model name is hidden. Tick any statement below that applies to this reply.</p><div class="coding-layout"><div><div class="coding-image"><div class="image-stack" id="coding-image"></div></div><div class="toolbar"><button id="coding-reveal" type="button">Show mapped feature</button><span class="hint">Blue outlines show the squares selected by the AI.</span></div></div><form class="coding-form" id="coding-form"><p class="quote">${escape(queued.description)}</p><label class="code-option"><input type="checkbox" name="specific_false"><strong>Invented shape</strong><small>The description claims a clear pattern inside the marked squares that cannot actually be seen in the image.</small></label><label class="code-option"><input type="checkbox" name="generic"><strong>Vague filler</strong><small>The description could fit almost any field photograph, with no useful detail about shape, position or size.</small></label><label class="code-option"><input type="checkbox" name="modern_confusion"><strong>Modern-object confusion</strong><small>A visible modern path, vehicle track, fence, drain, building or shadow is treated as possible archaeology.</small></label><label class="form-field" for="coder">Your name</label><input id="coder" name="coder" type="text" required maxlength="80" autocomplete="name"><label class="form-field" for="note">Note (optional)</label><textarea id="note" name="note" maxlength="2000"></textarea><div class="form-actions"><button class="primary" type="submit">Save and next</button><small>Unticked means no</small></div></form></div></section>`;
  state.canvases=[]; mountImage($("#coding-image"),item,{cells:queued.cells},"#2563eb");
  $("#coding-image").classList.add("key-off");
  $("#coder").value=state.coder;
  $("#coding-reveal").onclick=async event=>{
    const stack=$("#coding-image"), show=stack.classList.contains("key-off"), epochAtClick=state.epoch;
    try {
      if(show && !state.key) { const key=await api(`/api/items/${item.item_id}/key`); if(epochAtClick!==state.epoch) return; state.key=key; }
      if(show) redraw();
      stack.classList.toggle("key-off", !show);
      event.target.textContent=show ? "Hide mapped feature" : "Show mapped feature";
    } catch(error){notice(error.message);}
  };
  $("#coding-form").onsubmit=async event=>{
    event.preventDefault(); const form=event.currentTarget, button=form.querySelector("button[type=submit]");
    const body={token:queued.token,coder:form.elements.coder.value.trim(),note:form.elements.note.value};
    for(const field of ["specific_false","generic","modern_confusion"]) body[field]=Number(form.elements[field].checked);
    state.coder=body.coder; button.disabled=true;
    try { await api("/api/coding",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}); notice(); render(); }
    catch(error){notice(error.message);button.disabled=false;}
  };
}

let lastScene = null;
function playEnter(kind) {
  if (kind === "page") {
    motionIn(app.firstElementChild, {y: 8, duration: 420});
    if (!reducedMotion.matches) app.querySelectorAll(".finding-list > li").forEach((item, index) =>
      motionIn(item, {y: 8, duration: 460, delay: 90 + Math.min(index, 6) * 50}));
  } else if (kind === "area") motionIn($(".content"), {y: 6, duration: 360});
  else if ($("#panels")) motionIn($("#panels"), {y: 0, duration: 200});
  else motionIn(app.firstElementChild, {y: 6, duration: 360});
}

async function render() {
  disposeScoreHelp?.();
  disposeScoreHelp = null;
  disposeDocToc?.();
  disposeDocToc = null;
  const epoch=++state.epoch; state.canvases=[]; state.hover=null; state.key=null; notice();
  const parts=location.hash.replace(/^#\/?/,"").split("/"); const view=parts[0] || "progress";
  const targetSection = (view === "progress" || view === "report") ? parts[1] || "" : "";
  const scene = {view, set: state.set, area: view === "compare" ? parts[1] || "" : targetSection};
  const enter = !lastScene || lastScene.view !== scene.view || lastScene.set !== scene.set ? "page"
    : lastScene.area !== scene.area ? "area" : "soft";
  const sidebar = enter !== "page" && view === "compare"
    ? {top: $(".sidebar-inner")?.scrollTop || 0, left: $(".window-list")?.scrollLeft || 0} : null;
  const previousView = lastScene?.view;
  lastScene = scene;
  state.enter = enter;
  const roundScoped = !["progress", "report"].includes(view);
  const roundTabs = $("#round-tabs");
  if (roundTabs) {
    roundTabs.hidden = !roundScoped;
    if (roundScoped) syncThumb(roundTabs, "rounds", {animate: false});
  }
  document.querySelectorAll("[data-view]").forEach(link => {
    const active = link.dataset.view === view;
    link.classList.toggle("active", active);
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  syncThumb($(".masthead nav"), "nav");
  try {
    if(view==="progress") await documentView("progress",epoch,targetSection);
    else if(view==="report") await documentView("report",epoch,targetSection);
    else if(view==="scores") await scores(epoch);
    else if(view==="reference") await reference(epoch);
    else if(view==="coding" && !localSnapshot) await coding(epoch);
    else await compare(parts[1],epoch);
    if (epoch !== state.epoch) return;
    if (!targetSection && previousView && (previousView !== view || view === "report" || view === "progress")) window.scrollTo(0, 0);
    if (sidebar) {
      const list = $(".sidebar-inner"), strip = $(".window-list");
      if (list) list.scrollTop = sidebar.top;
      if (strip) strip.scrollLeft = sidebar.left;
    }
    playEnter(enter);
  } catch(error) { if(epoch===state.epoch){notice(error.message);app.innerHTML='<p class="empty">This view could not be loaded.</p>';} }
}

// The bilingual offline copy changes language within the same page, so the browser keeps the reader's zoom.
// Its assets/language.js stops this copy of the page script and starts the other language's copy, handing
// over the reader's place: the round, image layer, attempt, open notes on the test images, mapped-feature
// overlay, and the document section being read or the scroll height of the other views. The language link
// carries the same place in its address, for a reader who opens it in a new tab.
const languages = window.readingBenchLanguages;
const arrival = new URLSearchParams(languages?.place ?? location.search);
const placeKeys = ["round", "layer", "attempt", "about", "key", "section", "y"];

function placeQuery() {
  const place = new URLSearchParams({round: state.set});
  if (state.layer) place.set("layer", state.layer);
  if (state.repeat !== 1) place.set("attempt", state.repeat);
  if (state.aboutImages) place.set("about", "1");
  if (!state.showKey) place.set("key", "0");
  const headings = [...app.querySelectorAll(".doc-article h2")];
  if (headings.length) {
    const line = readingLine();
    const section = scrollY > 0 ? headings.findLastIndex(heading => heading.getBoundingClientRect().top <= line) : -1;
    if (section >= 0) place.set("section", section);
  } else if (scrollY > 0) place.set("y", Math.round(scrollY));
  return place;
}

function mountLanguageSwitch(link) {
  const lang = new URL(link.href).searchParams.get("lang");
  const update = () => link.setAttribute("href", `?lang=${lang}&${placeQuery()}${location.hash}`);
  for (const type of ["pointerdown", "focus"]) link.addEventListener(type, update);
  link.addEventListener("click", event => {
    update();
    // A plain click changes language in place; a click meant for a new tab or window follows the link.
    if (!languages || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    languages.switchTo(lang, placeQuery().toString());
  });
}

// Stops this copy of the page script before the bilingual offline copy starts the other language's copy:
// it removes the listeners on the window, and renders still under way find their view out of date.
let running = null;
function stop() {
  running?.abort();
  state.epoch++;
  disposeScoreHelp?.();
  disposeScoreHelp = null;
  disposeDocToc?.();
  disposeDocToc = null;
  thumbObserver?.disconnect();
}

async function waitForDocImages() {
  const pending = [...app.querySelectorAll("img")].filter(image => !image.complete);
  if (!pending.length) return;
  await Promise.race([
    Promise.all(pending.map(image => new Promise(done => {
      image.addEventListener("load", done, {once: true});
      image.addEventListener("error", done, {once: true});
    }))),
    new Promise(done => setTimeout(done, 2000)),
  ]);
}

async function jumpToDocSection(targetSection, epoch) {
  await waitForDocImages();
  if (epoch !== state.epoch || running?.signal.aborted) return;
  const headings = [...app.querySelectorAll(".doc-article h2")];
  const index = /^\d+$/.test(targetSection) ? Number(targetSection) - 1 : -1;
  const heading = headings[index] || headings.find(h => h.id === targetSection);
  if (!heading) return;
  heading.scrollIntoView({block: "start"});
  heading.focus({preventScroll: true});
  dispatchEvent(new Event("scroll"));
}

// Returns the reader to the section or height they left in the other language, once the images on the
// page have their size, unless they have started scrolling meanwhile or the page has changed language.
async function restorePlace() {
  const section = arrival.get("section"), y = Number(arrival.get("y"));
  arrival.delete("section");
  arrival.delete("y");
  if (section === null && !(y > 0)) return;
  await waitForDocImages();
  if (running.signal.aborted || scrollY > 0) return;
  const heading = section === null ? null : app.querySelectorAll(".doc-article h2")[Number(section)];
  if (heading) heading.scrollIntoView({block: "start"});
  else if (y > 0) window.scrollTo(0, y);
}

async function start() {
  running = new AbortController();
  if (languages) languages.stop = stop;
  try {
    if (localSnapshot) $('[data-view="coding"]').remove();
    state.sets=await api("/api/sets");
    if(!state.sets.length){app.innerHTML='<p class="empty">No test rounds are available yet.</p>';return;}
    const stored=localSnapshot ? null : sessionStorage.getItem("readbench-set");
    const wanted=arrival.get("round") || stored;
    state.set=state.sets.some(s=>s.id===wanted) ? wanted : state.sets.at(-1).id;
    if (arrival.has("layer")) state.layer = arrival.get("layer");
    if (["1", "2", "3"].includes(arrival.get("attempt"))) state.repeat = Number(arrival.get("attempt"));
    if (arrival.get("about") === "1") state.aboutImages = true;
    if (arrival.get("key") === "0") state.showKey = false;
    if (placeKeys.some(key => arrival.has(key))) {
      try {
        const address = new URL(location.href);
        placeKeys.forEach(key => address.searchParams.delete(key));
        history.replaceState(history.state, "", address);
      } catch {}
    }
    const tabs=$("#round-tabs");
    tabs.innerHTML=state.sets.map(s=>{
      const round=rounds[s.id];
      return `<button type="button" data-set="${escape(s.id)}" aria-pressed="false" aria-label="${escape(setLabel(s.id))}">${escape(round?.tab || s.id)}${round?.tag ? `<small aria-hidden="true">${escape(round.tag)}</small>` : ""}</button>`;
    }).join("");
    syncRoundTabs();
    state.windows=await api("/api/windows");
    tabs.onclick=event=>{const button=event.target.closest("[data-set]"); if(button) switchRound(button.dataset.set);};
    const languageLink=$("a.lang-switch");
    if (languageLink) mountLanguageSwitch(languageLink);
    window.addEventListener("hashchange", render, {signal: running.signal}); render().then(restorePlace);
  } catch(error){notice(error.message);app.innerHTML='<p class="empty">Reading Bench could not be loaded.</p>';}
}
start();
