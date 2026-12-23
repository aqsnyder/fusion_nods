// The viewer page: explore, exploded views, build order and films, all live from the same files as the pictures in the documentation.
import * as THREE from 'three';
import { Stage, P } from './stage.js';
import { annotate } from './labels.js';
import { apart, apartAll, flaps, goggle, HULL } from './moves.js';
import { flip, helmet, swept, wear } from './worn.js';
import { hold, rifle, shoulder } from './aiming.js';
import { labelsOf, STILLS } from './views.js';
import { caption, CAPTION_STYLE, FILMS, prepareBuild, showStep as placeStep } from './films.js';

const VIEWS = STILLS.filter((v) => v.labels.length);
const $ = (id) => document.getElementById(id);
const canvas = $('canvas'), svg = $('labels'), words = $('words'), tip = $('tip');
document.head.append(Object.assign(document.createElement('style'), { textContent: CAPTION_STYLE }));
const make = (kind, props = {}, ...children) => { const e = Object.assign(document.createElement(kind), props); e.append(...children); return e; };

/** The goggle, the helmet and the rifle, fetched with one progress bar. */
async function models(...files) {
  const answers = await Promise.all(files.map((f) => fetch(f)));
  for (const [i, r] of answers.entries()) if (!r.ok) throw new Error(`${files[i]} is missing (${r.status})`);
  const all = answers.reduce((t, r) => t + (+r.headers.get('content-length') || NaN), 0);
  let got = 0;
  return Promise.all(answers.map(async (r) => {
    const pieces = [];
    for (const reader = r.body.getReader(); ;) {
      const { done, value } = await reader.read();
      if (done) break;
      pieces.push(value); got += value.length;
      if (all) document.querySelector('#loading i').style.width = `${Math.min(100, 100 * got / all)}%`;
    }
    return new Blob(pieces).arrayBuffer();
  }));
}
const order = async () => (await fetch('build-order.json')).json();

const stage = new Stage(canvas, { over: Math.min(2, window.devicePixelRatio || 1) });
let stale = true, tab = 'Explore', chosen = null, still = null, step = -1, steps = [], film = null, running = false, clock = 0, labelsDue = false;
const state = { units: { goggle: true, pack: false, helmet: false, rifle: false }, axis: '' };
const redraw = () => { stale = true; };

function explore() {
  stage.reset();
  const share = +$('apart').value / 100, hull = +$('hull').value / 100, pack = stage.parts.filter((p) => p.unit === 'pack'), { units } = state;
  stage.fade(stage.parts, 0);
  if (units.goggle) stage.fade(goggle(stage), 1);
  if (units.pack) stage.fade(pack, 1);
  if ($('flaps').checked) flaps(stage, 1);
  // on the helmet everything is in its place, and the goggle turns up about the mount's hinge. Behind the rifle it stays down
  if (units.helmet) {
    stage.fade(helmet(stage), 1); if (!units.goggle) stage.fade(helmet(stage, ['cable']), 0);
    if (units.rifle) { stage.fade(rifle(stage), 1); hold(stage); } else flip(stage, +$('flip').value);
  } else {
    if (units.goggle) apartAll(stage, share);
    if (units.pack) { apart(stage, 'pack', share); if (units.goggle) stage.move(pack, P(0, 60, 0)); }
  }
  if (hull < 1) for (const p of stage.pick(HULL)) if (p.show) stage.fade([p], Math.max(0.05, hull), true);
  if (state.axis) {
    const shown = stage.parts.filter((p) => p.show > 0), box = stage.bounds(shown), k = +$('cut-at').value / 100;
    const [n, lo, hi] = { x: [P(1, 0, 0), box.min.x, box.max.x], f: [P(0, 1, 0), box.min.z, box.max.z], z: [P(0, 0, 1), box.min.y, box.max.y] }[state.axis];
    stage.cut(n, lo + (hi - lo) * k + 0.013, shown.filter((p) => !p.ghost));
  }
  redraw();
}
/** What the ticks under "Show" ask for. With the helmet nothing can be taken apart; instead the goggle flips up, or looks through the rifle's sight. */
function showUnits() {
  const { helmet: worn, goggle: on, rifle: aimed } = state.units;
  for (const box of $('units').querySelectorAll('input')) box.checked = state.units[box.name];
  $('apart').disabled = worn;
  if (worn) { $('apart').value = 0; $('apart-out').textContent = '0 %'; }
  $('flip-row').hidden = !worn || !on || aimed; $('flaps-row').hidden = !on;
  if (!worn || aimed) { $('flip').value = 0; $('flip-out').textContent = 'down'; }
  explore();
}
/** The whole of it in the picture: of the rifle only the end near the shooter, with the goggle on the helmet also the way it flips up. */
function fit(az = stage.view.az, el = stage.view.el) {
  const { helmet: worn, goggle: on, rifle: aimed } = state.units;
  stage.frame([...stage.parts.filter((p) => p.unit !== 'rifle' || /Receiver|Stock/.test(p.name)), ...(worn && on && !aimed ? swept(stage) : [])], az, el, [0.08, 0.08, 0.92, 0.92]); redraw();
}

