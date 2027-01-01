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
    [['camera/Dowel pin 1.5*'], [0, 9, 0]],
    [['camera/O-ring 21 x 1*'], [0, 14, 0]],
    [['camera/Low-light lens*'], [0, 38, 0]],
    [['camera/Camera nut'], [0, 50, 0]],
    [['camera/O-ring 20 x 1*'], [0, 59, 0]],
    [['camera/Camera window cap'], [0, 68, 0]],
    [['camera/Camera window, *'], [0, 80, 0]],
  ],
  pod: [
    [['pod/Eyecup'], [0, -110, 0]],
    [['pod/Eyepiece front ring'], [0, -97, 0]],
    [['pod/Cover glass*'], [0, -88, 0]],
    [['pod/Front films*'], [0, -82.5, 0]],
    [['pod/Lens 1*'], [0, -77, 0]],
    [['pod/Lens 2*'], [0, -63, 0]],
    [['pod/Rear films*'], [0, -56, 0]],
    [['pod/Lens cell'], [0, -40, 0]],
    [['pod/O-ring 33 x 1*'], [0, -14, 0]],
    [['pod/Stop line*'], [0, -7, 0]],
    [['pod/Lens 3*'], [0, -30, 0]],
    [['pod/Field lens*'], [0, -21, 0]],
    [['pod/Set screw M2.5*'], [0, -16, 0]],
    [['pod/Drag pellet*'], [0, -7, 0]],
    [['pod/Drag spring*'], [0, -10, 0]],
    [['pod/Screen*'], [0, 20, 0]],
    [['pod/Display carrier'], [0, 33, 0]],
    [['pod/Thermal pad*'], [0, 42, 0]],
    [['pod/Board D*'], [0, 52, 0]],
    [['pod/Screw M1.6 x 8*'], [0, 66, 0]],
    [['pod/O-ring 41 x 1*'], [0, 73, 0]],
    [['pod/Drying bag*'], [0, 78, 0]],
    [['pod/Pod cover', 'pod/Silicone strip*'], [0, 84, 0]],
    [['pod/Screw M1.6 x 3*'], [0, 98, 0]],
  ],
  head: [
    [['head/Copper braid*'], [0, 0, 8]],
    [['head/O-ring 19 x 1, mount bridge'], [0, 0, 15]],
    [['head/Mount bridge'], [0, 0, 34]],
    [['head/Screw M2.5 x 6, low head'], [0, 0, 52]],
    [['head/Dovetail*'], [0, 0, 56]],
    [['head/Shoe screw*'], [0, 0, 74]],
    // the socket goes into the bridge's head from the front, its nut and the plug come from behind, a cap closes the front
    [['head/Battery socket, *', 'head/Battery wires*'], [0, 44, 34]],
    [['head/O-ring 12 x 1*'], [0, 64, 34]],
    [['head/Socket chamber cap'], [0, 74, 34]],
    [['head/Ring nut*'], [0, -22, 34]],
    [['head/Battery plug*', 'head/Battery cable, *'], [0, -44, 34]],
    [['head/Spring, holds*:left'], [7, 0, 34]],
    [['head/Spring, holds*:right'], [-7, 0, 34]],
    [['head/Lens flap*:left'], [20, 0, 34]],
    [['head/Near lens*'], [20, 0, 48]],
    [['head/Lens flap*:right'], [-20, 0, 34]],
    [['head/Shoulder screw*:left'], [50, 0, 34]],
    [['head/Shoulder screw*:right'], [-50, 0, 34]],
    [['head/Dowel pin 2*'], [0, 0, 14]],
    [['head/Pod carrier'], [0, 0, 32]],
    [['head/Screw M2.5 x 8, countersunk', 'head/Screw M3 x 8, cylinder head'], [0, 0, 54]],
    [['head/Eye-spacing pin*:left'], [44, 0, 32]],
    [['head/Eye-spacing pin*:right'], [-44, 0, 32]],
    [['head/Flood light window*'], [0, 40, 0]],
    [['head/Flood light board*', 'head/Infrared LED*:low'], [0, 16, -20]],
    [['head/Spot light board*', 'head/Infrared LED*:high'], [0, 30, 0]],
    [['head/Spot light barrel'], [0, 42, 0]],
    [['head/Spot lens*'], [0, 62, 0]],
    [['head/O-ring 21 x 1*'], [0, 14, 0]],
    [['head/Thermal window, *'], [0, 26, 0]],
    [['head/Thermal window ring'], [0, 42, 0]],
    [['head/Thermal core*', 'head/Thermal lens*', 'head/Core connector*'], [0, -88, 0]],
    [['head/O-ring 20*'], [0, -52, 0]],
    [['head/Board C, thermal flex', 'head/DF40C-80DS receptacle'], [0, -108, 0]],
    [['camera/*'], [0, -112, 0]],
    // nut, window and cap go on from the front, after the module has come in from behind
    [['camera/O-ring 21 x 1*'], [0, 12, 0]],
    [['camera/Camera nut'], [0, 132, 0]],
    [['camera/O-ring 20 x 1*'], [0, 141, 0]],
    [['camera/Camera window cap'], [0, 150, 0]],
    [['camera/Camera window, *'], [0, 162, 0]],
    [['head/Camera flex'], [0, -138, 0]],
    [['head/Thermal pad, thermal core*'], [0, -154, 0]],
    [['head/O-ring 66*'], [0, -160, 0]],
    [['head/Rear cover'], [0, -174, 0]],
    [['head/Screw M1.6 x 3, countersunk, rear cover', 'head/Sealing screw M2 x 4, rear cover'], [0, -188, 0]],
    [['head/Thermal pad, board A*'], [0, 0, -18]],
    [['head/Board A, main'], [0, 0, -46]],
    [['head/Screw M2 x 4, low Torx head'], [0, 0, -62]],
    [['head/Flat cable*'], [14, 0, -36]],
    [['head/Pod cable, *'], [0, 0, -70]],
    [['head/Magnetic foil*'], [0, 0, -76]],
    [['head/Pod cable frame screw*, housing'], [0, -34, -52]],
    [['head/Pod cable frame:far'], [0, -20, -52]],
    [['head/Pod cable seal*:far'], [0, -6, -52]],
    [['head/Pod cable boot'], [0, -34, -70]],
    [['head/Pod cable seal*:near'], [0, -48, -84]],
    [['head/Pod cable frame:near'], [0, -34, -84]],
    [['head/Pod cable frame screw*, pod'], [0, -20, -84]],
    [['head/O-ring 72 x 1*'], [0, 0, -84]],
    [['head/Drying bag, *'], [0, 0, -88]],
    [['head/Bottom cover'], [0, 0, -94]],
    [['head/Sealing screw M2 x 9.5*', 'head/Sealing screw M2 x 4, purge*'], [0, 0, -110]],
    [['head/Thermal pad, board F*'], [22, 0, 0]],
    [['head/Silicone bead*'], [32, 0, -12]],
    [['head/Light wires*'], [42, 0, -10]],
    [['head/Board F*'], [42, 0, 0]],
    [['head/Screw M1.6 x 3, pan head'], [54, 0, 0]],
    [['head/Screw M1.6 x 3, countersunk, key plate'], [63, 0, 0]],
    [['head/Key plate'], [70, 0, 0]],
    [['head/Key'], [79, 0, 0]],
    [['head/O-ring 29 x 1*'], [86, 0, 0]],
    [['head/Button lid'], [95, 0, 0]],
    [['head/Screw M1.6 x 3, countersunk, button lid'], [110, 0, 0]],
  ],
  pack: [
    [['pack/Thermal pad*'], [0, 5, 0]],
    [['pack/Board E*'], [0, 36, 0]],
    [['pack/Screw M2 x 4, low Torx head', 'pack/Screw M1.6 x 4, pan head'], [0, 46, 0]],
    [['pack/Battery wires*'], [0, 36, 0]],
    [['pack/Battery socket*'], [0, 0, -26]],
    [['pack/O-ring 12 x 1*'], [0, 0, -38]],
    [['pack/Socket chamber cap'], [0, 0, -46]],
    [['pack/Ring nut*'], [0, 0, 14]],
    [['pack/Battery plug*', 'pack/Battery cable, *'], [0, 0, 34]],
    [['pack/Silicone foam*'], [0, 56, 14]],
    [['pack/Cell *'], [0, 74, 0]],
    [['pack/Battery wire, *'], [0, 74, 0]],
    [['pack/Insulating board*:upper'], [0, 74, 14]],
    [['pack/Insulating board*:lower'], [0, 74, -14]],
    [['pack/Nickel strip*:upper'], [0, 74, 26]],
    [['pack/Nickel strip*:lower'], [0, 74, -26]],
    [['pack/Mica paper, disc*'], [0, 74, 36]],
    [['pack/Drying bag*'], [0, 14, 0]],
    [['pack/Fibre paper*'], [0, 92, 0]],
    [['pack/Mica paper, sleeve*'], [0, 108, 0]],
    [['pack/O-ring 26 x 1*'], [0, 0, 14]],
    [['pack/Blow-out plate'], [0, 0, 24]],
    [['pack/O-ring 108 x 1*'], [0, 134, 0]],
    [['pack/Battery lid'], [0, 150, 0]],
    [['pack/Umbrella valve*'], [0, 166, 0]],
    [['pack/Wire cloth*'], [0, 172, 0]],
    [['pack/Vent cover'], [0, 178, 0]],
    [['pack/Screw M2 x 6, cylinder head'], [0, 172, 0]],
    [['pack/O-ring 16 x 1*'], [0, 0, -11]],
    [['pack/Charging cap*'], [0, 0, -21]],
  ],
};

