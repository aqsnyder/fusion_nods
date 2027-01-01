// The animations. Each is a function of time: at(stage, t) puts the goggle as it is t seconds into the film and returns the words that
// belong there. The viewer page plays them live, mechanical/views/draw.mjs writes them as MP4 files.
import { Color } from 'three';
import { P } from './stage.js';
import { apartAll, flaps, goggle, HULL, wired } from './moves.js';
import { flip, helmet, power, swept } from './worn.js';

const clamp = (x) => Math.max(0, Math.min(1, x));
const ease = (x) => { x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a, b, k) => a + (b - a) * k;
const turnTo = (a, b) => a + (((b - a) % 360) + 540) % 360 - 180;
const between = (a, b, k) => ({ az: mix(a.az, turnTo(a.az, b.az), k), el: mix(a.el, b.el, k), size: Math.exp(mix(Math.log(a.size), Math.log(b.size), k)), target: a.target.clone().lerp(b.target, k), fov: mix(a.fov, b.fov, k) });
const reading = (text) => 1.2 + text.split(/\s+/).length / 3.4;        // seconds to read a caption

const SIDES = { left: [1, 0, 0], right: [-1, 0, 0], ahead: [0, 1, 0], back: [0, -1, 0], up: [0, 0, 1], down: [0, 0, -1] };
/** From where a move can be followed best, by its direction. */
const WATCH = { left: [58, 20], right: [-42, 20], ahead: [38, 20], back: [142, 24], up: [36, 34], down: [40, -24] };
const main = ([x, f, z]) => { const a = [Math.abs(x), Math.abs(f), Math.abs(z)], k = a.indexOf(Math.max(...a)); return [['left', 'right'], ['ahead', 'back'], ['up', 'down']][k][[x, f, z][k] > 0 ? 0 : 1]; };

const CARRIER = /^(Pod carrier|Dowel pin 2|Eye-spacing pin)/;             // of the sensor head's parts, those that hold the pods
const CHAPTERS = [
  ['camera', 'Camera module', (p) => p.unit === 'camera' && p.side === 'left'],
  ['pod', 'Display pod', (p) => p.unit === 'pod' && p.side === 'left'],
  ['pack', 'Battery pack', (p) => p.unit === 'pack'],
  ['carrier', 'Pods on their carrier', (p) => p.unit === 'pod' || CARRIER.test(p.name)],
  ['head', 'Sensor head', (p) => ['head', 'camera', 'pod'].includes(p.unit)],
];

/** The parts a name in build-order.json stands for. Names of single chips are left out: they come with their board. */
export function named(stage, unit, name) {
  const [, side, whole] = name.match(/^(left|right) (camera|pod)$/) ?? [];
  if (whole) return stage.parts.filter((p) => p.unit === whole && p.side === side && !/^(Camera nut|Camera window|O-ring 20 x 1)/.test(p.name));          // these come later, from the front
  if (name === 'carrier') return stage.parts.filter((p) => CARRIER.test(p.name));
  for (const u of { head: ['head', 'camera', 'pod'], carrier: ['head', 'pod'] }[unit] ?? [unit]) {
    try { return stage.pick(`${u}/${name}`); } catch { /* the next unit */ }
  }
  return [];
}

/** Every step of building with its parts, its way in and its times. */
export function buildSteps(stage, order) {
  const steps = [];
  let at = 0;
  for (const [unit, title, belongs] of CHAPTERS) {
    const list = order.units[unit].filter((s) => !s.later), mine = stage.parts.filter(belongs), round = unit === 'pack' ? -1 : 1;
    const one = (parts) => parts.filter((p) => mine.includes(p));
    let built = [];
    list.forEach((s, i) => {
      const solid = one([...s.parts, ...(s.soft ?? [])].flatMap((n) => named(stage, unit, n)));
      const screws = (s.screws ?? []).map(([n, side]) => ({ parts: one(named(stage, unit, n)), way: SIDES[side].map((v, k) => (k < 2 ? v * round : v)), side }));
      const out = (s.out ?? []).map((m) => m.map((v, k) => (k < 2 ? v * round : v)));
      const side = out.length ? main(out.reduce((a, b) => (Math.hypot(...b) > Math.hypot(...a) ? b : a))) : screws.length ? main(screws[0].way) : null;
      const long = Math.max(reading(s.say ?? s.do), 2.6 + (screws.length ? 0.9 : 0));
      steps.push({ unit, title, number: i + 1, of: list.length, do: s.do, say: s.say, solid: [...new Set(solid)], screws, out, side, built, mine, at, long });
      built = [...built, ...solid, ...screws.flatMap((q) => q.parts)];
      at += long;
    });
    steps.at(-1).rest = unit === 'head' ? 5 : 1;       // a moment to look at the finished unit
    at += steps.at(-1).rest;
  }
  return steps;
}

