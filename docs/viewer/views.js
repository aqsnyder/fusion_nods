// What the exploded views show, from where, and the names beside it. The viewer page and the pictures (mechanical/views/draw.mjs) use
// this file; how far the parts move is in moves.js.
//
// A pattern names parts as stage.js does: unit/name:where. Part numbers, counts and types come from the model itself, so a label can't
// disagree with it.
import { P } from './stage.js';
import { apart, apartAll, flaps, goggle, HULL, SEALS, wired } from './moves.js';
import { flip, helmet } from './worn.js';
import { hold, rifle } from './aiming.js';

const units = (stage, ...names) => stage.parts.filter((p) => names.some((n) => { const [unit, side] = n.split(':'); return p.unit === unit && (!side || p.side === side); }));
/** Show these parts alone. */
export function only(stage, parts) { stage.fade(stage.parts, 0); stage.fade(parts, 1); return parts; }
/** All of it: goggle, battery pack, helmet and the head that wears them. */
const worn = (stage) => [...goggle(stage), ...units(stage, 'pack'), ...helmet(stage)];
const fasteners = /^(Screw|Set screw|Shoe screw|Eye-spacing pin|Drag pellet|Drag spring)/;

/**
 * The labelled pictures. set() puts the parts in place and looks at them; labels are [pattern, title, note]: without a title the
 * part's own name stands there. The note gets the part number and the count in front. text is the height of the letters, 30 if not given.
 */