function showStill(v) {
  still = v; stage.reset(); v.set(stage); labelsDue = true; redraw();
  for (const b of $('stills').children) b.setAttribute('aria-current', b.dataset.id === v.id);
}
/** The goggle at a step, the new parts on their way in. */
function showStep(i) {
  step = Math.max(0, Math.min(steps.length - 1, i));
  const s = steps[step];
  placeStep(stage, s); stage.view = { ...s.view }; redraw();
  caption(words, { chapter: `${s.title}, step ${s.number} of ${s.of}`, title: s.do, text: s.say }, (step + 1) / steps.length);
  [...$('steps').querySelectorAll('button')].forEach((b, k) => { b.setAttribute('aria-current', k === step); if (k === step) b.scrollIntoView({ block: 'nearest' }); });
  $('step-back').disabled = step === 0; $('step-on').disabled = step === steps.length - 1;
}
function showFilm(f) {
  film = { ...f, plan: f.prepare(stage, steps.order) }; clock = 0; running = true;
  $('play').disabled = $('seek').disabled = false; $('play').textContent = 'Pause';
  for (const b of $('films').children) b.setAttribute('aria-current', b.dataset.id === f.id);
}
function frameOfFilm() {
  const said = film.at(stage, clock, film.plan);
  caption(words, said, clock / film.plan.seconds);
  $('seek').value = 1000 * clock / film.plan.seconds;
  redraw();
}

function open(name) {
  tab = name; running = false; $('play').textContent = 'Play'; words.replaceChildren(); svg.replaceChildren(); still = null; film = null;
  for (const b of document.querySelectorAll('nav button')) b.setAttribute('aria-selected', b.textContent === name);
  for (const s of document.querySelectorAll('#panel section')) s.hidden = s.dataset.tab !== name;
  $('play').disabled = $('seek').disabled = true;
  if (name === 'Explore') { explore(); fit(35, 22); }
  if (name === 'Exploded views') showStill(VIEWS[0]);
  if (name === 'Build it') showStep(Math.max(0, step));
  if (name === 'Films') showFilm(FILMS[0]);
}

function about(p) {
  chosen = p; const box = $('about');
  box.hidden = !p;
  if (!p) return;
  const rows = p.of ? [['Component', p.ref], ['Type', p.mpn ?? p.value], ['On', p.of.name]] : [['Part number', p.number], ['Material', p.material], ['From', p.from], ['Where', p.unitName]];
  box.replaceChildren(make('h2', { textContent: p.of ? `${p.ref}, ${p.value ?? p.mpn}` : p.name }), make('dl', {}, ...rows.filter(([, v]) => v).flatMap(([k, v]) => [make('dt', { textContent: k }), make('dd', { textContent: v })])));
}

function resize() {
  const { clientWidth: w, clientHeight: h } = $('picture');
  if (!w || !h) return;
  words.style.fontSize = `${Math.max(9, Math.min(w / 100, h / 52))}px`;
  stage.resize(w, h);
  // the views were chosen for the old shape of the picture
  clearTimeout(resize.later);
  if (steps.length) resize.later = setTimeout(() => { steps = plan(); again(); }, 200);
  redraw();
}
const plan = () => Object.assign(prepareBuild(stage, steps.order, [0.06, 0.06, 0.94, 0.76]), { order: steps.order });
function again() {
  if (tab === 'Explore') { explore(); fit(); } else if (still) showStill(still); else if (tab === 'Build it') showStep(step); else if (film) { film.plan = film.prepare(stage, steps.order); frameOfFilm(); }
}