/** Where the parts of a step are, k = 0 still outside, 1 in place. The way in is the way out backwards, a little longer at the start. */
function fly(stage, s, k) {
  stage.fade(s.solid, clamp(k * 5));
  if (!s.out.length) return;                            // the first part of a unit is simply there
  const legs = s.out.map((m) => P(...m)), last = legs.at(-1), reach = Math.max(1, 34 / last.length());
  legs[legs.length - 1] = last.clone().multiplyScalar(reach);
  const total = legs.reduce((t, m) => t + m.length(), 0);
  let left = (1 - ease(k)) * total;
  const where = P(0, 0, 0);
  for (const m of legs) { const d = Math.min(left, m.length()); where.addScaledVector(m, d / m.length()); left -= d; }
  stage.move(s.solid, where);
}

/** The parts of a step on their way, its screws beyond them. */
function outside(stage, s, k) {
  fly(stage, s, k);
  for (const q of s.screws) { const way = P(...q.way); stage.move(q.parts, way.multiplyScalar(14 + Math.max(0, s.solid[0]?.offset.dot(way) ?? 0))); }
  stage.fade([...s.solid, ...s.screws.flatMap((q) => q.parts)], 1);
}

/** The steps with the view each is seen from; room is the part of the picture that the parts may fill. */
export function prepareBuild(stage, order, room = [0.08, 0.05, 0.92, 0.7]) {
  const steps = buildSteps(stage, order);
  for (const s of steps) {
    stage.reset(); stage.fade(stage.parts, 0);
    const [az, el] = s.side ? WATCH[s.unit === 'pack' && ['ahead', 'back'].includes(s.side) ? 'back' : s.side] : s.unit === 'pack' ? [215, 24] : [38, 20];
    const comes = [...s.solid, ...s.screws.flatMap((q) => q.parts)];
    outside(stage, s, 0.35); stage.fade(s.built, 1);
    const whole = stage.frame(stage.parts, az, el, room);
    stage.fade(s.built, 0);
    const close = comes.length ? stage.frame(comes, az, el, room) : whole;
    const size = Math.min(whole.size, Math.max(close.size * 1.45, whole.size * 0.5)), k = clamp((whole.size - size) / (whole.size * 0.4));
    s.view = { az, el, fov: 12, size, target: whole.target.clone().lerp(close.target, k) };
    if (s.rest) { stage.reset(); stage.fade(stage.parts, 0); stage.fade(s.mine, 1); s.whole = s.unit === 'head' ? stage.frame(s.mine, 38, 18, room) : stage.frame(s.mine, az, el, room); }
  }
  stage.reset();
  return steps;
}

/** One step as a still picture: the new parts on their way in, outlined, with thin lines to their places. */
export function showStep(stage, s) {
  stage.reset(); stage.fade(stage.parts, 0); stage.fade(s.built, 1);
  outside(stage, s, 0.4);
  if (s.number > 1) stage.outline(s.solid, '#e8590c');
  stage.thread([...s.solid.filter((p) => !p.of).slice(0, 4), ...s.screws.flatMap((q) => q.parts)], { colour: '#d9480f' });
  stage.view = s.view;
}