/** Move the parts of a unit by a share of their way. The pack stands turned round, so its moves are too. */
export function apart(stage, unit, share = 1) {
  const round = unit === 'pack' ? -1 : 1;
  for (const [names, [x, f, z]] of APART[unit]) stage.move(stage.pick(names), P(round * x * share, round * f * share, z * share));
}

/** The whole goggle at once: the pods go down from their carrier and outwards, and open along their own axis. */
export function apartAll(stage, share = 1) {
  apart(stage, 'head', share); apart(stage, 'pod', share);
  for (const [side, way] of [['left', 1], ['right', -1]]) stage.move(stage.parts.filter((p) => p.unit === 'pod' && p.side === side), P(70 * way * share, -30 * share, -84 * share));
}

/** Every board and what runs between them. */
export const ELECTRONICS = ['*/Board *', '*/*flex*', '*/DF40C*', '*/Core connector*', '*/Pod cable, *', '*/Battery cable*', '*/Battery plug*', '*/Battery socket, *', '*/Ring nut*', '*/Battery wire*', '*/Flat cable*', '*/Light wires*', '*/*light board*', '*/Infrared LED*', '*/Image sensor*', '*/Screen*'];
/** The same of the goggle alone. */
export const wired = (stage) => { const own = new Set(goggle(stage)); return stage.pick(ELECTRONICS).filter((p) => own.has(p)); };
export const HULL = ['head/Sensor housing', 'head/Rear cover', 'head/Bottom cover', 'head/Button lid', 'pod/Pod body', 'pod/Pod cover'];
/** What keeps water out: every O-ring and window, and what seals the cables. */
export const SEALS = ['*/O-ring*', '*/Camera window, *', '*/Thermal window, *', '*/Flood light window*', '*/Spot lens*', '*/Cover glass*', '*/Pod cable boot', '*/Pod cable seal*', '*/Silicone bead*', '*/Key', '*/Umbrella valve*'];

/** Close the flaps before the low-light lenses by a share of their way: they turn forwards and down about their screws in the mount bridge. */
export function flaps(stage, share) {
  for (const [names, way] of FLAP.ways) for (const p of stage.pick(names)) stage.turn([p], P(0, FLAP.f, FLAP.z), P(1, 0, 0), way * share);
}
const FLAP = { f: 92.5, z: 17.5, ways: [[['head/Lens flap for*', 'head/Near lens*'], 265], [['head/Lens flap with*'], 266.5]] };        // as in goggle.fs: FLAP where the housing now is, and FLAP_OPEN
