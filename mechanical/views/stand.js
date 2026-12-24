// Pictures of what holds the first camera and its lens. mechanical/camera-stand/stand.py makes the pieces and docs/viewer/camera-stand.glb.
// A label is [pattern, title, note, side], as in docs/viewer/views.js.
import * as THREE from 'three';
import { annotate } from '/viewer/labels.js';
import { P, Stage } from '/viewer/stage.js';

/** A small ball on the cut, for a label to point at. */
function mark(s, name, at) {
  const part = s.addPart({ name, unit: 'mark', show: 1, ghost: false, mark: null });
  s.addMesh(part, new THREE.SphereGeometry(0.35, 20, 14).translate(...at), new THREE.MeshStandardMaterial({ color: '#c2410c' }));
  part.box = new THREE.Box3().setFromCenterAndSize(at, new THREE.Vector3(1, 1, 1)); part.centre = at.clone(); part.rim = s.rimOf(part);
}

export const STANDS = [
  {
    id: 'camera-stand', title: 'The camera on its stand, taken apart', size: [2700, 1350], layout: 'rows',
    set(s) {
      const move = (ahead, up, ...units) => s.move(s.pick(units.map((u) => `${u}/*`)), P(0, ahead, up));
      s.fade(s.pick('cable/*'), 0);
      move(-34, 0, 'camera'); move(30, 0, 'ring-2'); move(66, 0, 'lens'); move(100, 0, 'cap'); move(-60, 0, 'computer', 'straps');
      s.thread([[P(0, 6, 0), P(0, 118, 0)]]);
      s.frame(s.parts.filter((p) => p.show > 0), 58, 24, [0.055, 0.16, 0.985, 0.84]);
    },
    labels: [
      ['cap/*', 'Cap', 'for the picture without light'], ['lens/*', 'Lens', 'its thread cuts into the ring'], ['ring-2/*', 'Ring', 'through the stand into the camera\'s mount'], ['stand/*', 'Stand', 'below it a thread for a tripod'],
      ['camera/Camera\'s CS mount', 'Camera with a CS mount'], ['computer/*', 'Raspberry Pi 5 in its case'], ['straps/*', 'Straps', '20 mm, hook and loop'],
    ],
  },
  {
    id: 'camera-ring', title: 'Cut through camera, ring and lens', size: [2000, 1240],
    set(s) {
      const p = s.pick('stand/*', 'ring-2/*', 'lens/*', 'camera/*');
      s.fade(s.parts, 0); s.fade(p, 1);
      s.cut(P(1, 0, 0), 0, p);
      s.frame(s.pick('ring-2/*', 'lens/*', 'camera/*'), 90, 0, [0.24, 0.06, 0.76, 0.94], 4);
      mark(s, 'mount', P(0, -6.5, 14.3)); mark(s, 'ring', P(0, 5.5, -14.5)); mark(s, 'stand', P(0, 1.5, 17.9)); mark(s, 'sensor', P(0, -13.1, -2));
    },
    labels: [
      ['mark/mount', 'CS mount', 'of the camera', 'right'], ['mark/sensor', 'Sensor', '12.5 mm behind the mount\'s face', 'right'], ['mark/stand', 'Stand', 'clamped by the ring', 'left'],
      ['mark/ring', 'Ring', 'printed, 1"-32 thread outside', 'left'], ['lens/*', 'Lens', 'M16 thread, turned to focus', 'left'],
    ],
  },
];

let stage;
/** Draw one of them on that canvas. Returns the names of parts that can't be seen. */
export async function drawStand(id, canvas, svg) {
  if (!stage) {
    stage = new Stage(canvas, { over: 1.5 });
    await stage.load('/viewer/camera-stand.glb', 'stand');
  }
  const v = STANDS.find((q) => q.id === id), [w, h] = v.size;
  for (const e of [canvas, svg]) { e.style.width = `${w}px`; e.style.height = `${h}px`; }
  svg.setAttribute('width', w); svg.setAttribute('height', h);
  stage.resize(w, h); stage.reset(); v.set(stage); stage.render();
  const items = v.labels.map(([pattern, title, note, side]) => ({ parts: stage.pick(pattern).filter((p) => p.show > 0), title, note, side }));
  return annotate(stage, svg, items, { size: v.text ?? 32, layout: v.layout }).map((q) => q.title);
}