const BUILD = {
  id: 'build', title: 'Building the goggle, step by step', poster: 0.79,
  prepare(stage, order) { const steps = prepareBuild(stage, order), last = steps.at(-1); return { steps, seconds: last.at + last.long + last.rest }; },
  at(stage, t, { steps }) {
    let i = steps.findIndex((s, k) => k + 1 === steps.length || t < steps[k + 1].at);
    const s = steps[i], u = t - s.at, before = steps[i - 1], fresh = !before || before.unit !== s.unit;
    stage.reset(); stage.fade(stage.parts, 0); stage.fade(s.built, 1);
    fly(stage, s, (u - 0.35) / 1.5);
    s.screws.forEach((q, k) => {
      const v = ease((u - 1.55 - 0.25 * k) / 0.9);
      stage.fade(q.parts, clamp((u - 1.5 - 0.25 * k) * 5)); stage.move(q.parts, P(...q.way).multiplyScalar(22 * (1 - v)));
    });
    // what has just come in stands out for a moment
    const shine = fresh ? 0 : clamp((u - 0.35) * 5) * clamp((2.6 - u) / 0.7);
    if (shine) { stage.glow(s.solid, '#ffa94d', 0.09 * shine); stage.outline(s.solid, new Color('#0a0c10').lerp(new Color('#d9480f'), shine)); }
    stage.view = fresh ? { ...s.view, az: s.view.az - 14 * (1 - ease(u / 2)) } : between(before.view, s.view, ease(u / 1.1));
    const over = s.rest && u - s.long;
    if (over > 0) { stage.view = between(stage.view, s.whole, ease(over / 1.2)); if (s.rest > 2) stage.view.az += 360 * ease(over / s.rest); }
    const words = { chapter: `${s.title}, step ${s.number} of ${s.of}`, title: s.do, text: s.say ?? '', done: t };
    const ends = s.rest && s !== steps.at(-1) ? s.long + s.rest - u : 1;
    words.veil = 1 - Math.min(fresh ? clamp(u * 3) : 1, clamp(ends * 4));
    if (over > 1.2 && s.rest > 2) Object.assign(words, { title: 'The finished goggle', text: 'It slides onto a helmet mount by the shoe on top. The battery pack sits at the back of the helmet.' });
    return words;
  },
};

/**
 * A film of scenes. Each scene: seconds, title, text, look(stage) = where it is seen from, over = seconds until the view has changed to that,
 * and show(stage, k, u): k runs from 0 to 1 over the scene, u in seconds. turn(u, seconds) are degrees to go round; with whole = [parts, room]
 * the view steps back as far as these parts need on the way.
 */
const scenes = (id, title, poster, list) => ({
  id, title, poster,
  prepare(stage) {
    let at = 0;
    const plan = list(stage).map((s) => { const long = Math.max(s.seconds ?? 0, reading(`${s.title} ${s.text ?? ''}`)); const q = { ...s, at, long }; at += long; return q; });
    for (const s of plan) { stage.reset(); s.view = s.look(stage); }
    stage.reset();
    return { plan, seconds: at };
  },
  at(stage, t, { plan }) {
    const i = Math.max(0, plan.findLastIndex((s) => t >= s.at)), s = plan[i], u = t - s.at, before = plan[i - 1];
    stage.reset();
    s.show(stage, clamp(u / s.long), u);
    const turned = (q, v, when) => (q.turn ? { ...v, az: v.az + q.turn(when, q.long) } : v);
    const v = turned(s, before ? between(turned(before, before.view, before.long), s.view, ease(u / (s.over ?? 1.6))) : s.view, u);
    stage.view = s.whole ? stage.frame(s.whole[0], v.az, v.el, s.whole[1]) : v;
    return { chapter: title, title: s.title, text: s.text ?? '' };
  },
});

const alone = (s, parts) => { s.fade(s.parts, 0); s.fade(parts, 1); return parts; };
const ROOM = [0.08, 0.05, 0.92, 0.7];
const look = (parts, az, el, room = ROOM, fov = 12) => (s) => { alone(s, parts(s)); return s.frame(parts(s), az, el, room, fov); };