export const STILLS = [
  {
    id: 'cover', title: 'The goggle taken apart, without names', size: [2700, 2100],
    set(s) { const p = goggle(s); only(s, p); apartAll(s); s.frame(p, 36, 20, [0.02, 0.07, 0.98, 0.95]); },
    labels: [],
  },
  {
    id: 'goggle', title: 'The whole goggle apart', size: [2700, 1560],
    set(s) { const p = goggle(s); only(s, p); apartAll(s); s.frame(p, 36, 22, [0.13, 0.085, 0.87, 0.95]); },
    labels: [
      ['head/Dovetail*', 'Mount shoe', 'fits the Wilcox G24'], ['head/Sensor housing', 'Sensor housing', 'one piece of aluminium'], ['head/Thermal core*', 'Thermal core', 'Boson+ 640'], ['camera/Camera cell', 'Camera module', 'low light, with board B'],
      ['head/Board C, thermal flex', 'Board C, thermal flex'], ['head/Camera flex', 'Camera flex'], ['head/Rear cover', 'Rear cover'], ['head/Board F, *', 'Board F', 'buttons, light drivers'], ['head/Button lid', 'Button lid'],
      ['head/Spot light board*', 'Spot light board', '858 nm LED'], ['head/Flood light board*', 'Flood light board', '858 nm LED'], ['head/Battery plug*', 'Battery plug', 'pulls off'], ['head/Socket chamber cap', 'Chamber cap', 'before the socket'], ['head/Board A, main', 'Board A, main board'], ['head/Pod cable, *', 'Pod cable', '30 micro-coax'],
      ['head/Bottom cover', 'Bottom cover'], ['head/Mount bridge', 'Mount bridge'], ['head/Lens flap with*', 'Lens flap', '1.5 mm hole'], ['head/Near lens*', 'Near lens', 'for hands and maps'], ['head/Thermal window, *', 'Thermal window', 'germanium'], ['camera/Camera window, *', 'Camera window', 'sapphire'], ['head/Pod cable boot', 'Cable boot', 'silicone'], ['head/Pod carrier', 'Pod carrier', 'holds both pods'], ['head/Eye-spacing pin*', 'Eye-spacing pin'], ['pod/Pod cover', 'Pod cover'], ['pod/Board D*', 'Board D', 'screen supplies'], ['pod/Display carrier', 'Display carrier'], ['pod/Screen, 1.03*', 'Screen', '2560 x 2560'], ['pod/Pod body', 'Pod body'],
      ['pod/Lens cell', 'Lens cell'], ['pod/Lens 1*', 'Pancake lens', 'three lenses'], ['pod/Eyecup', 'Eyecup'],
    ],
  },
  {
    id: 'camera', title: 'Camera module, one ahead of each eye', size: [2600, 1080], layout: 'rows',
    set(s) { const p = only(s, units(s, 'camera:left')); apart(s, 'camera'); s.thread(p.filter((q) => fasteners.test(q.name))); s.frame(p, 62, 16, [0.06, 0.17, 0.95, 0.83]); },
    labels: [
      ['camera/Camera window cap', 'Window cap', 'comes off by hand'], ['camera/Camera window, *', 'Camera window', 'sapphire, 1 mm'], ['camera/O-ring 20*', 'O-ring 20 x 1', 'seals the window'], ['camera/Camera nut', 'Camera nut', 'from the front of the housing'], ['camera/Low-light lens*', 'Low-light lens', '8.45 mm f/1.0'],
      ['camera/O-ring 21*', 'O-ring 21 x 1', 'seals the module in the housing'], ['camera/Dowel pin*', 'Dowel pin 1.5 x 4', 'keeps it from turning'], ['camera/Camera cell', 'Camera cell'], ['camera/Insul*', 'Insulating film', '0.1 mm, keeps the cell off the board'], ['camera/Image sensor*', 'Image sensor', 'Sony IMX585'],
      ['camera/Board B*', 'Board B'], ['camera/Screw*', 'Screw M1.6 x 4'],
    ],
  },
  {
    id: 'pod', title: 'Display pod, one for each eye', size: [2900, 1240], layout: 'rows', text: 26,
    set(s) { const p = only(s, units(s, 'pod:left')); apart(s, 'pod'); s.thread(p.filter((q) => fasteners.test(q.name))); s.frame(p, 60, 18, [0.05, 0.15, 0.96, 0.85]); },
    labels: [
      ['pod/Screw M1.6 x 3*', 'Screw M1.6 x 3'], ['pod/Pod cover', 'Pod cover'], ['pod/Drying bag*', 'Drying bag', 'on the cover'], ['pod/O-ring 41*', 'O-ring 41 x 1'], ['pod/Screw M1.6 x 8*', 'Screw M1.6 x 8'], ['pod/Board D*', 'Board D', 'screen supplies'], ['pod/Thermal pad*', 'Thermal pad 0.8'], ['pod/Display carrier', 'Display carrier', 'heat sink'],
      ['pod/Screen tail', 'Screen tail'], ['pod/Screen, 1.03*', 'Micro-OLED screen', '1.03 inch'], ['pod/Pod body', 'Pod body'], ['pod/Set screw*', 'Drag screw'], ['pod/Drag pellet*', 'Nylon and rubber', 'give the slide its drag'], ['pod/O-ring 33*', 'O-ring 33 x 1', 'seals the cell'], ['pod/Stop line*', 'Stop line', 'nylon', 'bottom'],
      ['pod/Field lens ret*', 'Retaining ring'], ['pod/Lens 3*', 'Lens 3', 'field lens'], ['pod/Lens cell', 'Lens cell', 'turns to focus'], ['pod/Rear films*', 'Rear films', 'second polariser'], ['pod/Lens 2*', 'Lens 2'], ['pod/Lens 1*', 'Lens 1', 'half mirror'], ['pod/Front films*', 'Front films', 'polarisers'], ['pod/Cover glass*', 'Cover glass'],
      ['pod/Eyepiece front ring', 'Front ring'], ['pod/Eyecup', 'Eyecup'],
    ],
  },
  {
    id: 'head', title: 'Sensor head, every part', size: [2900, 2700], text: 24,
    set(s) { const p = only(s, units(s, 'head', 'camera')); apart(s, 'head'); s.thread(p.filter((q) => fasteners.test(q.name) && q.unit === 'head')); s.frame(p, 36, 24, [0.11, 0.03, 0.89, 0.97]); },
    labels: [
      ['head/Shoe screw*', 'Shoe screw'], ['head/Dovetail*', 'Mount shoe', 'Wilcox dovetail'], ['head/Mount bridge', 'Mount bridge'], ['head/Screw M2.5 x 6*', 'Screw M2.5 x 6'], ['head/Lens flap with*', 'Lens flap', '1.5 mm hole'], ['head/Near lens*', 'Near lens', 'in flap FN-141'], ['head/Shoulder screw*', 'Shoulder screw 4 x 20'], ['head/Spring, holds*', 'Flap spring'],
      ['head/Pod carrier', 'Pod carrier', 'holds both pods'], ['head/Dowel pin*', 'Dowel pin 2 x 6'], ['head/Screw M2.5 x 8*', 'Screw M2.5 x 8'], ['head/Screw M3 x 8*', 'Screw M3 x 8'], ['head/Eye-spacing pin*', 'Eye-spacing pin'], ['head/Sensor housing', 'Sensor housing'],
      ['camera/Camera window cap', 'Window cap'], ['camera/Camera window, *', 'Camera window', 'sapphire'], ['camera/O-ring 20*', 'O-ring 20 x 1'], ['camera/Camera nut', 'Camera nut'], ['head/Thermal window ring', 'Threaded ring'], ['head/Thermal window, *', 'Thermal window', 'germanium, 3 mm'], ['head/O-ring 21*', 'O-ring 21 x 1'],
      ['head/Spot lens*', 'Spot lens'], ['head/Spot light barrel', 'Spot light barrel'], ['head/Spot light board*', 'Spot light board', '858 nm LED'],
      ['head/Flood light window*', 'Flood light window', 'sapphire'], ['head/Flood light board*', 'Flood light board', '858 nm LED'], ['head/Battery plug*', 'Battery plug', 'angled, on its cable'], ['head/O-ring 19 x 1, mount bridge', 'O-ring 19 x 1', 'bridge on housing'],
      ['head/Ring nut*', 'Ring nut', 'of the socket'], ['head/Socket chamber cap', 'Chamber cap', 'before the socket'], ['head/O-ring 12*', 'O-ring 12 x 1'], ['head/Battery socket, *', 'Battery socket', '4 contacts'], ['head/Battery wires*', 'Battery wires', 'to J1 on A'],
      ['head/Thermal pad, board A*', 'Thermal pads', 'for the hot chips'], ['head/Board A, main', 'Board A, main board'], ['head/Screw M2 x 4, low Torx*', 'Screw M2 x 4', 'for board A'], ['head/Copper braid*', 'Copper braid', 'grounds the bridge'], ['head/Pod cable, *', 'Pod cable', '30 micro-coax'],
      ['head/Magnetic foil*', 'Magnetic foil', 'against a radio\'s waves'], ['head/Pod cable boot', 'Cable boot', 'silicone'], ['head/Pod cable frame', 'Clamping frame', 'aluminium'], ['head/Pod cable seal*', 'Silicone filling', 'second barrier'], ['head/Pod cable frame screw*', 'Screw M1.6 x 3', 'for the frames'],
      ['head/O-ring 72*', 'O-ring 72 x 1'], ['head/Drying bag*', 'Drying bag', 'on the cover'], ['head/Bottom cover', 'Bottom cover'], ['head/Sealing screw M2 x 9.5*', 'Sealing screw M2 x 9.5'], ['head/Sealing screw M2 x 4, purge*', 'Sealing screw M2 x 4', 'closes the test port'],
      ['head/O-ring 20*', 'O-ring 20 x 1.5'], ['head/Thermal core*', 'Thermal core', 'Boson+ 640'], ['head/Board C, thermal flex', 'Board C, thermal flex'], ['camera/Camera cell', 'Camera module', 'with board B'], ['camera/O-ring 21*', 'O-ring 21 x 1'], ['head/Camera flex', 'Camera flex'],
      ['head/Thermal pad, thermal core*', 'Thermal pad 0.7', 'for the core'], ['head/O-ring 66*', 'O-ring 66 x 1'], ['head/Rear cover', 'Rear cover'], ['head/Screw M1.6 x 3, countersunk, rear*', 'Screw M1.6 x 3', 'and two sealing screws M2'], ['head/Thermal pad, board F*', 'Thermal pad 2.4'], ['head/Board F, *', 'Board F', 'buttons, light drivers'], ['head/Screw M1.6 x 3, pan*', 'Screw M1.6 x 3'],
      ['head/Flat cable*', 'Flat cable, 20 way'], ['head/Light wires*', 'Light wires'], ['head/Silicone bead*', 'Silicone bead', 'keeps damp out'], ['head/Key plate', 'Key plate', 'stops the keys'], ['head/Key', 'Key', 'silicone'], ['head/O-ring 29*', 'O-ring 29 x 1'], ['head/Button lid', 'Button lid'], ['head/Screw M1.6 x 3, countersunk, button*', 'Screw M1.6 x 3'],
    ],
  },
  {
    id: 'plug', title: 'The battery plug, and its socket inside the mount bridge', size: [2500, 1500],
    set(s) {
      const row = s.pick('head/Battery *', 'head/Ring nut*', 'head/O-ring 12*', 'head/Socket chamber cap', 'head/O-ring 19 x 1, mount bridge');
      const metal = s.pick('head/Mount bridge', 'head/Sensor housing', 'head/Dovetail*', 'head/Pod carrier', 'head/Rear cover'), board = s.pick('head/Board A, main');
      only(s, [...row, ...metal, ...board]);
      s.move(s.pick('head/Battery plug*', 'head/Battery cable, *'), P(0, -30, 0));
      s.move(s.pick('head/O-ring 12*'), P(0, 10, 0));
      s.move(s.pick('head/Socket chamber cap'), P(0, 22, 0));
      s.cut(P(-1, 0, 0), 0.1, metal);
      s.frame([...row, ...s.pick('head/Mount bridge', 'head/Dovetail*')], -78, 12, [0.2, 0.05, 0.755, 0.93], 6);
    },
    labels: [
      ['head/Battery cable, *', 'Battery cable', 'to the pack', 'left'], ['head/Battery plug, moulded*', 'Battery plug', 'angled, pulls straight off', 'left'], ['head/Ring nut*', 'Ring nut', 'holds the socket', 'left'], ['head/Pod carrier', 'Pod carrier', '', 'left'], ['head/Sensor housing', 'Sensor housing', '', 'left'],
      ['head/Dovetail*', 'Mount shoe', '', 'right'], ['head/Battery socket, *', 'Battery socket', 'sealed without the plug too', 'right'], ['head/O-ring 12*', 'O-ring 12 x 1', '', 'right'], ['head/Socket chamber cap', 'Chamber cap', 'the way to the wires', 'right'], ['head/Mount bridge', 'Mount bridge', 'hollow', 'right'],
      ['head/O-ring 19 x 1, mount bridge', 'O-ring 19 x 1', '', 'right'], ['head/Battery wires*', 'Battery wires', 'to J1 on board A', 'right'], ['head/Board A, main/J1', 'A: J1', undefined, 'right'],
    ],
  },
  {
    id: 'electronics', title: 'The electronics in place', size: [2600, 1400],
    set(s) {
      only(s, [...wired(s), ...s.pick('head/Thermal core*', 'head/Thermal lens*')]);
      const hull = s.pick(HULL);
      s.fade(hull, 0.1, true);
      s.frame([...hull, ...s.pick('head/Battery plug*', 'head/Battery cable*')], 30, 28, [0.17, 0.03, 0.84, 0.97]);
    },
    labels: [
      ['head/Battery plug*', 'Battery plug', 'on the pack\'s cable'], ['camera/Board B*', 'Board B', 'low-light camera', 'left'], ['head/Board A, main/J1', 'J1, battery', undefined, 'left'], ['head/Board A, main/J2', 'J2, USB-C', undefined, 'left'],
      ['head/Flood light board*', 'Flood light board', '858 nm LED', 'left'], ['head/Board A, main/U1', 'U1, FPGA', '{type}, fuses the pictures', 'left'], ['head/Board A, main/U2', 'U2, memory', '{type}', 'left'], ['head/Board A, main', 'Board A, main board', '92.4 x 24 mm, 12 layers', 'left'],
      ['head/Thermal core*', 'Thermal core', 'Boson+ 640', 'right'], ['head/Spot light board*', 'Spot light board', '858 nm LED', 'right'], ['head/Camera flex', 'Camera flex', '39 way, from B to A', 'right'], ['head/Board F, *', 'Board F', 'buttons and light drivers', 'right'], ['head/Flat cable*', 'Flat cable', '20 way, from A to F', 'right'],
      ['head/Board A, main/U4', 'U4, microcontroller', undefined, 'left'], ['pod/Board D*', 'Board D', 'screen supplies', 'right'], ['pod/Board D*/J1', 'J1, pod cable', '{type}, 30 micro-coax', 'right'],
    ],
  },
  {
    id: 'cables', title: 'The same from below, housing taken away: what plugs in where', size: [2600, 1700],
    set(s) { const p = only(s, [...wired(s), ...s.pick('head/Thermal core*', 'head/Thermal lens*')]); s.frame(p, 40, -25, [0.16, 0.03, 0.8, 0.97]); },
    labels: [
      ['head/Board A, main/J2', 'A: J2, USB-C', undefined, 'left'], ['head/Board A, main/J5', 'A: J5, right screen', 'to J1 on board D', 'left'], ['head/Board A, main/J7', 'A: J7, right camera', 'to J1 on board B', 'left'], ['head/Board A, main/J8', 'A: J8, thermal core', 'to the core\'s 80 pin plug', 'left'],
      ['head/Board A, main/J4', 'A: J4, left screen', 'to J1 on board D', 'right'], ['head/Board A, main/J6', 'A: J6, left camera', 'to J1 on board B', 'right'], ['head/Flat cable*', 'Flat cable', 'from J3 on A to J1 on F', 'right'], ['head/Pod cable, *', 'Pod cable', '30 micro-coax', 'right'],
      ['pod/Screen tail', 'Screen tail', 'folded over', 'right'], ['pod/Board D*/J2', 'D: J2, screen', undefined, 'right'], ['pod/Board D*/J1', 'D: J1, pod cable', undefined, 'right'], ['head/Battery wires*', 'Battery wires', 'to J1 on A, top side', 'left'], ['head/Battery plug*', 'Battery plug', '', 'left'], ['head/Board F, *', 'Board F', '', 'right'],
      ['pod/Board D*', 'Board D', '', 'left'], ['head/Light wires*', 'Light wires', 'J2 on F to the three lights', 'right'],
    ],
  },
  {
    id: 'connections', title: 'Boards and cables pulled apart', size: [2600, 1800],
    set(s) {
      const p = only(s, [...wired(s), ...s.pick('head/Thermal core*', 'head/Thermal lens*')]);
      const way = (names, x, f, z) => s.move(s.pick(names), P(x, f, z));
      way(['camera/Board B*', 'camera/Image sensor*'], 0, -30, 46);
      way(['head/Camera flex'], 0, -28, 8);
      way(['head/Thermal core*', 'head/Thermal lens*', 'head/Core connector*'], 0, 6, 44);
      way(['head/Board C, thermal flex', 'head/DF40C*'], 0, -30, 22);
      way(['head/Pod cable, *'], 0, 0, -22);
      way(['pod/Board D*', 'pod/Screen*'], 0, -16, -80);
      way(['head/Flat cable*'], 16, 0, 14);
      way(['head/Board F*', 'head/Light wires*'], 44, 0, 14);
      way(['head/Battery wires*', 'head/Battery socket, *', 'head/Ring nut*'], -30, 0, 26);
      way(['head/Battery plug*', 'head/Battery cable*'], -30, -30, 26);
      way(['head/Flood light board*', 'head/Infrared LED*:low'], 0, 22, -8);
      way(['head/Spot light board*', 'head/Infrared LED*:high'], 34, 10, 71);
      s.thread([mates(s, 'head/Board A, main/J6', 'head/Camera flex:left'), mates(s, 'head/Board A, main/J7', 'head/Camera flex:right'), mates(s, 'camera/Board B*/J1:left', 'head/Camera flex:left'),
        mates(s, 'camera/Board B*/J1:right', 'head/Camera flex:right'), mates(s, 'head/Board A, main/J8', 'head/Board C, thermal flex'), mates(s, 'head/Core connector*', 'head/Board C, thermal flex'),
        mates(s, 'head/Board A, main/J4', 'head/Pod cable, *:left'), mates(s, 'head/Board A, main/J5', 'head/Pod cable, *:right'), mates(s, 'pod/Board D*/J1:left', 'head/Pod cable, *:left'), mates(s, 'pod/Board D*/J1:right', 'head/Pod cable, *:right'),
        mates(s, 'head/Board A, main/J3', 'head/Flat cable*'), mates(s, 'head/Board F, */J1', 'head/Flat cable*'), mates(s, 'head/Board A, main/J1', 'head/Battery wires*')], { colour: '#c2410c', width: 2.4 });
      s.frame(p, 32, 26, [0.165, 0.03, 0.785, 0.97]);
    },
    labels: [
      ['head/Battery plug*', 'Battery plug', 'to the pack'], ['head/Battery socket, *', 'Battery socket', 'its wires go into J1 on A'], ['camera/Board B*', 'Board B'], ['head/Camera flex', 'Camera flex', 'J1 on B to J6 and J7 on A'], ['head/Board C, thermal flex', 'Board C, thermal flex', 'core to J8 on A'], ['head/Thermal core*', 'Thermal core'],
      ['head/Board A, main', 'Board A'], ['head/Board A, main/J3', 'A: J3', ''], ['head/Board A, main/J1', 'A: J1', ''], ['head/Flat cable*', 'Flat cable', 'J3 on A to J1 on F'], ['head/Board F, *', 'Board F'], ['head/Light wires*', 'Light wires', 'J2 on F to the lights'],
      ['head/Pod cable, *', 'Pod cable', 'J4 and J5 on A to J1 on D'], ['pod/Board D*', 'Board D'], ['pod/Screen, 1.03*', 'Screen'], ['head/Flood light board*', 'Flood light board'], ['head/Spot light board*', 'Spot light board'], ['camera/Image sensor*', 'Image sensor'],
    ],
  },
  {
    id: 'cut-eye', title: 'Cut through the left camera and the left eye', size: [2500, 1560],
    set(s) {
      const p = only(s, units(s, 'head', 'camera', 'pod:left'));
      s.cut(P(1, 0, 0), 31.6, p.filter((q) => !/^Eye-spacing pin/.test(q.name)));
      s.frame(p.filter((q) => !/^Battery (cable|plug)/.test(q.name)), 90, 0, [0.17, 0.05, 0.83, 0.95], 4);
    },
    labels: [
      ['camera/Camera window, *:left', 'Camera window', 'sapphire', 'left'], ['camera/Camera window cap:left', 'Window cap', '', 'left'], ['camera/Low-light lens*:left', 'Low-light lens', '8.45 mm f/1.0', 'left'], ['camera/O-ring 21*:left', 'O-ring', '', 'left'], ['camera/Camera cell:left', 'Camera cell', '', 'right'], ['camera/Image sensor*:left', 'Image sensor', '', 'right'], ['camera/Board B*:left', 'Board B', '', 'right'], ['head/Camera flex:left', 'Camera flex', '', 'right'],
      ['head/Lens flap*:left', 'Lens flap', 'open', 'left'], ['head/Near lens*', 'Near lens', 'in the open flap', 'right'], ['head/Board A, main', 'Board A', '', 'left'], ['head/Sensor housing', 'Sensor housing', '', 'left'], ['head/Rear cover', 'Rear cover', '', 'right'], ['head/Bottom cover', 'Bottom cover', '', 'left'], ['head/Pod cable boot:left', 'Cable boot', 'silicone', 'left'], ['pod/Pod cover', 'Pod cover', '', 'left'], ['pod/Board D*', 'Board D', '', 'left'], ['pod/Display carrier', 'Display carrier', '', 'left'],
      ['pod/Screen, 1.03*', 'Screen', '', 'left'], ['pod/Lens 3*', 'Lens 3', '', 'right'], ['pod/Lens 2*', 'Lens 2', '', 'right'], ['pod/Lens 1*', 'Lens 1', '', 'right'], ['pod/Cover glass*', 'Cover glass', '', 'right'], ['pod/Eyepiece front ring', 'Front ring', '', 'right'], ['pod/O-ring 33*', 'O-ring', '', 'right'], ['pod/Lens cell', 'Lens cell', '', 'right'], ['pod/Eyecup', 'Eyecup', '', 'right'],
    ],
  },
  {
    id: 'cut-cable', title: 'Where a pod cable leaves the housing: a silicone boot, closed at both ends', size: [2400, 1100],
    set(s) {
      const p = only(s, units(s, 'head', 'camera', 'pod:left'));
      s.fade([...units(s, 'camera'), ...s.pick('pod/Lens*', 'pod/Front films*', 'pod/Rear films*', 'pod/Cover glass*', 'pod/Field lens*', 'pod/Eyecup', 'pod/Eyepiece front ring', 'pod/Stop line*', 'pod/O-ring 33*', 'head/Camera flex', 'head/Lens flap*', 'head/Near lens*', 'head/Shoulder screw*', 'head/Spring*', 'head/Battery wires*', 'head/Mount bridge', 'head/Dovetail*', 'head/Shoe screw*')], 0);
      s.cut(P(1, 0, 0), 32.2, p.filter((q) => !/^Eye-spacing pin/.test(q.name)));
      s.frame(s.pick('head/Bottom cover', 'head/Pod cable boot:left', 'pod/Pod cover:left', 'pod/Board D*:left'), 90, 0, [0.28, 0.16, 0.7, 0.93], 4);
    },
    labels: [
      ['head/Pod cable boot:left', 'Cable boot', 'silicone, bends with the pod', 'left'], ['head/Pod cable seal*:far', 'Silicone filling', 'round the cable\'s 30 wires', 'left'], ['head/Pod cable frame:far', 'Clamping frame', 'on the housing', 'left'], ['head/Pod cable frame:near', 'Clamping frame', 'on the pod', 'right'], ['head/Pod cable seal*:near', 'Silicone filling', '', 'right'],
      ['head/Pod cable, *:left', 'Pod cable', '30 micro-coax', 'right'], ['head/Magnetic foil*:left', 'Magnetic foil', 'against a radio\'s waves', 'left'], ['head/Bottom cover', 'Bottom cover', '', 'left'], ['head/Sensor housing', 'Sensor housing', '', 'left'], ['pod/Pod cover', 'Pod cover', '', 'right'], ['pod/Board D*', 'Board D', '', 'right'], ['head/Board A, main', 'Board A', '', 'left'],
    ],
  },
  {
    id: 'seals', title: 'What keeps the water out: every O-ring, window and cable seal', size: [2700, 1240],
    set(s) {
      const own = goggle(s), wet = s.pick(SEALS).filter((p) => own.includes(p));
      only(s, wet);
      s.fade(s.pick(HULL, 'head/Pod carrier', 'head/Mount bridge', 'pod/Lens cell'), 0.1, true);
      s.glow(wet, '#e8590c', 0.55);
      s.frame(s.pick(HULL, 'head/Mount bridge'), 34, 16, [0.17, 0.03, 0.83, 0.92]);
    },
    labels: [
      ['head/Thermal window, *', 'Thermal window', 'germanium, 3 mm', 'left'], ['head/O-ring 21*', 'O-ring 21 x 1', 'thermal window', 'left'], ['camera/Camera window, *', 'Camera window', 'sapphire, 1 mm', 'left'], ['camera/O-ring 20*', 'O-ring 20 x 1', 'camera window', 'left'], ['camera/O-ring 21*', 'O-ring 21 x 1', 'camera in the housing', 'left'],
      ['head/Flood light window*', 'Flood light window', 'sapphire, bonded', 'left'], ['head/O-ring 12*', 'O-ring 12 x 1', 'before the battery socket', 'left'], ['head/O-ring 19 x 1, mount bridge', 'O-ring 19 x 1', 'under the mount bridge', 'right'], ['head/O-ring 72*', 'O-ring 72 x 1', 'bottom cover', 'left'], ['head/O-ring 66*', 'O-ring 66 x 1', 'rear cover', 'right'], ['head/O-ring 20*', 'O-ring 20 x 1.5', 'thermal lens, second barrier', 'right'],
      ['head/O-ring 29*', 'O-ring 29 x 1', 'button lid', 'right'], ['head/Key', 'Key', 'silicone', 'right'], ['head/Pod cable boot', 'Cable boot', 'silicone', 'right'], ['head/Pod cable seal*', 'Silicone filling', 'both ends of each boot', 'right'], ['pod/O-ring 41*', 'O-ring 41 x 1', 'pod cover', 'left'], ['pod/O-ring 33*', 'O-ring 33 x 1', 'lens cell, turns with it', 'right'],
      ['head/Spot lens*', 'Spot lens', 'bonded', 'right'],
    ],
  },
  {
    id: 'cut-core', title: 'Cut through the middle: thermal core, its flex and the main board', size: [2600, 1460],
    set(s) {
      const p = only(s, units(s, 'head'));
      s.fade(s.pick('head/Battery plug*', 'head/Battery cable*', 'head/Pod cable*'), 0);
      s.cut(P(1, 0, 0), 0.4, p);
      s.frame(p.filter((q) => !/Eye-spacing/.test(q.name)), 90, 0, [0.18, 0.05, 0.82, 0.95], 4);
    },
    labels: [
      ['head/Dovetail*', 'Mount shoe', '', 'left'], ['head/Socket chamber cap', 'Chamber cap', '', 'left'], ['head/Battery socket, *', 'Battery socket', 'its wires run down the arm', 'right'], ['head/Thermal window, *', 'Thermal window', 'germanium, 3 mm', 'left'], ['head/Thermal window ring', 'Threaded ring', '', 'left'], ['head/O-ring 21*', 'O-ring 21 x 1', '', 'left'], ['head/Thermal lens*', 'The core\'s lens', '', 'left'], ['head/O-ring 20*', 'O-ring 20 x 1.5', '', 'left'], ['head/Thermal core*', 'Thermal core', 'Boson+ 640'], ['head/Core connector*', 'Core\'s plug', '80 pins', 'right'], ['head/DF40C*', 'Receptacle', 'Hirose DF40C', 'right'],
      ['head/Board C, thermal flex', 'Board C, thermal flex', '', 'right'], ['head/Rear cover', 'Rear cover', '', 'right'], ['head/Mount bridge', 'Mount bridge', '', 'left'], ['head/Pod carrier', 'Pod carrier', 'holds both pods', 'right'], ['head/Sensor housing', 'Sensor housing', 'cools the chips', 'left'], ['head/Thermal pad, board A, FPGA*', 'Thermal pad', '', 'left'], ['head/Board A, main/U1', 'FPGA', undefined, 'left'], ['head/Board A, main', 'Board A', '', 'left'],
      ['head/Board A, main/J8', 'A: J8', '', 'right'], ['head/Bottom cover', 'Bottom cover', '', 'left'],
    ],
  },
  {
    id: 'cut-bay', title: 'Cut across the main board: every hot chip presses on the housing through a soft pad', size: [2600, 1500],
    set(s) {
      const p = only(s, units(s, 'head', 'camera')), [u1] = s.pick('head/Board A, main/U1');
      s.fade(s.pick('head/Battery plug*', 'head/Battery cable*', 'head/Battery wires*', 'head/Pod cable*', 'head/Dovetail*', 'head/Shoe screw*', 'head/Lens flap*', 'head/Near lens*', 'head/Shoulder screw*', 'head/Spring, holds*'), 0);
      s.cut(P(0, 1, 0), u1.centre.z, p);
      s.frame(s.pick('head/Sensor housing', 'head/Bottom cover', 'head/Button lid', 'head/Mount bridge'), 0, 0, [0.03, 0.17, 0.97, 0.83], 4);
    },
    layout: 'rows',
    labels: [
      ['head/Board A, main/U1', 'U1, FPGA', undefined, 'bottom'], ['head/Board A, main/U2', 'U2, memory', undefined, 'bottom'], ['head/Board A, main/U7', 'U7, converter', undefined, 'bottom'], ['head/Board A, main/U9', 'U9, converter', undefined, 'bottom'], ['head/Thermal pad, board A, FPGA*', 'Thermal pad', '', 'top'], ['head/Sensor housing', 'Sensor housing', '', 'top'],
      ['head/Thermal core*', 'Thermal core', '', 'top'], ['camera/Camera cell', 'Camera cell', '', 'top'], ['head/Bottom cover', 'Bottom cover', '', 'bottom'], ['head/Board A, main', 'Board A', '', 'bottom'], ['head/Board F, *', 'Board F', '', 'top'], ['head/Button lid', 'Button lid', '', 'top'],
    ],
  },
  {
    id: 'wearing', title: 'The goggle on its wearer, without names', size: [1700, 1900],
    set(s) { const p = only(s, worn(s)); s.frame(p, -24, 5, [0.03, 0.02, 0.93, 0.98]); },
    labels: [],
  },
  {
    id: 'worn', title: 'The goggle as it is worn', size: [2500, 1700],
    set(s) { const p = only(s, worn(s)); s.frame(p, -40, 12, [0.15, 0.02, 0.8, 0.98]); },
    labels: [
      ['helmet/Helmet shell', 'Helmet', 'Ops-Core FAST SF, size L', 'left'], ['helmet/Front plate', 'Front plate', 'the shroud', 'right'], ['mount/Mount plate', 'Helmet mount', 'Wilcox L4 G24', 'right'], ['arm/Mount receiver', 'Its receiver', 'takes the goggle\'s shoe', 'right'],
      ['head/Mount bridge', 'Mount bridge', '', 'right'], ['head/Thermal window, *', 'Thermal camera', 'behind germanium', 'right'], ['camera/Camera window, *:right', 'Low-light camera', 'behind sapphire', 'right'], ['head/Sensor housing', 'Sensor housing', '', 'right'],
      ['head/Battery plug*', 'Battery plug', 'under the mount', 'right'], ['cable/Battery cable*', 'Battery cable', 'loose at the hinge', 'right'], ['helmet/Battery cable*', 'Battery cable', 'over the helmet', 'left'], ['helmet/Cable clip', 'Cable clip', '', 'left'], ['pack/Battery lid', 'Battery pack', 'on hook and loop', 'left'],
      ['pod/Pod body:right', 'Display pod', 'one for each eye', 'right'],
    ],
  },
  {
    id: 'worn-up', title: 'Flipped up, out of the wearer\'s sight', size: [2500, 1400],
    set(s) { const p = only(s, worn(s)); flip(s, s.worn.flip); s.frame(p, -58, 8, [0.17, 0.02, 0.8, 0.98]); },
    labels: [
      ['mount/Mount plate', 'Helmet mount', 'its hinge turns 130 degrees', 'right'], ['arm/Mount arm', 'Mount arm', '', 'right'], ['cable/Battery cable*', 'Battery cable', 'bends along', 'right'], ['pod/Eyecup:right', 'Eyecup', '', 'right'], ['head/Pod carrier', 'Pod carrier', '', 'right'],
      ['head/Sensor housing', 'Sensor housing', '', 'right'], ['helmet/Helmet shell', 'Helmet', 'Ops-Core FAST SF, size L', 'left'], ['pack/Battery lid', 'Battery pack', '', 'left'], ['helmet/Accessory rail*:right', 'Rail', '', 'left'], ['helmet/Battery cable*', 'Battery cable', 'under three clips', 'left'],
    ],
  },
  {
    id: 'cut-worn', title: 'Cut through the left eye: where it sits, and the room to the helmet', size: [2600, 1700],
    set(s) {
      const p = only(s, worn(s)), x = 31.6;
      s.cut(P(1, 0, 0), x, p.filter((q) => !/^Eye-spacing pin/.test(q.name)));
      s.frame([...helmet(s, ['arm']), ...goggle(s), ...s.pick('wearer/Eye')], 90, 0, [0.2, 0.09, 0.84, 0.93], 4);
      s.thread([[P(x + 0.1, 0, 0), P(x + 0.1, 38, 0)], [P(x + 0.1, 97, 0), P(x + 0.1, 150, 0)]], { colour: '#c2410c', width: 3.2 });
    },
    labels: [
      ['wearer/Eye:left', 'Eye', '20 mm from the first lens', 'right'], ['pod/Eyecup:left', 'Eyecup', '', 'right'], ['pod/Lens 1*:left', 'Pancake lens', '', 'left'], ['pod/Screen, 1.03*:left', 'Screen', '', 'left'], ['camera/Low-light lens*:left', 'Low-light lens', 'in line with the eye', 'left'], ['camera/Image sensor*:left', 'Image sensor', '', 'left'],
      ['helmet/Edge trim', 'Brim', '', 'right'], ['helmet/Helmet shell', 'Helmet shell', '', 'right'], ['helmet/Pad, front', 'Pad', '', 'right'], ['wearer/Head', 'Head', 'NIOSH medium', 'right'], ['head/Pod carrier', 'Pod carrier', '', 'left'],
      ['mount/Mount plate', 'Helmet mount', 'Wilcox L4 G24', 'left'], ['arm/Mount receiver', 'Receiver', '', 'left'], ['head/Mount bridge', 'Mount bridge', '', 'left'], ['head/Dovetail*', 'Mount shoe', '', 'left'],
    ],
  },
  {
    id: 'aim', title: 'Behind a red dot sight, cut through the right eye', size: [2600, 1240],
    set(s) {
      const own = goggle(s), p = only(s, [...own, ...s.pick('wearer/Eye:right'), ...rifle(s)]), [x, f, z] = s.aim.camera;
      s.cut(P(-1, 0, 0), -x, p.filter((q) => q.unit !== 'rifle' && !/^Eye-spacing pin/.test(q.name)));
      s.frame([...own, ...s.pick('sight/*', 'wearer/Eye:right', 'rifle/Receiver', 'rifle/Buffer tube')], -90, 0, [0.16, 0.06, 0.86, 0.96], 4);
      s.thread([[P(x - 20, f, z), P(x - 20, 306, z)], [P(x - 20, 0, 0), P(x - 20, 306, 0)]], { colour: '#c2410c', width: 3.2 });
    },
    labels: [
      ['camera/Low-light lens*:right', 'Low-light lens', 'sees along the sight\'s axis', 'left'], ['wearer/Eye:right', 'Eye', '83 mm behind it', 'left'], ['pod/Screen, 1.03*:right', 'Screen', 'shows what the lens sees', 'left'],
      ['sight/Holographic sight', 'Red dot sight', '2.91 in above the rail', 'right'], ['sight/Riser', 'Riser, keeps the head up', '', 'right'], ['rifle/Handguard', 'Rail', '', 'right'], ['rifle/Buffer tube', 'Stock', '', 'left'],
    ],
  },
  {
    id: 'aiming', title: 'Aiming a rifle through a red dot sight', size: [2500, 1560],
    set(s) { const p = only(s, [...worn(s), ...rifle(s)]); hold(s); s.frame([...worn(s), ...s.pick('sight/*', 'rifle/Receiver', 'rifle/Stock')], -56, 12, [0.12, 0.02, 0.8, 0.98]); },
    labels: [
      ['sight/Holographic sight', 'Red dot sight', 'on a 2.91 in mount', 'right'], ['camera/Low-light lens*:right', 'Low-light camera', 'looks through the sight', 'right'], ['head/Thermal window, *', 'Thermal camera', 'looks past the sight', 'right'],
      ['pod/Pod body:right', 'Display pod', '', 'left'], ['rifle/Stock', 'Stock', 'against the cheek', 'left'], ['helmet/Helmet shell', 'Helmet', '', 'left'],
    ],
  },
  {
    id: 'flaps', title: 'Both lens flaps closed: the small hole for iron sights, the near lens for hands and maps', size: [2400, 1060],
    set(s) { const p = only(s, goggle(s)); flaps(s, 1); s.frame(p, 24, 14, [0.17, 0.02, 0.83, 0.93]); },
    labels: [
      ['head/Near lens*', 'Near lens', 'sharp at 45 cm', 'right'], ['head/Lens flap with*', 'Lens flap', 'a 1.5 mm hole', 'left'], ['head/Shoulder screw*:right', 'Shoulder screw', 'the pivot', 'left'], ['head/Thermal window, *', 'Thermal window', 'stays open', 'right'], ['head/Mount bridge', 'Mount bridge', '', 'right'],
    ],
  },
  {
    id: 'pack', title: 'Battery pack, on the back of the helmet', size: [2600, 1400], text: 28,
    set(s) { const p = only(s, units(s, 'pack')); apart(s, 'pack'); s.thread(p.filter((q) => fasteners.test(q.name))); s.frame(p, 238, -18, [0.16, 0.05, 0.84, 0.94]); },
    labels: [
      ['pack/Screw M2 x 6*', 'Screw M2 x 6'], ['pack/Battery lid', 'Lid', 'aluminium'], ['pack/O-ring 108*', 'O-ring 108 x 1'], ['pack/Vent cover', 'Vent cover'], ['pack/Wire cloth*', 'Wire cloth', 'keeps sand out'], ['pack/Umbrella valve*', 'Umbrella valve', 'air out, no water in'], ['pack/Cell *', 'Cell 21700', 'Molicel P50B'], ['pack/Nickel strip*', 'Nickel strip', 'welded on'], ['pack/Insulating board*', 'Insulating board', 'mica'], ['pack/Mica paper, sleeve*', 'Sleeve', 'mica paper'], ['pack/Mica paper, disc*', 'Disc over the vent', 'mica paper'], ['pack/Fibre paper*', 'Fibre paper', 'between the cells'], ['pack/Drying bag*', 'Drying bag'], ['pack/Blow-out plate', 'Blow-out plate', 'if a cell fails'], ['pack/O-ring 26*', 'O-ring 26 x 1'], ['pack/Silicone foam*', 'Silicone foam', 'holds the cells down'], ['pack/Battery wire, *', 'Cell wires', 'to board E'], ['pack/Battery wires, pack', 'Socket\'s wires', 'to board E'], ['pack/Board E*', 'Board E', 'charger, protection, gauge'],
      ['pack/Battery plug*', 'Battery plug', 'on the cable to the goggle'], ['pack/Ring nut*', 'Ring nut'], ['pack/Battery socket*', 'Battery socket', 'as on the goggle'], ['pack/O-ring 12*', 'O-ring 12 x 1'], ['pack/Socket chamber cap', 'Chamber cap'], ['pack/Screw M2 x 4*', 'Screw M2 x 4'], ['pack/Screw M1.6 x 4*', 'Screw M1.6 x 4'], ['pack/Thermal pad*', 'Thermal pad', 'for the charger'], ['pack/Battery tray', 'Tray', 'aluminium'], ['pack/Charging cap*', 'Charging cap', 'USB-C under it'], ['pack/O-ring 16*', 'O-ring 16 x 1'],
    ],
  },
];

/** The way from a connector to the place on a pulled-out cable that plugs into it. */
const mates = (s, connector, cable) => { const [c] = s.pick(connector), [w] = s.pick(cable); return [c.centre.clone().add(c.offset), c.centre.clone().add(w.offset)]; };

/** Labels with the numbers and counts of the parts they name, counting what the picture shows. */
export function labelsOf(stage, still) {
  return still.labels.map(([pattern, title, note, side]) => {
    const component = [pattern].flat()[0].split('/').length > 2;
    const parts = stage.pick(pattern).filter((p) => p.show > 0 && (component || !p.of)), first = parts[0];
    if (!first) return { parts: [], title: title ?? pattern, note };
    // what is drawn as two bodies (a lens and its front face) is still one part
    const bodies = new Set(parts.map((p) => p.name)).size > 1 && !/Thermal pad/.test(first.name) ? parts.filter((p) => p.name === first.name).length : parts.length;
    return { parts, title: (bodies > 1 ? `${bodies} x ` : '') + (title ?? first.name), note: component ? (note ?? '{type}').replace('{type}', first.mpn ?? '') : [first.number, note].filter(Boolean).join(', '), side };
  });
}
