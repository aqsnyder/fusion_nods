// What the wearer's right eye sees when aiming a rifle through a red dot sight: calculated, not a photograph. Used by draw.html.
//
// The rifle and its sight (docs/viewer/rifle.glb) are drawn from many places in the low-light lens's pupil and averaged: so they are as blurred
// as the lens, focused far away, blurs them, and the sight's rim lets as much of the scene past as it really does. It is calculated for every
// pair of binned camera pixels, 0.69 mrad, and shown a little smaller. Field, trees and boar are made up; the boar stands at 60 m, and its outline is as coarse as the thermal picture.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const PIXEL = 2 * 2.9 / 8450, WIDE = 2 * Math.tan(36 * Math.PI / 180), HIGH = 2 * Math.tan(22.7 * Math.PI / 180);     // two 2.9 um pixels behind the 8.45 mm lens; the picture is 72 x 45 degrees
const W = Math.round(WIDE / PIXEL), H = Math.round(HIGH / PIXEL), SHOWN = 1500 / W, TIMES = 5, GAP = 14;
const FAR = 60, EYES = 1.5, AIM = [0.52, 0.42];                       // metres to the boar, height of the lens above the ground, and where the dot stands on the boar
const BOAR = [[0, .33], [.03, .4], [.12, .46], [.22, .56], [.25, .69], [.31, .64], [.36, .68], [.5, .8], [.68, .85], [.9, .82], [1.1, .75], [1.25, .65], [1.33, .52], [1.38, .36], [1.36, .35], [1.32, .44], [1.31, .3], [1.28, .16], [1.29, 0], [1.2, 0],
  [1.18, .16], [1.1, .27], [.95, .27], [.72, .23], [.62, .2], [.6, 0], [.52, 0], [.5, .18], [.46, .22], [.44, .02], [.37, .02], [.38, .24], [.28, .26], [.16, .25], [.06, .27]];

const mix = (a, b, t) => a + (b - a) * t, step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (x, y) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = step(0, 1, x - i), v = step(0, 1, y - j); return mix(mix(hash(i, j), hash(i + 1, j), u), mix(hash(i, j + 1), hash(i + 1, j + 1), u), v); };
/** Noise of several sizes, those finer than a pixel left out. */
const rough = (x, y, finest, sizes) => { let sum = 0, all = 0; for (const s of sizes) { const w = Math.sqrt(s) * step(s, s * 0.35, finest); sum += w * (noise(x / s + 7 * s, y / s - 3 * s) - 0.5); all += Math.sqrt(s); } return sum / all; };

/** The scene without the rifle, 0 to 1, in a direction given as angles from the sight's axis. */
function scene(right, up) {
  const level = up - (EYES - AIM[1]) / FAR;                           // the rifle points a little down
  const line = 0.03 + 0.045 * noise(right * 9 + 40, 3) + 0.022 * noise(right * 55, 8) + 0.012 * noise(right * 190, 5) + 0.006 * noise(right * 500, 2);
  let g;
  if (level > line) {
    g = mix(0.13, 0.055, step(0, 0.45, level)) + 0.03 * rough(right * 3, level * 9, 0, [1, 0.5]);
    const i = Math.floor(right / 0.03), j = Math.floor(level / 0.03), s = hash(i, j * 3 + 1);                    // a star in some fields of the sky
    if (s > 0.72) g += (s - 0.7) * 3 * Math.exp(-((right / 0.03 - i - 0.2 - 0.6 * hash(j, i)) ** 2 + (level / 0.03 - j - 0.2 - 0.6 * hash(i, j)) ** 2) / 0.0007) * step(0.05, 0.15, level);
  } else if (level > -0.006) g = 0.29 + 0.62 * rough(right * 260, level * 200, 0.1, [9, 4, 2, 1]) - 0.15 * step(0.02, -0.006, level);
  else {
    const d = EYES / -level, x = d * right, fine = d * d * PIXEL / EYES;
    g = 0.46 + 0.62 * rough(x, d, fine * 0.7, [14, 5, 2, 0.8, 0.3, 0.12, 0.05]) + 0.1 * step(60, 160, d);
  }
  for (const [at, wide, top, seed] of [[-0.5, 0.17, 0.62, 5], [0.66, 0.2, 0.5, 9]]) {      // two trees nearer by
    const u = (right - at) / wide, trunk = Math.abs(right - at - 0.02 * Math.sin(level * 9)) < 0.016 * (1.5 - level) && level > -0.075 && level < 0.3;
    if (trunk) g = 0.17 + 0.12 * noise(right * 300, level * 40);
    const crown = 1 - u * u - ((level - top * 0.62) / (top * 0.52)) ** 2 + 1.5 * rough(right * 60, level * 60, 0, [5, 2.5, 1.2, 0.6, 0.3]);
    if (crown > 0.1) g = mix(g, 0.33 + 0.95 * rough(right * 170 + seed, level * 170, 0.1, [7, 3.5, 1.7, 0.8, 0.4]) - 0.12 * step(0.9, 0.1, crown), step(0.1, 0.2, crown));
  }
  return g;
}