const APART = scenes('apart', 'Taking the goggle apart', 0.33, (stage) => {
  const all = goggle(stage), parts = all.filter((p) => !p.of).length;
  const open = (s, share) => { alone(s, all); apartAll(s, share); };
  const room = [0.04, 0.06, 0.96, 0.74], wide = (az, el) => (s) => { open(s, 1); return s.frame(all, az, el, room); };
  return [
    { title: 'The goggle as it is worn', text: 'A low-light camera straight ahead of each eye, the thermal core between them, one display pod for each eye.', seconds: 4, look: look(goggle, 20, 14), show: (s) => alone(s, all), turn: (u) => u * 4 },
    { title: 'Every part along the way it goes in', text: `${parts} parts. Each moves out the way it is fitted, so the picture is the order of assembly read from outside to inside.`, seconds: 7, over: 3.6, look: wide(36, 22), show: (s, k, u) => open(s, ease((u - 0.5) / 4.6)) },
    { title: 'Housing, cameras, thermal core, boards, pods', text: 'The green parts are the real board layouts, with every component in its place.', seconds: 13, look: wide(36, 22), show: (s) => open(s, 1), turn: (u, long) => 360 * ease(u / long), whole: [all, room] },
    { title: 'And back together', text: 'Checked in the model: no part and no screwdriver is in the way of another.', seconds: 7, over: 5.4, look: look(goggle, 36, 18), show: (s, k, u) => open(s, 1 - ease((u - 0.3) / 4.4)) },
  ];
});

const CUT = scenes('cut', 'The goggle cut open', 0.2, (stage) => {
  const all = goggle(stage).filter((p) => !/^Battery (cable|plug)/.test(p.name)), solid = all.filter((p) => !/^Eye-spacing pin/.test(p.name)), [u1] = stage.pick('head/Board A, main/U1');
  const slice = (n, from, to, late = 0.6, over = 3.4) => (s, k, u) => { alone(s, all); s.cut(n, mix(from, to, ease((u - late) / over)), solid); };
  const X = P(1, 0, 0), F = P(0, 1, 0), eye = 31.6, mid = 0.4, bay = u1.centre.z;
  return [
    { title: 'From the side into the left eye', text: 'In front: the low-light lens, the image sensor on board B, and its flex down to the main board. Behind them: screen, three lenses, eyecup.', seconds: 9, look: look(() => all, 74, 8), show: slice(X, 76, eye) },
    { title: 'The middle: the thermal core', text: 'The FLIR Boson+ behind its germanium window, and the FPGA right below it. The battery wires come down inside the arm that carries the goggle.', seconds: 9, look: look(() => all, 82, 6), show: slice(X, eye, mid) },
    { title: 'Whole again', text: '', seconds: 3, look: look(() => all, 30, 14), show: (s, k, u) => { alone(s, all); const e = ease((u - 0.2) / 2); s.cut(X, mix(mid, 76, e), e < 1 ? solid : []); } },
    { title: 'From the front into the electronics bay', text: 'FPGA, memory and six converters press on the housing through soft pads: the whole goggle is their heat sink.', seconds: 9, look: look(() => all, 14, 8), show: slice(F, 126, bay) },
    { title: 'And closed', text: 'An O-ring in every joint, a window before every camera and silicone round every cable: made for 20 m of water.', seconds: 5, look: look(() => all, 30, 16), show: (s, k, u) => { alone(s, all); const e = ease((u - 0.2) / 2.6); s.cut(F, mix(bay, 126, e), e < 1 ? solid : []); } },
  ];
});