let before = performance.now();
function loop(now) {
  const passed = Math.min(0.1, (now - before) / 1000);
  before = now;
  if (film && running) { clock += passed; if (clock >= film.plan.seconds) { clock = film.plan.seconds; running = false; $('play').textContent = 'Play'; } frameOfFilm(); }
  if (stale) {
    stale = false; stage.render();
    // on a phone there is no room for the names: there a tap on a part tells it
    if (still && labelsDue) { labelsDue = false; if ($('picture').clientWidth > 640) annotate(stage, svg, labelsOf(stage, still), { size: Math.max(10, Math.min(16, $('picture').clientWidth / 85)), margin: 14, top: 14, bottom: 14, layout: still.layout }); }
  }
  requestAnimationFrame(loop);
}

function controls() {
  let from = null, moved = 0;
  const fingers = new Map();
  const place = (e) => { const r = canvas.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  const zoom = (k, [x, y] = [0.5, 0.5]) => {
    const v = stage.view, { right, up } = stage.axes(v.az, v.el), size = Math.max(4, Math.min(1500, v.size * k)), d = v.size - size, aspect = stage.width / stage.height;
    v.target.addScaledVector(right, (x - 0.5) * d * aspect).addScaledVector(up, (0.5 - y) * d); v.size = size; labelsGone(); redraw();
  };
  const labelsGone = () => { if (still) { svg.replaceChildren(); labelsDue = false; clearTimeout(controls.later); controls.later = setTimeout(() => { labelsDue = true; redraw(); }, 250); } };
  canvas.addEventListener('pointerdown', (e) => { canvas.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); from = [e.clientX, e.clientY]; moved = 0; canvas.classList.add('turning'); tip.hidden = true; });
  canvas.addEventListener('pointermove', (e) => {
    if (!fingers.has(e.pointerId)) return point(e);
    const old = fingers.get(e.pointerId), [dx, dy] = [e.clientX - old[0], e.clientY - old[1]], v = stage.view;
    if (fingers.size === 2) {
      const [a, b] = [...fingers.values()], was = Math.hypot(a[0] - b[0], a[1] - b[1]);
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
      const [c, d] = [...fingers.values()];
      zoom(was / Math.max(1, Math.hypot(c[0] - d[0], c[1] - d[1])));
    } else fingers.set(e.pointerId, [e.clientX, e.clientY]);
    moved += Math.abs(dx) + Math.abs(dy);
    if (e.shiftKey || e.buttons & 2 || fingers.size === 2) {
      const { right, up } = stage.axes(v.az, v.el), k = v.size / canvas.clientHeight;
      v.target.addScaledVector(right, -dx * k).addScaledVector(up, dy * k);
    } else { v.az -= dx * 0.35; v.el = Math.max(-89, Math.min(89, v.el + dy * 0.35)); }
    labelsGone(); redraw();
  });
  const up = (e) => { fingers.delete(e.pointerId); canvas.classList.remove('turning'); if (from && moved < 4 && e.type === 'pointerup') { about(stage.partAt(...place(e))); if (e.pointerType === 'touch') name(e, chosen); } };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); zoom(Math.exp(e.deltaY * (e.deltaMode ? 0.03 : 0.0012)), place(e)); }, { passive: false });
  canvas.addEventListener('pointerleave', () => { tip.hidden = true; });
  canvas.addEventListener('keydown', (e) => {
    const v = stage.view, move = { ArrowLeft: [-5, 0], ArrowRight: [5, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key];
    if (move) { v.az += move[0]; v.el = Math.max(-89, Math.min(89, v.el + move[1])); labelsGone(); redraw(); e.preventDefault(); }
    if (e.key === '+' || e.key === '=') zoom(0.9); if (e.key === '-') zoom(1.1);
  });
  let last = 0;
  function point(e) {
    if (e.pointerType === 'touch' || running || performance.now() - last < 60) return;
    last = performance.now();
    name(e, stage.partAt(...place(e)));
  }
  function name(e, p) {
    const r = $('picture').getBoundingClientRect();
    tip.hidden = !p;
    if (!p) return;
    tip.textContent = p.of ? `${p.ref} ${p.value ?? ''} on ${p.of.name.split(',')[0]}` : p.name;
    tip.style.left = `${Math.max(0, Math.min(e.clientX - r.left, r.width - tip.offsetWidth - 20))}px`; tip.style.top = `${Math.min(e.clientY - r.top, r.height - 50)}px`;
  }
}

