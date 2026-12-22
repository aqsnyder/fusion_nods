// How the goggle comes apart: how far each group of parts moves, and which parts are electronics or housing. The exploded views, the
// animations and the viewer page all use this file.
//
// Moves are [to the wearer's left, ahead of the eyes, up] in mm. A pattern names parts as stage.js does: unit/name:where.
import { P } from './stage.js';

/** The parts of the goggle itself, without the battery pack and without the helmet it hangs on (worn.js). */
export const goggle = (stage) => stage.parts.filter((p) => ['head', 'camera', 'pod'].includes(p.unit));

/** Moves that take a unit apart, each group along the way it is put in. */
export const APART = {
  camera: [
    [['camera/Screw M1.6 x 4, pan head'], [0, -44, 0]],
    [['camera/Board B*', 'camera/Image sensor*'], [0, -30, 0]],
    [['camera/Insulating thermal film*'], [0, -13, 0]],
    [['camera/O-ring 18 x 1'], [0, 12, 0]],
    [['camera/Low-light lens*'], [0, 34, 0]],
    [['camera/Focus ring'], [0, 48, 0]],
    [['camera/Set screw M2 x 2*'], [11, 48, 0]],
  ],
  pod: [
    [['pod/Eyecup'], [0, -92, 0]],
    [['pod/Lens 1*'], [0, -77, 0]],
    [['pod/Lens 2*'], [0, -63, 0]],
    [['pod/Lens cell'], [0, -40, 0]],
    [['pod/Lens 3*'], [0, -29, 0]],
    [['pod/Field lens*'], [0, -20, 0]],
    [['pod/Set screw M2.5*'], [0, -16, 0]],
    [['pod/Drag pellet*'], [0, -9, 0]],
    [['pod/Screen*'], [0, 20, 0]],
    [['pod/Display carrier'], [0, 33, 0]],
    [['pod/Thermal pad*'], [0, 42, 0]],
    [['pod/Board D*'], [0, 52, 0]],
    [['pod/Pod cover'], [0, 68, 0]],
    [['pod/Screw M1.6 x 12*'], [0, 84, 0]],
  ],
  head: [
    [['head/Mount bridge'], [0, 0, 24]],
    [['head/Screw M2.5 x 6, pan head'], [0, 0, 40]],
    [['head/Dovetail*'], [0, 0, 46]],
    [['head/Shoe screw*'], [0, 0, 64]],
    [['head/Flood light window*'], [0, 40, 0]],
    [['head/Flood light board*', 'head/Infrared LED*:low'], [0, 16, -20]],
    [['head/Spot light board*', 'head/Infrared LED*:high'], [0, 30, 0]],
    [['head/Spot light barrel'], [0, 42, 0]],
    [['head/Spot lens*'], [0, 62, 0]],
    [['camera/Focus ring', 'camera/Set screw M2 x 2*'], [0, 30, 0]],
    [['head/Screw M2 x 5, countersunk'], [0, 15, 0]],
    [['head/Thermal core*', 'head/Thermal lens*', 'head/Core connector*'], [0, -88, 0]],
    [['head/O-ring 20*'], [0, -52, 0]],
    [['head/Board C, thermal flex', 'head/DF40C-80DS receptacle'], [0, -108, 0]],
    [['camera/*'], [0, -112, 0]],
    [['head/Camera flex'], [0, -138, 0]],
    [['head/Thermal pad, 0.5*'], [0, -154, 0]],
    [['head/Rear cover'], [0, -172, 0]],
    [['head/Screw M1.6 x 4, countersunk'], [0, -186, 0]],
    [['head/Thermal pad, 0.7*'], [0, 0, -18]],
    [['head/Board A, main'], [0, 0, -46]],
    [['head/Screw M2 x 5, pan head'], [0, 0, -62]],
    [['head/Flat cable*'], [14, 0, -36]],
    [['head/Battery wires*'], [-14, 0, -24]],
    [['head/Battery socket, *'], [-20, 0, 0]],
    [['head/Battery socket plate'], [-34, 0, 0]],
    [['head/Ring nut*'], [-44, 0, 0]],
    [['head/Screw M1.6 x 6, countersunk, socket plate'], [-54, 0, 0]],
    [['head/Battery plug*', 'head/Battery cable, *'], [-74, 0, 0]],
    [['head/Pod cable, *'], [0, 0, -70]],
    [['head/Pod cable grommet, housing end'], [0, -30, -58]],
    [['head/Bottom cover'], [0, 0, -92]],
    [['head/Screw M1.6 x 6, countersunk', 'head/Screw M2 x 8, pan head'], [0, 0, -106]],
    [['head/USB plug*'], [0, 18, -80]],
    [['head/Thermal pad, 2.4*'], [22, 0, 0]],
    [['head/Light wires*'], [42, 0, -10]],
    [['head/Board F*'], [42, 0, 0]],
    [['head/Button cap'], [58, 0, 0]],
    [['head/Button cover'], [74, 0, 0]],
    [['head/Screw M1.6 x 6, pan head'], [90, 0, 0]],
    [['head/Dowel pin*'], [0, -58, -52]],
    [['head/Pod carrier'], [0, -58, -66]],
    [['head/Screw M2.5 x 8, countersunk'], [0, -58, -86]],
    [['head/Eye-spacing pin*:left'], [44, -58, -66]],
    [['head/Eye-spacing pin*:right'], [-44, -58, -66]],
    [['head/Pod cable grommet, pod end:left'], [0, -10, -56]],
    [['head/Pod cable grommet, pod end:right'], [0, -10, -56]],
    [['head/Pod plug:left'], [22, 0, -20]],
    [['head/Pod plug:right'], [-22, 0, -20]],
  ],
  pack: [
    [['pack/Screw M2 x 5, pan head'], [0, 34, -16]],
    [['pack/Board E*'], [0, 16, -16]],
    [['pack/USB plug*'], [0, 16, -34]],
    [['pack/Battery cable, *'], [0, 16, -16]],
    [['pack/Cable strain relief*'], [0, 0, -14]],
    [['pack/Cell *', 'pack/Nickel tab'], [0, 38, 0]],
    [['pack/Battery gasket'], [0, 62, 0]],
    [['pack/Battery lid'], [0, 76, 0]],
    [['pack/Screw M2 x 12, pan head'], [0, 98, 0]],
  ],
};

