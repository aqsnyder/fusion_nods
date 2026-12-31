// Pictures of the printed goggle to try on: taken apart, on the printer's bed, and on the head. mechanical/try-on/tryon.py makes the
// pieces and docs/viewer/try-on.glb. A label is [pattern, title, note, side], as in docs/viewer/views.js.
import * as THREE from 'three';
import { annotate } from '/viewer/labels.js';
import { P, Stage } from '/viewer/stage.js';
import { helmet, wear } from '/viewer/worn.js';

const GOGGLE = ['head', 'chin', 'carrier', 'bridge', 'shoe', 'plug', '* pod', '* eyecup', 'flap-*'];
const only = (s, parts) => { s.fade(s.parts, 0); s.fade(parts, 1); return parts; };
const all = (s, ...units) => s.pick(units.map((u) => `${u}/*`));

/** The piece as it lies on the bed, its middle at that place: x to the left, y away from the viewer. The file's rows are the printer's axes: x left, y back, z up. */
function lay(s, unit, x, y) {
  const [part] = s.pick(`${unit}/*`), [a, b, c] = part.lie ?? [[1, 0, 0], [0, 1, 0], [0, 0, 1]], m = new THREE.Matrix4();       // a nickel lies as it lies in the chin
  // from the stage's axes (left, up, ahead) to the printer's and back
  const row = ([i, j, k]) => [i, k, -j];
  const [px, py, pz] = [row(a), row(b), row(c)];
  m.set(...px, 0, ...pz, 0, ...py.map((v) => -v), 0, 0, 0, 0, 1);
  const box = new THREE.Box3(), v = new THREE.Vector3();
  for (const q of corners(part)) box.expandByPoint(v.copy(q).applyMatrix4(m));
  const mid = box.getCenter(new THREE.Vector3());
  part.turn = m.premultiply(new THREE.Matrix4().makeTranslation(x - mid.x, -box.min.y, y - mid.z));
  return part;
}
function corners(part) {
  const { array, count } = part.meshes[0].geometry.attributes.position, out = [];
  for (let i = 0; i < count; i++) out.push(new THREE.Vector3(array[3 * i], array[3 * i + 1], array[3 * i + 2]));
  return out;
}

const MARK = '#c2410c';
/** A small ball for a label to point at. */
function mark(s, name, at) {
  const part = s.addPart({ name, unit: 'mark', show: 1, ghost: false, mark: null });
  s.addMesh(part, new THREE.SphereGeometry(1.7, 20, 14).translate(...at), new THREE.MeshStandardMaterial({ color: MARK }));
  part.box = new THREE.Box3().setFromCenterAndSize(at, new THREE.Vector3(3, 3, 3)); part.centre = at.clone(); part.rim = s.rimOf(part);
  return part;
}

/** A line between the nearest corners of two parts, and a mark on it. */
function gap(s, name, a, b) {
  const [p, q] = [corners(a), corners(b)];
  let best = [Infinity];
  for (const u of p) for (const v of q) { const d = u.distanceToSquared(v); if (d < best[0]) best = [d, u, v]; }
  s.thread([best.slice(1)], { colour: MARK, width: 4 });
  return mark(s, name, best[1].clone().add(best[2]).multiplyScalar(0.5));
}