const SIGNALS = scenes('signals', 'The electronics at work', 0.17, (stage) => {
  const pick = (...n) => stage.pick(n), A = (...refs) => pick(...refs.map((r) => `head/Board A, main/${r}`));
  const boards = [...wired(stage), ...pick('head/Thermal core*', 'head/Thermal lens*')], hull = pick(...HULL), all = goggle(stage);
  const sensors = pick('camera/Image sensor*'), core = pick('head/Thermal core*'), lit = pick('pod/Screen, lit area'), leds = pick('head/Infrared LED*'), pads = pick('head/Thermal pad, board A*'), hot = A('U1', 'U2', 'U7', 'U9', 'U11'), [u1] = A('U1');
  const others = all.filter((p) => !boards.includes(p) && !hull.includes(p));
  const LIT = '#ffb224', HOT = '#ff5a36', COLD = '#4dabf7', INFRARED = '#e64980', PICTURE = '#d8f5a2';
  const dark = (s) => s.glow(lit, '#0b0d10', 1);
  const glass = (s, share = 0.08) => { s.fade(s.parts, 0); s.fade(hull, share, true); s.fade(boards, 1); dark(s); };
  const light = (parts, colour, k) => stage.glow(parts, colour, 0.75 * clamp(k));
  const run = (cable, from, u, colour = LIT) => { for (const c of pick(cable)) stage.pulse([c], from(c), u * 0.9, { colour, count: 1.2, width: 0.5, strength: clamp(u * 2) }); };
  const near = (parts, c) => parts.reduce((a, b) => (Math.abs(b.centre.x - c.centre.x) < Math.abs(a.centre.x - c.centre.x) ? b : a));
  const inside = boards.filter((p) => !/^Battery (cable|plug)/.test(p.name)), brow = inside.filter((p) => p.unit !== 'pod' && !/^Pod cable/.test(p.name));
  const above = look(() => boards, 30, 34), main = (p) => p.name === 'Board A, main' || p.of?.name === 'Board A, main';
  return [
    { title: 'The housing turns to glass', text: 'Inside are the real layouts: one main board, two camera boards, two screen boards, one for the buttons, three for the lights.', seconds: 6, look: look(goggle, 30, 24),
      show: (s, k, u) => { alone(s, all); const e = ease((u - 0.6) / 2); s.fade(others, 1 - e); s.fade(hull, mix(1, 0.08, e), e > 0); dark(s); } },
    { title: 'Low light: from the sensors to the FPGA', text: 'Each image sensor sends its rows through a flex into the main board. The FPGA works row by row and never waits for a whole picture.', seconds: 9, look: look(() => brow, 22, 32),
      show: (s, k, u) => { glass(s); light(sensors, LIT, u); run('head/Camera flex', (c) => near(sensors, c), u - 0.8, '#d9480f'); light([u1], LIT, u - 2.4); } },
    { title: 'Thermal: from the core to the FPGA', text: 'Board C is a flex: 16 bits for every pixel. The FPGA spreads the contrast and lays the heat over the low light, row by row as it comes in.', seconds: 9, look: look(() => brow, 158, 24),
      show: (s, k, u) => { glass(s); light(core, HOT, u * 0.5); run('head/Board C, thermal flex', () => P(0, 60, 200), u - 0.8, '#c92a2a'); light([u1], HOT, u - 2.4); } },
    { title: 'Out to the two screens', text: 'One cable of 30 hair-thin coaxes for each eye. Board D makes the screen\'s supplies and starts them in the right order.', seconds: 8, look: look(() => inside, 36, -22),
      show: (s, k, u) => { glass(s, 0.05); light([u1], LIT, u); run('head/Pod cable, *', () => u1, u - 0.6); light(pick('pod/Board D*/J1'), LIT, u - 2.2); } },
    { title: 'One fused picture for each eye', text: 'The screens are an inch across. Three lenses spread them to 72 degrees.', seconds: 7, look: look(() => inside, 160, 6),
      show: (s, k, u) => { glass(s, 0.05); s.fade(pick('pod/Lens cell'), 1); s.fade(pick('pod/Lens 1*', 'pod/Lens 2*', 'pod/Lens 3*', 'pod/Front films*', 'pod/Rear films*'), 0.35); run('head/Pod cable, *', () => u1, u + 7.4); const e = ease((u - 1.4) / 1.2); s.glow(lit, new Color('#0b0d10').lerp(new Color(PICTURE), e), 1); } },
    { title: 'Power: seven converters, started in order', text: 'The battery plugs in under the helmet mount. First the FPGA core and the memory interface, then 1.8 V, then the memory, last the screens and cameras.', seconds: 11, look: above,
      show: (s, k, u) => { glass(s); light(pick('head/Battery plug*', 'head/Battery socket, *'), COLD, u); run('head/Battery wires*', () => P(40, 100, 160), u - 0.5, COLD); light(A('J1', 'U13'), COLD, u - 1.2);
        [['U6'], ['U7', 'U8'], ['U9', 'U14'], ['U10'], ['U11', 'U12']].forEach((q, i) => light(A(...q), COLD, (u - 2.2 - i * 1.1) * 2)); } },
    { title: 'Heat: out through the housing', text: 'FPGA, memory and six converters touch the aluminium through soft pads. On the hottest day, in air of 49 °C, the board comes to 87 °C at its warmest place in the simulation.', seconds: 9, look: look(() => boards.filter(main), 24, 24),
      show: (s, k, u) => { const box = pick('head/Sensor housing'); s.fade(s.parts, 0); s.fade(pick('head/Board A, main'), 1); s.fade(pads, 1); s.fade(box, 0.1, true);
        s.move(pads, P(0, 0, 7 * ease((u - 0.4) / 1.4) * (1 - ease((u - 5) / 1.4)))); light(hot, HOT, u - 1.4); light(pads, HOT, (u - 5.6) * 0.8); s.glow(box, HOT, 0.6 * clamp((u - 6.6) * 0.8)); } },
    { title: 'Buttons and infrared lights', text: 'Board F reads the three buttons and drives the lights: two floods and one spot at 858 nm, for places without any starlight.', seconds: 9, look: look(() => brow, 52, 24),
      show: (s, k, u) => { glass(s); const [f] = pick('head/Board F, *'); light(pick('head/Board F, */SW*'), LIT, u); run('head/Flat cable*', () => f, u - 0.7, '#d9480f'); light(A('U4'), LIT, u - 2); light(pick('head/Board F, */U1', 'head/Board F, */U2'), INFRARED, u - 3); light(leds, INFRARED, u - 3.8); } },
    { title: 'One goggle', text: 'Every board, flex and connector sits where the KiCad files and the CAD model put it.', seconds: 6, look: look(goggle, 30, 20),
      show: (s, k, u) => { alone(s, all); const e = 1 - ease((u - 1.6) / 2.4); s.fade(others, 1 - e); s.fade(hull, mix(1, 0.08, e), e > 0); dark(s); } },
  ];
});

