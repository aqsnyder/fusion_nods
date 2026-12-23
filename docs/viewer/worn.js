// The goggle as it is worn: a head, the helmet and its mount from helmet.glb. The goggle turns up about the mount's hinge, the loose end of
// the battery cable bends along, and pulses run from the battery pack over the helmet into the goggle. mechanical/helmet/ makes the file.
import * as THREE from 'three';
import { P } from './stage.js';
import { goggle } from './moves.js';

const UNITS = ['wearer', 'helmet', 'mount', 'arm', 'cable'];
/** Head, helmet, mount and the cable between goggle and pack; or some of these units. */
export const helmet = (stage, units = UNITS) => stage.parts.filter((p) => units.includes(p.unit) && UNITS.includes(p.unit));

/** Bring them onto the stage. source: as for Stage.load. */
export async function wear(stage, source) {
  await stage.load(source, 'worn');
  stage.settle = () => bend(stage, 0);
}

/** What turns with the goggle: itself and the mount's arm. */
export const turning = (stage) => [...goggle(stage), ...helmet(stage, ['arm'])];

/** Turn the goggle up about the mount's hinge, by 0 to stage.worn.flip degrees. */
export function flip(stage, degrees) {
  const [x, f, z] = stage.worn.hinge;
  stage.turn(turning(stage), P(x, f, z), P(1, 0, 0), -degrees);
  bend(stage, degrees);
}

/** Where the goggle passes on its way up, for Stage.frame: the picture then has room for it at every angle. */
export function swept(stage) {
  const [x, f, z] = stage.worn.hinge, out = [];
  for (let angle = 0; angle <= stage.worn.flip; angle += 13) for (const p of turning(stage)) { const q = { ...p, turn: null }; stage.turn([q], P(x, f, z), P(1, 0, 0), -angle); out.push(q); }
  return out;
}

/** The shape of the cable's loose end at that angle, between the shapes that mechanical/helmet/helmet.py worked out for every ten degrees. */
function bend(stage, degrees) {
  if (stage.bent === degrees) return;
  stage.bent = degrees;
  const { angles, lines, radius } = stage.worn.loose, [part] = helmet(stage, ['cable']), [mesh] = part.meshes;
  const k = Math.max(0, Math.min(angles.length - 2, angles.findLastIndex((a) => a <= degrees))), share = (degrees - angles[k]) / (angles[k + 1] - angles[k]);
  const at = lines[k].map((v, i) => v + (lines[k + 1][i] - v) * share), points = [];
  for (let i = 0; i < at.length; i += 3) points.push(P(at[i], at[i + 1], at[i + 2]));
  const shape = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), 72, radius, 16), along = shape.attributes.uv;
  shape.setAttribute('flow', new THREE.BufferAttribute(new Float32Array(along.count).map((_, i) => 1 - along.getX(i)), 1));      // from the helmet to the goggle
  mesh.geometry.dispose();
  mesh.geometry = shape;
  shape.computeBoundingBox();
  part.box.copy(shape.boundingBox); part.box.getCenter(part.centre);
  part.rim = stage.rimOf(part);
  part.flowFrom = LOOSE;
}

const LOOSE = P(0, 0, 0);          // its flow is known without looking for the end the pulses come from
/** Pulses that leave the battery pack and run over the helmet into the goggle, one every gap mm. gone: how many have left so far. */
export function power(stage, gone, { colour = '#1c7ed6', gap = 110, strength = 1 } = {}) {
  const long = stage.worn.cable, [last] = stage.pick('pack/Battery cable, *'), [over] = stage.pick('helmet/Battery cable, *'), [first] = stage.pick('head/Battery cable, *');
  let way = 0;
  for (const [part, from, length] of [[last, P(last.centre.x, last.centre.z, -200), long.pack], [over, last.centre, long.over], [helmet(stage, ['cable'])[0], LOOSE, long.loose], [first, P(-200, first.centre.z, first.centre.y), long.goggle]]) {
    stage.pulse([part], from, gone - way / gap, { colour, count: length / gap, width: 0.45, strength });
    way += length;
  }
}