/** Move the parts of a unit by a share of their way. The pack stands turned round, so its moves are too. */
export function apart(stage, unit, share = 1) {
  const round = unit === 'pack' ? -1 : 1;
  for (const [names, [x, f, z]] of APART[unit]) stage.move(stage.pick(names), P(round * x * share, round * f * share, z * share));
}

/** The whole goggle at once: the pods go down and outwards, and open along their own axis. */
export function apartAll(stage, share = 1) {
  apart(stage, 'head', share); apart(stage, 'pod', share);
  for (const [side, way] of [['left', 1], ['right', -1]]) stage.move(stage.parts.filter((p) => p.unit === 'pod' && p.side === side), P(70 * way * share, -30 * share, -84 * share));
}

/** Every board and what runs between them. */
export const ELECTRONICS = ['*/Board *', '*/*flex*', '*/DF40C*', '*/Core connector*', '*/Pod cable, *', '*/Battery cable*', '*/Battery plug*', '*/Battery socket, *', '*/Ring nut*', '*/Battery wires*', '*/Flat cable*', '*/Light wires*', '*/*light board*', '*/Infrared LED*', '*/Image sensor*', '*/Screen*'];
/** The same of the goggle alone. */
export const wired = (stage) => { const own = new Set(goggle(stage)); return stage.pick(ELECTRONICS).filter((p) => own.has(p)); };
export const HULL = ['head/Sensor housing', 'head/Rear cover', 'head/Bottom cover', 'head/Button cover', 'pod/Pod body', 'pod/Pod cover'];