const WORN = scenes('worn', 'On the helmet', 0.72, (stage) => {
  const own = goggle(stage), all = [...own, ...stage.parts.filter((p) => p.unit === 'pack'), ...helmet(stage)], plug = stage.pick('head/Battery plug*', 'head/Battery cable, *'), loose = helmet(stage, ['cable']);
  const X = P(1, 0, 0), eye = 31.6, solid = all.filter((p) => !/^Eye-spacing pin/.test(p.name)), head = stage.pick('wearer/*');
  const off = (s, share, cable = 0) => { alone(s, all); s.fade([...plug, ...loose], cable); s.move(own, P(0, 74 * share, 0)); };
  return [
    { title: 'The goggle as it is worn', text: 'On an Ops-Core FAST SF helmet, size L, with a Wilcox G24 mount. The head is the medium test head of the NIOSH.', seconds: 8, look: look(() => all, -66, 10), show: (s) => alone(s, all), turn: (u, long) => 48 * ease(u / long) },
    { title: 'It slides onto the mount from the front', text: 'The shoe on the goggle\'s bridge goes into the mount\'s receiver and locks there. Two buttons let it go.', seconds: 9, look: (s) => { off(s, 1); return s.frame([...own, ...helmet(s, ['arm', 'mount'])], -34, 24, ROOM); },
      show: (s, k, u) => off(s, ease((u - 0.8) / 1.8) - ease((u - 4.2) / 2.2), 1 - clamp(u * 3)) },
    { title: 'The battery cable plugs in under the mount', text: 'Nothing sticks out at the side. The plug fits only one way round and pulls straight off, so the goggle comes off the helmet without its cable.', seconds: 9,
      look: (s) => { alone(s, all); return s.frame([...plug, ...s.pick('head/Sensor housing', 'head/Mount bridge')], -70, 10, ROOM); },
      show: (s, k, u) => { alone(s, all); s.fade(plug, clamp((u - 0.6) * 3)); s.move(plug, P(0, -12 * (1 - ease((u - 1.2) / 1.8)), 0)); s.fade(loose, ease((u - 3.2) / 1.2)); } },
    { title: 'A flap before each low-light camera', text: 'One has a small hole, for iron sights. The other has a lens, for hands and maps at 45 cm. Both keep branches off the glass.', seconds: 8, look: (s) => { alone(s, all); return s.frame(own, -30, 16, ROOM); },
      show: (s, k, u) => { alone(s, all); flaps(s, ease((u - 1.2) / 1.4) - ease((u - 5) / 1.4)); } },
    { title: 'One hand flips it up', text: 'The mount\'s hinge turns 130 degrees. The battery cable bends along, never tighter than 20 mm.', seconds: 10, look: (s) => { alone(s, all); return s.frame([...all, ...swept(s)], -72, 8, ROOM); },
      show: (s, k, u) => { alone(s, all); flip(s, s.worn.flip * (ease((u - 1.4) / 2.6) - ease((u - 5.8) / 2.6))); } },
    { title: 'Cut through the left eye', text: 'The eye sits 20 mm behind the first lens. The low-light camera looks out straight ahead of it, 83 mm further on. The helmet\'s brim stays 13 mm clear of the goggle.', seconds: 11, over: 2.4,
      look: (s) => { alone(s, all); return s.frame([...own, ...helmet(s, ['arm']), ...s.pick('wearer/Eye:left')], 82, 4, [0.12, 0.08, 0.88, 0.7]); }, show: (s, k, u) => { alone(s, all); s.cut(X, mix(140, eye, ease((u - 1.6) / 3.6)), solid); } },
    { title: 'Power from the back of the head', text: 'The battery pack weighs 437 g, the goggle 438 g with its plug. The cable between them runs over the helmet under three clips.', seconds: 10, over: 2.6, look: look(() => all, -118, 24),
      show: (s, k, u) => { alone(s, all); const e = ease(u / 1.6); s.cut(X, mix(eye, 140, e), e < 1 ? solid : []); s.fade(head, 1); power(s, (u - 1.8) * 1.1, { colour: '#4dabf7', strength: clamp(u - 1.8) }); } },
    { title: 'So far this is a design', text: 'Next, a printed housing goes on a real helmet. Metal is cut only when that fits.', seconds: 7, over: 3, look: look(() => all, -28, 10), show: (s) => alone(s, all), turn: (u, long) => 10 * ease(u / long) },
  ];
});