export const SETS = [
  {
    id: 'apart', title: 'The printed goggle taken apart', size: [2700, 2100],
    set(s) {
      const move = (v, ...units) => s.move(all(s, ...units), P(...v));
      const p = only(s, all(s, ...GOGGLE, '* day-cap', 'nickels, *', 'rods', '* screws'));
      move([0, 40, 72], 'shoe'); move([0, 40, 88], 'shoe screws');
      move([0, 40, 40], 'bridge'); move([0, 40, 58], 'bridge screws'); move([0, -2, 58], 'plug');
      move([20, 40, 30], 'flap-near'); move([-20, 40, 30], 'flap-hole');
      move([44, 40, 30], 'flap-near screws'); move([-44, 40, 30], 'flap-hole screws');
      move([0, -44, 18], 'carrier'); move([0, -44, 36], 'carrier screws'); move([112, -44, 18], 'rods');
      move([14, -98, -6], 'left pod'); move([-14, -98, -6], 'right pod'); move([14, -134, -6], 'left eyecup'); move([-14, -134, -6], 'right eyecup');
      move([14, -168, -6], 'left day-cap'); move([-14, -168, -6], 'right day-cap');
      move([14, -112, -6], 'left pod screws'); move([-14, -112, -6], 'right pod screws');
      move([0, 0, -38], 'nickels, head'); move([0, 0, -44], 'nickels, chin'); move([0, 0, -66], 'chin'); move([0, 0, -88], 'chin screws');
      s.frame(p, 36, 22, [0.16, 0.025, 0.85, 0.975]);
    },
    labels: [
      ['shoe screws/*', 'Screw M2.5 x 8', 'countersunk'], ['shoe/*', 'Mount shoe'], ['bridge screws/*', 'Screw M2.5 x 6', 'pan head'], ['bridge/*', 'Mount bridge'], ['plug/*', 'Battery plug', 'a 4.8 mm cord goes into it'],
      ['flap-near/*', 'Flap of the near lens', 'without its lens'], ['flap-hole/*', 'Flap with the 1.5 mm hole'], ['flap-* screws/*', 'Screw M3 x 25', 'the flap\'s hinge'], ['carrier screws/Screw M2.5*', 'Screw M2.5 x 8', 'countersunk'], ['carrier screws/Screw M3*', 'Screw M3 x 8', 'pan head'], ['carrier/*', 'Pod carrier'], ['rods/*', 'Steel rod 3 x 100'],
      ['* pod screws/*', 'Screw M2.5 x 6', 'holds the eye spacing'], ['* pod/*', 'Pod'], ['* eyecup/*', 'Eyecup', 'of TPU'], ['* day-cap/*', 'Cap by day', 'of TPU'], ['head/*', 'Sensor head'], ['nickels, head/*', 'US nickels', 'in the head'], ['nickels, chin/*', 'US nickels', 'in the chin'], ['chin/*', 'Chin'], ['chin screws/*', 'Screw M2.5 x 16', 'countersunk'],
    ],
  },
  {
    id: 'bed', title: 'The files as they lie on the printer\'s bed', size: [2700, 1240],
    set(s) {
      const p = [];
      const row = (y, ...pieces) => {
        const wide = pieces.reduce((t, q) => t + q[1], 0) + 16 * (pieces.length - 1);
        let x = wide / 2;
        for (const [unit, w] of pieces) { p.push(lay(s, unit, x - w / 2, y)); x -= w + 16; }
      };
      row(120, ['pack', 107], ['left pod', 49], ['right pod', 49], ['bridge', 37], ['plug', 26], ['camera-ring', 19]);
      row(56, ['head', 103], ['chin', 96], ['left eyecup', 45], ['right eyecup', 45], ['nickels, chin', 21]);
      row(0, ['carrier', 100], ['shoe', 31], ['flap-hole', 26], ['flap-near', 26], ['left day-cap', 48], ['right day-cap', 48]);
      only(s, p);
      s.frame(p, 180, 56, [0.13, 0.03, 0.87, 0.97]);
    },
    labels: [
      ['pack/*', 'pack.stl'], ['head/*', 'head.stl'], ['chin/*', 'chin.stl'], ['bridge/*', 'bridge.stl'], ['* pod/*', 'pod.stl'], ['* eyecup/*', 'eyecup.stl'], ['* day-cap/*', 'day-cap.stl'], ['shoe/*', 'shoe.stl'], ['carrier/*', 'carrier.stl'], ['plug/*', 'plug.stl'], ['flap-hole/*', 'flap-hole.stl'], ['flap-near/*', 'flap-near.stl'], ['camera-ring/*', 'camera-ring.stl'], ['nickels, chin/*', 'A US nickel', 'as a scale, 21.2 mm'],
    ],
  },
  {
    id: 'worn', title: 'What to find out on the helmet', size: [2600, 1460],
    set(s) {
      const own = all(s, ...GOGGLE, 'rods', 'pack'), p = only(s, [...own, ...helmet(s)]);
      s.frame(p, 62, 6, [0.17, 0.02, 0.75, 0.98]);
      gap(s, 'brim', s.pick('left pod/*')[0], s.pick('helmet/Edge trim')[0]);
      mark(s, 'key', P(55.4, 70.9, -5.5));
    },
    labels: [
      ['mark/brim', '1  Room to the brim', '', 'left'], ['left eyecup/*', '2  Eyecups and nose', '', 'left'], ['mount/Mount plate', '3  Height of the mount', '', 'left'], ['shoe/*', '4  Shoe in the mount', '', 'left'], ['plug/*', '5  Plug under the arm', '', 'left'],
      ['arm/Mount arm', '6  Flipping it up', '', 'left'], ['pack/*', '7  Weight, with and without the pack', '', 'right'], ['mark/key', '8  Buttons, with gloves', '', 'left'],
    ],
  },
];

let stage;
/** Draw one of them on that canvas. Returns the names of parts that can't be seen. */
export async function drawSet(id, canvas, svg) {
  if (!stage) {
    stage = new Stage(canvas, { over: 1.5 });
    await stage.load('/viewer/try-on.glb', 'set');
    await wear(stage, '/viewer/helmet.glb');
  }
  const v = SETS.find((q) => q.id === id), [w, h] = v.size;
  for (const e of [canvas, svg]) { e.style.width = `${w}px`; e.style.height = `${h}px`; }
  svg.setAttribute('width', w); svg.setAttribute('height', h);
  stage.resize(w, h); stage.reset(); v.set(stage); stage.render();
  const items = v.labels.map(([pattern, title, note, side]) => {
    const parts = stage.pick(pattern).filter((p) => p.show > 0);
    return { parts, title: (parts.length > 1 && v.id === 'apart' ? `${parts.length} x ` : '') + title + (v.id === 'bed' && parts.length > 1 ? `, print ${parts.length}` : ''), note, side };
  });
  return annotate(stage, svg, items, { size: v.text ?? 32, layout: v.layout }).map((q) => q.title);
}