async function start() {
  const [[data, worn, gun], sequence] = await Promise.all([models('goggle.glb', 'helmet.glb', 'rifle.glb'), order()]);
  await stage.load(data);
  await wear(stage, worn);
  await shoulder(stage, gun);
  resize();
  steps.order = sequence; steps = plan();
  for (const name of [...document.querySelectorAll('#panel section')].map((s) => s.dataset.tab)) document.querySelector('nav').append(make('button', { textContent: name, role: 'tab', onclick: () => open(name) }));
  for (const [name, label] of [['goggle', 'Goggle'], ['pack', 'Battery pack'], ['helmet', 'Helmet, mount and head'], ['rifle', 'Rifle with a red dot sight']]) {
    $('units').append(make('label', {}, make('input', { type: 'checkbox', name, checked: state.units[name], onchange: (e) => {
      const { units } = state, on = units[name] = e.target.checked;
      if (name === 'helmet' && on) units.pack = true;
      if (name === 'rifle' && on) units.goggle = units.pack = units.helmet = true;         // the sight is held before the worn goggle
      if (!units.goggle || !units.helmet) units.rifle = false;
      showUnits();
      if (units.rifle && on) fit(-56, 12); else if (name === 'helmet' && on) fit(-38, 12); else fit();
    } }), label));
  }
  $('flaps').onchange = explore;
  $('flip').max = stage.worn.flip;
  $('flip').oninput = (e) => { $('flip-out').textContent = e.target.value === '0' ? 'down' : `${e.target.value}°`; explore(); };
  for (const [label, az, el] of [['Front', 0, 0], ['Side', 90, 0], ['Back', 180, 0], ['Above', 0, 89]]) $('from').append(make('button', { textContent: label, onclick: () => fit(az, el) }));
  $('apart').oninput = (e) => { $('apart-out').textContent = `${e.target.value} %`; explore(); fit(); };
  $('hull').oninput = (e) => { $('hull-out').textContent = e.target.value === '100' ? 'solid' : `${e.target.value} %`; explore(); };
  for (const r of document.querySelectorAll('input[name=axis]')) r.onchange = () => { state.axis = r.value; $('cut-at').disabled = !r.value; explore(); };
  $('cut-at').oninput = explore;
  for (const v of VIEWS) { const b = make('button', { textContent: v.title, onclick: () => showStill(v) }); b.dataset.id = v.id; $('stills').append(b); }
  steps.forEach((s, i) => { if (i === 0 || steps[i - 1].unit !== s.unit) $('steps').append(make('li', { className: 'unit', textContent: s.title })); $('steps').append(make('li', {}, make('button', { textContent: `${s.number}. ${s.do}`, onclick: () => showStep(i) }))); });
  $('step-back').onclick = () => showStep(step - 1); $('step-on').onclick = () => showStep(step + 1);
  for (const f of FILMS) { const b = make('button', { textContent: f.title, onclick: () => showFilm(f) }); b.dataset.id = f.id; $('films').append(b); }
  $('play').onclick = () => { if (clock >= film.plan.seconds) clock = 0; running = !running; $('play').textContent = running ? 'Pause' : 'Play'; };
  $('seek').oninput = (e) => { clock = film.plan.seconds * e.target.value / 1000; frameOfFilm(); };
  new ResizeObserver(resize).observe($('picture'));
  controls();
  open('Explore');
  $('loading').hidden = true;
  requestAnimationFrame(loop);
}
start().catch((e) => { document.querySelector('#loading p').textContent = `The goggle can't be shown: ${e.message}`; console.error(e); });
window.viewer = { stage, open, showStep, showStill, THREE };          // for tests
