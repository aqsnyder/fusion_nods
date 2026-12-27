// Pictures of goggle and battery pack in the foam of their case. mechanical/strength/case.py cuts the foam and makes docs/viewer/case-foam.glb.
// A label is [pattern, title, note, side], as in docs/viewer/views.js.
import * as THREE from 'three';
import { annotate } from '/viewer/labels.js';
import { P, Stage } from '/viewer/stage.js';

const GOGGLE = ['head/*', 'camera/*', 'pod/*'], PACK = ['pack/*'];

/** Lay goggle or pack where case.py has them, some mm higher. The case stands on the stage as one looks at its latches: to the right, up, towards the viewer. */
function lay(s, name, parts, higher = 0) {
  const { order, place } = s.case.lies[name];
  const row = (k, sign, more = 0) => { const r = [0, 0, 0, sign * (place[k] + more)]; r[[0, 2, 1][order[k]]] = sign; return r; };      // the stage's own axes are x, up and ahead as worn
  const m = new THREE.Matrix4().set(...row(0, 1), ...row(2, 1, higher), ...row(1, -1), 0, 0, 0, 1);
  for (const p of parts) p.turn = m;
}

const LID = ['foam/Lid, *', 'foam/Under the lid *'];

export const CASES = [
  {
    id: 'packed', title: 'Goggle and battery pack in their case, the lid with its foam taken off', size: [1500, 930], text: 36,
    set(s) {
      lay(s, 'goggle', s.pick(...GOGGLE)); lay(s, 'pack', s.pick(...PACK));
      s.fade(s.pick(...LID), 0);
      s.frame(s.pick('foam/Sheet *'), 12, 52, [0.2, 0.03, 0.8, 0.97]);
    },
    labels: [['head/Mount bridge', 'Goggle'], ['pack/Battery lid', 'Battery pack'], ['pocket/Cable', 'Cable']],
  },
  {
    id: 'sheets', title: 'The foam for the case: seven sheets for its base, two glued together for its lid', size: [1800, 1060], text: 36, layout: 'rows',
    // side by side on a table, the lid turned over
    set(s) {
      const { sheets, inside: [wide, deep, high] } = s.case, across = wide + 40, row = deep + 60;
      s.fade(s.pick(...GOGGLE, ...PACK, 'pocket/*'), 0);
      for (let n = 1; n <= 7; n++) s.move(s.pick(`foam/Sheet ${n}`), P(across * ((n - 1) % 4), n > 4 ? row : 0, -sheets[n - 1]));
      for (const p of s.pick(...LID)) p.turn = new THREE.Matrix4().makeRotationX(Math.PI).setPosition(across * 3, high, row - deep);
      s.frame(s.pick('foam/*'), 0, 58, [0.02, 0.14, 0.98, 0.86]);
    },
    labels: [['foam/Sheet 1', 'Sheet 1', 'on the floor', 'top'], ['foam/Sheet 2', 'Sheet 2', 'room for the eyecups', 'top'], ['foam/Sheet 3', 'Sheet 3', 'carries the goggle', 'top'], ['foam/Sheet 4', 'Sheet 4', 'round the eyepieces', 'top'],
      ['foam/Sheet 5', 'Sheet 5', 'round the pods', 'bottom'], ['foam/Sheet 6', 'Sheet 6', 'round the housing', 'bottom'], ['foam/Sheet 7', 'Sheet 7', 'round the mount', 'bottom'], ['foam/Lid, lower sheet', 'The lid', 'turned over', 'bottom']],
  },
];

let stage;
/** Draw one of them on that canvas. Returns the names of parts that can't be seen. */
export async function drawCase(id, canvas, svg) {
  if (!stage) {
    stage = new Stage(canvas, { over: 1.5 });
    await stage.load('/viewer/goggle.glb');
    await stage.load('/viewer/case-foam.glb', 'case');
  }
  const v = CASES.find((q) => q.id === id), [w, h] = v.size;
  for (const e of [canvas, svg]) { e.style.width = `${w}px`; e.style.height = `${h}px`; }
  svg.setAttribute('width', w); svg.setAttribute('height', h);
  stage.resize(w, h); stage.reset(); v.set(stage); stage.render();
  const items = v.labels.map(([pattern, title, note, side]) => ({ parts: stage.pick(pattern).filter((p) => p.show > 0), title, note, side }));
  return annotate(stage, svg, items, { size: v.text ?? 32, layout: v.layout }).map((q) => q.title);
}