/** How much of each picture element an outline covers. */
function covered(points, w, h, place) {
  const c = new OffscreenCanvas(w, h), q = c.getContext('2d', { willReadFrequently: true });
  q.beginPath(); points.forEach((p, i) => q[i ? 'lineTo' : 'moveTo'](...place(p))); q.closePath(); q.fill();
  const a = q.getImageData(0, 0, w, h).data;
  return Float32Array.from({ length: w * h }, (_, i) => a[4 * i + 3] / 255);
}

/** The picture, in two parts side by side: all of it, and its middle enlarged. source: rifle.glb. */
export async function throughSight(source) {
  const gltf = await new GLTFLoader().loadAsync(source), aim = gltf.scene.userData, [nod, , yaw] = aim.held.map((d) => d * Math.PI / 180);
  const three = new THREE.Scene(), at = (x, f, z) => new THREE.Vector3(x, z, f).multiplyScalar(0.001);
  three.add(gltf.scene, new THREE.HemisphereLight(0xffffff, 0x777777, 1.1));
  const moon = new THREE.DirectionalLight(0xffffff, 1.3); moon.position.set(0.6, 1, -0.7); three.add(moon);
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false); renderer.setClearColor(0, 0); renderer.toneMapping = THREE.NoToneMapping;
  const camera = new THREE.PerspectiveCamera(2 * Math.atan(HIGH / 2) * 180 / Math.PI, W / H, 0.002, 5), lens = at(...aim.camera);
  // straight ahead of the goggle and up from it, in the rifle's axes. The lean to the side turns the picture and the world alike: left out
  const ahead = new THREE.Vector3(-Math.sin(yaw) * Math.cos(nod), -Math.sin(nod), Math.cos(yaw) * Math.cos(nod)), across = new THREE.Vector3(-Math.cos(yaw), 0, -Math.sin(yaw)), up = across.clone().cross(ahead);
  camera.up.copy(up);
  const near = new Float32Array(W * H), hides = new Float32Array(W * H), shot = new Uint8Array(W * H * 4), gl = renderer.getContext(), MANY = 160;
  for (let k = 0; k < MANY; k++) {
    const r = aim.pupil * 0.001 * Math.sqrt((k + 0.5) / MANY), a = k * 2.399963;
    camera.position.copy(lens).addScaledVector(across, r * Math.cos(a)).addScaledVector(up, r * Math.sin(a));
    camera.lookAt(camera.position.clone().add(ahead));
    renderer.render(three, camera);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, shot);
    for (let y = 0; y < H; y++) for (let x = 0, i = (H - 1 - y) * W * 4, o = y * W; x < W; x++, i += 4, o++) { near[o] += shot[i + 1]; hides[o] += shot[i + 3]; }       // premultiplied
  }
  const grey = new Float32Array(W * H), way = new THREE.Vector3(), middle = [0, 0];
  const eye = (x, y) => way.copy(ahead).addScaledVector(across, (x + 0.5 - W / 2) * PIXEL).addScaledVector(up, (H / 2 - y - 0.5) * PIXEL).normalize();       // direction of a pixel
  // where the sight's axis is in the picture
  middle[0] = W / 2 + across.z / ahead.z / PIXEL; middle[1] = H / 2 - up.z / ahead.z / PIXEL;
  const spot = ([x, y]) => [middle[0] + (AIM[0] - x) * -1 / FAR / PIXEL, middle[1] - (y - AIM[1]) / FAR / PIXEL];
  const boar = covered(BOAR, W, H, spot);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const o = y * W + x; eye(x, y);
    const world = mix(scene(Math.atan2(-way.x, way.z), Math.asin(way.y)), 0.15, boar[o]);
    // the sight's ring of 68 and its dot of 1 minute of angle, behind its window
    const r = Math.hypot(x + 0.5 - middle[0], y + 0.5 - middle[1]) * PIXEL * 3437.75, line = Math.max(Math.exp(-((r - 34) ** 2) / 6), Math.exp(-r * r / 9));
    grey[o] = mix(world * 1.45, 1.6, line) * (1 - hides[o] / 255 / MANY) + near[o] / 255 / MANY * 0.4;
  }
  const picture = new OffscreenCanvas(W, H), q = picture.getContext('2d'), image = q.createImageData(W, H);
  let seed = 1;
  const chance = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const bell = () => Math.sqrt(-2 * Math.log(chance() + 1e-9)) * Math.cos(2 * Math.PI * chance());
  // the thermal picture has 1.3 mrad pixels: the outline follows the boar no finer
  const cell = 0.0013 / PIXEL, tw = Math.ceil(W / cell), th = Math.ceil(H / cell), heat = covered(BOAR, tw, th, (p) => spot(p).map((c) => c / cell)), at2 = (x, y) => heat[Math.min(th - 1, Math.max(0, y)) * tw + Math.min(tw - 1, Math.max(0, x))];
  const soft = (x, y) => { let s = 0; for (const [a, b, w] of [[0, 0, 4], [1, 0, 2], [-1, 0, 2], [0, 1, 2], [0, -1, 2], [1, 1, 1], [1, -1, 1], [-1, 1, 1], [-1, -1, 1]]) s += w * at2(x + a, y + b); return s / 16; };
  const warm = (x, y) => { const u = x / cell - 0.5, v = y / cell - 0.5, i = Math.floor(u), j = Math.floor(v); return mix(mix(soft(i, j), soft(i + 1, j), u - i), mix(soft(i, j + 1), soft(i + 1, j + 1), u - i), v - j); };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const o = y * W + x, light = Math.max(0, grey[o] + (0.012 + 0.05 * Math.sqrt(Math.max(0, grey[o]))) * bell()), v = 255 * Math.min(1, light) ** 0.8;
    let c = [v * 0.97, v, v * 0.98];
    if (Math.abs(x - middle[0]) < 40 && Math.abs(y - middle[1]) < 40) {
      const m = warm(x + 0.5, y + 0.5), slope = Math.hypot(warm(x + 1, y + 0.5) - warm(x, y + 0.5), warm(x + 0.5, y + 1) - warm(x + 0.5, y));
      const edge = slope > 0.01 ? step(1.1, 0.35, Math.abs(m - 0.2) / slope) : 0;
      c = c.map((k, i) => mix(k, [255, 138, 26][i], edge));
    }
    image.data.set([...c, 255], 4 * o);
  }
  q.putImageData(image, 0, 0);
  const out = document.createElement('canvas'), wide = Math.round(W * SHOWN), side = Math.floor(H * SHOWN / TIMES), part = side / SHOWN;
  out.width = wide + GAP + side * TIMES; out.height = side * TIMES;
  const d = out.getContext('2d');
  d.fillStyle = '#fff'; d.fillRect(0, 0, out.width, out.height);
  d.imageSmoothingQuality = 'high';
  d.drawImage(picture, 0, 0, wide, H * SHOWN);
  d.drawImage(picture, middle[0] - part / 2, middle[1] - part / 2, part, part, wide + GAP, 0, side * TIMES, side * TIMES);
  d.strokeStyle = '#ffffffb0'; d.lineWidth = 2; d.strokeRect(middle[0] * SHOWN - side / 2, middle[1] * SHOWN - side / 2, side, side);
  const say = (text, x, y, size, colour) => { d.font = `600 ${size}px Inter, system-ui, sans-serif`; d.lineWidth = size / 5; d.strokeStyle = '#000000c0'; d.lineJoin = 'round'; d.strokeText(text, x, y); d.fillStyle = colour; d.fillText(text, x, y); };
  say('What the right eye sees: 72 x 45 degrees', 24, 46, 28, '#fff');
  say('The middle, five times larger', wide + GAP + 24, 46, 28, '#fff');
  say('AIM', 24, out.height - 28, 22, '#ffb454'); say('HEAT: OUTLINE', 84, out.height - 28, 22, '#ffb454'); say('84 %', wide - 90, out.height - 28, 22, '#ffb454');
  renderer.dispose();
  return out;
}
