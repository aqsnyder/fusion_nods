// A rifle with a red dot sight, held so that the worn goggle's right camera looks through the sight: rifle.glb, made by mechanical/aiming/.
import { P } from './stage.js';
import { goggle } from './moves.js';
import { helmet } from './worn.js';

/** The rifle and its sight. */
export const rifle = (stage) => stage.parts.filter((p) => p.unit === 'rifle' || p.unit === 'sight');

/** Bring it onto the stage, after the goggle and the helmet. source: as for Stage.load. What the file says about the sight is in stage.aim. */
export const shoulder = (stage, source) => stage.load(source, 'aim');

/** The head behind the rifle as a shooter holds it: tipped forward, leaned to the rifle and turned to it, about the right camera's lens. */
export function hold(stage) {
  const [nod, roll, yaw] = stage.aim.held, lens = P(...stage.aim.camera);
  const worn = [...goggle(stage), ...stage.parts.filter((p) => p.unit === 'pack'), ...helmet(stage)];
  for (const [axis, degrees] of [[P(1, 0, 0), nod], [P(0, 1, 0), roll], [P(0, 0, 1), -yaw]]) stage.turn(worn, lens, axis, degrees);
}