export const FILMS = [BUILD, APART, CUT, SIGNALS, WORN];

/** The words of a film, written into an element of the page: {chapter, title, text}, a white veil over the picture, and how far the film has run. */
export function caption(element, words, share) {
  if (!element.firstChild) {
    element.innerHTML = '<div class="veil"></div><div class="band"><div class="chapter"></div><div class="title"></div><div class="text"></div><div class="run"><i></i></div></div>';
    element.classList.add('caption');
  }
  const [veil, band] = element.children, [chapter, title, text, run] = band.children;
  for (const [e, w] of [[chapter, words.chapter], [title, words.title], [text, words.text]]) if (e.textContent !== (w ?? '')) e.textContent = w ?? '';
  veil.style.opacity = words.veil ?? 0;
  run.firstChild.style.width = `${(share * 100).toFixed(2)}%`;
}
export const CAPTION_STYLE = `
.caption { position: absolute; inset: 0; font-family: 'Inter', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif; color: #1c2128; pointer-events: none; }
.caption .veil { position: absolute; inset: 0; background: #fff; }
.caption .band { position: absolute; left: 0; right: 0; bottom: 0; background: #fff; padding: 0.9em 4% 1.6em; box-shadow: 0 -0.4em 1em #fff; }
.caption .chapter { font-size: 1.15em; font-weight: 600; color: #c2410c; min-height: 1.4em; }
.caption .title { font-size: 2em; font-weight: 650; line-height: 1.25; margin: 0.1em 0 0.15em; min-height: 1.25em; }
.caption .text { font-size: 1.45em; line-height: 1.4; color: #424a55; min-height: 1.4em; }
.caption .run { height: 0.22em; background: #e3e7ec; margin-top: 0.9em; border-radius: 1em; } .caption .run i { display: block; height: 100%; background: #c2410c; border-radius: 1em; }`;
