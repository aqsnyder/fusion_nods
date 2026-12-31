// The goggle on a stage: loads goggle.glb, moves its parts, draws them with outlines like a technical drawing, and says where each
// part is in the picture. The viewer page, the exploded views and the animations all draw with this file.
//
// Lengths are millimetres. Places are written (x, f, z) as in the CAD scripts: x to the wearer's left, f ahead of the eyes, z up.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

export const P = (x, f, z) => new THREE.Vector3(x, z, f);

// board components that stay parts of their own, to be named, lit up or picked; the others are drawn as one piece per board
const OWN = /^(U|J|SW|F|L|Y|X|BT|D)\d+$/;
// parts that carry something from one end to the other; a pulse can run along them
// small parts throw no shadow: hanging in the air of an exploded view, it would look like a stain
const SMALL = /^(Screw|Set screw|Shoe screw|Drag pellet|Drag spring)/;
const CARRIES = /flex$|^Pod cable, |^Battery cable, |^Battery wire|^Light wires|^Flat cable|^Screen tail/;

const CLIP_HEAD = `
uniform vec4 uPlane; uniform float uCut; uniform vec4 uGlow; uniform vec4 uPulse; uniform vec3 uPulseColour;
varying vec3 vAt; varying float vFlow;`;

function patch(material, shared, own) {
  // cut open at a plane, lit up, or with pulses running along it
  material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, own);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float flow; varying vec3 vAt; varying float vFlow;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz; vFlow = flow;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>' + CLIP_HEAD)
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (uCut > 0.5 && dot(vAt, uPlane.xyz) > uPlane.w) discard;')
      .replace('#include <opaque_fragment>', `
        float run = fract(vFlow * uPulse.y - uPulse.x);
        float pulse = uPulse.w * smoothstep(1.0 - uPulse.z, 1.0, run);
        outgoingLight = mix(outgoingLight, uPulseColour, clamp(pulse, 0.0, 1.0));
        outgoingLight = mix(outgoingLight, uGlow.rgb, uGlow.a);
        #include <opaque_fragment>`);
  };
  material.customProgramCacheKey = () => 'goggle';
  return material;
}

const G_VERTEX = `
varying vec3 vN; varying vec3 vAt; varying float vZ;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0); vAt = w.xyz;
  vec4 m = viewMatrix * w; vZ = -m.z; vN = normalMatrix * normal;
  gl_Position = projectionMatrix * m;
}`;
// normal, depth and number of the part
const G_FRAGMENT = `
uniform vec4 uPlane; uniform float uCut; uniform float uId;
varying vec3 vN; varying vec3 vAt; varying float vZ;
void main() {
  if (uCut > 0.5 && dot(vAt, uPlane.xyz) > uPlane.w) discard;
  vec3 n = normalize(vN);
  gl_FragColor = vec4((gl_FrontFacing ? n : -n).xy, vZ, uId);
}`;
// a cut face: hatched in the part's colour, or its number for the outlines
const CAP_FRAGMENT = `
uniform vec3 uColour; uniform float uHatch, uId, uNumbers;
varying vec3 vN; varying float vZ;
void main() {
  float line = abs(fract((gl_FragCoord.x + gl_FragCoord.y) / uHatch) - 0.5);
  gl_FragColor = uNumbers > 0.5 ? vec4(normalize(vN).xy, vZ, uId) : vec4(mix(uColour * 0.92 + 0.04, uColour * 0.5, smoothstep(0.36, 0.5, line)), 1.0);
}`;
const COUNT_FRAGMENT = `
uniform vec4 uPlane; varying vec3 vAt;
void main() { if (dot(vAt, uPlane.xyz) > uPlane.w) discard; gl_FragColor = vec4(1.0); }`;

const FULL = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const AO_FRAGMENT = `
uniform sampler2D tG; uniform vec2 uSize; uniform float uPixel; uniform float uRadius; varying vec2 vUv;
void main() {
  vec2 here = floor(vUv * uSize - 0.25) + 0.5;                      // whole pixels throughout, or rounding leaves bands on large smooth faces
  vec4 g = texture2D(tG, here / uSize);
  if (g.w < 0.5) { gl_FragColor = vec4(1.0); return; }
  // 16 directions in a square of 4 x 4 pixels; the last pass takes the middle of such a square, so no pattern is left on large smooth faces
  ivec2 q = ivec2(gl_FragCoord.xy) & 3;
  int k4 = (q.x ^ q.y) & 1, k2 = ((q.x >> 1) ^ (q.y >> 1)) & 1;
  float turn = float(k4 * 8 + (q.y & 1) * 4 + k2 * 2 + (q.y >> 1)) / 16.0 * 6.2831853;
  float reach = clamp(uRadius / uPixel, 3.0, 90.0), sum = 0.0;
  for (int i = 0; i < 16; i++) {
    float k = (float(i) + 0.5) / 16.0, a = turn + float(i) * 2.399963;
    vec2 d = floor(vec2(cos(a), sin(a)) * reach * sqrt(k) + 0.5);
    vec4 s = texture2D(tG, (here + d) / uSize);
    if (s.w < 0.5 || d == vec2(0.0)) continue;
    float side = length(d) * uPixel;
    // nearer than this point by so much, less what the plane it lies in rises by itself
    float up = g.z - s.z + dot(g.xy, d) * uPixel / max(0.15, sqrt(max(0.0, 1.0 - dot(g.xy, g.xy))));
    sum += clamp(up / side * 1.12 - 0.12, 0.0, 1.0) * smoothstep(3.0 * uRadius, uRadius, up);
  }
  gl_FragColor = vec4(1.0 - sum / 16.0);
}`;
const FINAL_FRAGMENT = `
uniform sampler2D tColour, tG, tGhost, tAo, tMarks; uniform vec2 uSize; uniform float uPixel, uAo, uInk, uGhosts, uStep; uniform vec3 uPaper;
varying vec2 vUv;
vec4 at(sampler2D t, vec2 d) { return texture2D(t, vUv + d * uStep / uSize); }
vec4 mark(float id) { return texelFetch(tMarks, ivec2(int(id + 0.5), 0), 0); }
// how strongly a line runs here (1 between two parts, less at a corner within one), the part it belongs to and how far away it is
vec3 line(sampler2D t, vec4 c) {
  vec4 a = at(t, vec2(1.0, 0.0)), b = at(t, vec2(-1.0, 0.0)), d = at(t, vec2(0.0, 1.0)), e = at(t, vec2(0.0, -1.0));
  float part = float(a.w != c.w || b.w != c.w || d.w != c.w || e.w != c.w);
  // the line belongs to the part in front
  float near = min(min(a.w < 0.5 ? 1e6 : a.z, b.w < 0.5 ? 1e6 : b.z), min(d.w < 0.5 ? 1e6 : d.z, e.w < 0.5 ? 1e6 : e.z)), own = c.w < 0.5 ? 1e6 : c.z;
  float front = own;
  float who = c.w;
  if (near < own) { front = near; who = a.z == near && a.w > 0.5 ? a.w : b.z == near && b.w > 0.5 ? b.w : d.z == near && d.w > 0.5 ? d.w : e.w; }
  if (part > 0.5) return vec3(1.0, who, front);
  if (c.w < 0.5) return vec3(0.0, who, front);
  float step = abs(a.z + b.z - 2.0 * c.z) + abs(d.z + e.z - 2.0 * c.z);
  float bend = length(a.xy - b.xy) + length(d.xy - e.xy);
  return vec3(max(smoothstep(0.35, 0.9, bend) * 0.6, smoothstep(1.2, 2.5, step / (uPixel * uStep + 0.12)) * 0.9), who, front);
}
vec3 srgb(vec3 c) { return mix(1.055 * pow(max(c, 0.0), vec3(1.0 / 2.4)) - 0.055, 12.92 * c, step(c, vec3(0.0031308))); }
void main() {
  vec3 c = texture2D(tColour, vUv).rgb;
  vec4 g = texture2D(tG, vUv);
  if (uAo > 0.0 && g.w > 0.5) {
    float ao = 0.0;
    vec2 one = 1.0 / vec2(textureSize(tAo, 0));
    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) ao += texture2D(tAo, vUv + (vec2(float(i), float(j)) - 1.5) * one).r;
    c *= mix(1.0, pow(ao / 16.0, 1.6), uAo);
  }
  vec3 l = line(tG, g);
  vec4 m = mark(l.y);
  c = mix(c, m.a > 0.0 ? m.rgb : vec3(0.02, 0.025, 0.035), l.x * uInk * (m.a > 0.0 ? 1.0 : 1.0 + m.a));
  if (uGhosts > 0.5) {
    vec4 h = texture2D(tGhost, vUv);
    vec3 k = line(tGhost, h);
    if (k.x > 0.0 && (g.w < 0.5 || k.z < g.z + 0.05)) c = mix(c, vec3(0.05, 0.07, 0.10), k.x * 0.38 * uInk);
  }
  gl_FragColor = vec4(srgb(c), 1.0);
}`;

/** Distance along a part from the end nearest to a point, 0 at that end and 1 at the other: Dijkstra over the edges of its mesh. */
function flowOf(geometry, from) {
  const pos = geometry.attributes.position, idx = geometry.index, n = pos.count;
  const key = new Map(), same = new Int32Array(n), places = [];
  for (let i = 0; i < n; i++) {
    const k = [pos.getX(i), pos.getY(i), pos.getZ(i)].map((v) => Math.round(v * 200)).join();
    if (!key.has(k)) { key.set(k, places.length); places.push(new THREE.Vector3().fromBufferAttribute(pos, i)); }
    same[i] = key.get(k);
  }
  const next = places.map(() => []);
  for (let t = 0; t < idx.count; t += 3) {
    const v = [0, 1, 2].map((k) => same[idx.getX(t + k)]);
    for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) {
      if (v[a] === v[b]) continue;
      const d = places[v[a]].distanceTo(places[v[b]]);
      next[v[a]].push([v[b], d]); next[v[b]].push([v[a], d]);
    }
  }
  const far = new Float64Array(places.length).fill(Infinity);
  const run = (...starts) => {
    const heap = starts.map((s) => [s, far[s] = 0]);
    while (heap.length) {
      let best = 0;
      for (let i = 1; i < heap.length; i++) if (heap[i][1] < heap[best][1]) best = i;
      const [v, d] = heap.splice(best, 1)[0];
      if (d > far[v]) continue;
      for (const [w, e] of next[v]) if (d + e < far[w]) { far[w] = d + e; heap.push([w, d + e]); }
    }
  };
  // a cable may be drawn as several bodies: each is entered at its point nearest to what was reached before
  let start = 0;
  places.forEach((p, i) => { if (p.distanceTo(from) < places[start].distanceTo(from)) start = i; });
  // from the whole edge at that end, so that a pulse crosses a flat cable squarely
  const way = from.clone().sub(places[start]).toArray().map(Math.abs), k = way.indexOf(Math.max(...way));
  run(...places.map((p, i) => [p, i]).filter(([p]) => Math.abs(p.getComponent(k) - places[start].getComponent(k)) < 0.4 && p.distanceTo(places[start]) < 25).map(([, i]) => i));
  for (;;) {
    let hop = null;
    const open = [], done = [];
    far.forEach((d, i) => (d === Infinity ? open : done).push(i));
    if (!open.length) break;
    for (const i of open) for (const j of done) { const d = places[i].distanceTo(places[j]); if (!hop || d < hop[0]) hop = [d, i, j]; }
    const at = far[hop[2]] + hop[0], old = far.slice();
    run(hop[1]);
    far.forEach((d, i) => { if (old[i] === Infinity && d < Infinity) far[i] = d + at; });
  }
  let most = 0;
  far.forEach((d) => { most = Math.max(most, d); });
  const flow = new Float32Array(n);
  for (let i = 0; i < n; i++) flow[i] = far[same[i]] / most;
  return new THREE.BufferAttribute(flow, 1);
}

export class Stage {
  /** options: samples of the smoothing, ink = strength of the outlines, ao = strength of the shading in corners, shadows, over = pixels drawn per pixel shown */
  constructor(canvas, { samples = 4, ink = 0.85, ao = 0.75, shadows = true, over = 1, paper = '#ffffff' } = {}) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(1);
    this.renderer.toneMapping = THREE.NoToneMapping;
    this.renderer.shadowMap.enabled = shadows;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    Object.assign(this, { samples, ink, ao, over });
    this.scene = new THREE.Scene();
    this.scene.environment = new THREE.PMREMGenerator(this.renderer).fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.62;
    this.camera = new THREE.PerspectiveCamera(12, 1, 10, 20000);
    this.key = new THREE.DirectionalLight(0xffffff, 1.9);
    this.key.castShadow = shadows;
    this.key.shadow.mapSize.set(2048, 2048);
    this.key.shadow.bias = -0.0004;
    this.fill = new THREE.DirectionalLight(0xdfe8ff, 0.55);
    this.scene.add(this.key, this.key.target, this.fill, this.fill.target);
    this.shared = { uPlane: { value: new THREE.Vector4(0, 0, 0, 1e9) }, uHatch: { value: 9 } };
    this.caps = new THREE.Scene();
    this.capNumbers = { value: 0 };
    const count = (side, op) => new THREE.ShaderMaterial({ vertexShader: G_VERTEX, fragmentShader: COUNT_FRAGMENT, uniforms: this.shared, side, depthTest: false, depthWrite: false, colorWrite: false,
      stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, stencilFail: op, stencilZFail: op, stencilZPass: op });
    this.counting = [count(THREE.BackSide, THREE.IncrementWrapStencilOp), count(THREE.FrontSide, THREE.DecrementWrapStencilOp)];
    this.parts = [];
    this.threads = new LineSegments2(new LineSegmentsGeometry(), new LineMaterial({ color: '#7b8694', linewidth: 1.5, dashed: true, dashSize: 2.2, gapSize: 1.4, transparent: true }));
    this.threads.visible = false; this.threads.frustumCulled = false;
    this.scene.add(this.threads);
    this.setPaper(paper);
    this.view = { az: 35, el: 25, target: P(0, 50, 20), size: 200, roll: 0, fov: 12 };
    const quad = (fragment, uniforms) => {
      const m = new THREE.ShaderMaterial({ vertexShader: FULL, fragmentShader: fragment, uniforms, depthTest: false, depthWrite: false });
      const s = new THREE.Scene();
      s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m));
      return { scene: s, uniforms };
    };
    this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.marks = new THREE.DataTexture(new Float32Array(4096 * 4), 4096, 1, THREE.RGBAFormat, THREE.FloatType);
    this.aoPass = quad(AO_FRAGMENT, { tG: { value: null }, uSize: { value: new THREE.Vector2() }, uPixel: { value: 1 }, uRadius: { value: 3 } });
    this.finalPass = quad(FINAL_FRAGMENT, {
      tColour: { value: null }, tG: { value: null }, tGhost: { value: null }, tAo: { value: null }, tMarks: { value: this.marks }, uSize: { value: new THREE.Vector2() },
      uPixel: { value: 1 }, uAo: { value: ao }, uInk: { value: ink }, uGhosts: { value: 0 }, uStep: { value: 1 }, uPaper: { value: new THREE.Color() } });
  }

  setPaper(colour) {
    this.paper = new THREE.Color(colour);
    this.scene.background = this.paper;
  }

  resize(width, height) {
    const w = Math.round(width * this.over), h = Math.round(height * this.over);
    this.renderer.setSize(w, h, false);
    this.threads.material.resolution.set(w, h);
    this.width = w; this.height = h;
    this.camera.aspect = w / h;
    for (const t of ['colour', 'g', 'ghost', 'aoMap']) this[t]?.dispose();
    const half = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, stencilBuffer: true };
    const exact = { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, stencilBuffer: true };
    this.colour = new THREE.WebGLRenderTarget(w, h, { ...half, samples: this.samples });
    this.g = new THREE.WebGLRenderTarget(w, h, exact);
    this.ghost = new THREE.WebGLRenderTarget(w, h, exact);
    this.aoMap = new THREE.WebGLRenderTarget(Math.ceil(w / 2), Math.ceil(h / 2), { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  }

  /** Bring a file's parts onto the stage; what the file says about itself is kept under the name given. */
  async load(source, name = 'about') {
    const loader = new GLTFLoader();
    const gltf = typeof source === 'string' ? await loader.loadAsync(source) : await loader.parseAsync(source, '');
    this[name] = gltf.scene.userData;
    const first = this.parts.length;
    gltf.scene.updateMatrixWorld(true);
    const mm = new THREE.Matrix4().makeScale(1000, 1000, 1000);
    const meshes = (node) => {
      const out = [];
      node.traverse((o) => { if (o.isMesh) out.push([o.geometry.clone().applyMatrix4(mm.clone().multiply(o.matrixWorld)), o.material]); });
      return out;
    };
    for (const unit of gltf.scene.children) {
      for (const node of unit.children) {
        const part = this.addPart({ name: node.userData.name ?? node.name, unit: unit.userData.unit, side: unit.userData.side, unitName: unit.userData.name ?? unit.name, ...node.userData });
        if (!node.userData.board) {
          // the thermal window's ring ends level with the housing's nose, and its thread overlaps the housing's: a little ahead, so that one of the two is seen there and not both by turns
          for (const [g, m] of meshes(node)) this.addMesh(part, /^Thermal window ring/.test(part.name) ? g.translate(0, 0, 0.2) : g, m);
          if (CARRIES.test(part.name)) for (const mesh of part.meshes) part.carries = true;
          continue;
        }
        const small = [];
        for (const c of node.children) {
          const ref = c.userData.name ?? c.name;
          if (ref === 'board') for (const [g, m] of meshes(c)) this.addMesh(part, g, m);
          else if (OWN.test(ref)) {
            const sub = this.addPart({ name: ref, unit: part.unit, side: part.side, unitName: part.unitName, ...c.userData, of: part, ref });
            this.addMesh(sub, this.oneColour(meshes(c)), null);
          } else small.push(...meshes(c));
        }
        if (small.length) this.addMesh(part, this.oneColour(small), null, 0.25);
      }
    }
    for (const p of this.parts.slice(first)) {
      p.box = new THREE.Box3();
      for (const m of p.meshes) { m.geometry.computeBoundingBox(); p.box.union(m.geometry.boundingBox); }
      p.centre = p.box.getCenter(new THREE.Vector3());
      p.rim = this.rimOf(p);
    }
    this.reset();
    return this;
  }

  /** The part's outermost points in 98 directions: enough to frame it. */
  rimOf(part) {
    const ways = [], out = [], v = new THREE.Vector3();
    for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (let c = -2; c <= 2; c++) if (Math.max(Math.abs(a), Math.abs(b), Math.abs(c)) === 2) ways.push(new THREE.Vector3(a, b, c));
    const best = ways.map(() => [-Infinity, null]);
    for (const m of part.meshes) {
      const p = m.geometry.attributes.position;
      for (let i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i);
        for (let k = 0; k < ways.length; k++) { const d = v.x * ways[k].x + v.y * ways[k].y + v.z * ways[k].z; if (d > best[k][0]) best[k] = [d, v.clone()]; }
      }
    }
    for (const [, q] of best) if (q && !out.some((o) => o.distanceToSquared(q) < 1e-4)) out.push(q);
    return out;
  }

  addPart(data) {
    const part = { id: this.parts.length + 1, meshes: [], ...data, offset: new THREE.Vector3(), turn: null, uniforms: {
      uCut: { value: 0 }, uGlow: { value: new THREE.Vector4(1, 1, 1, 0) }, uPulse: { value: new THREE.Vector4(0, 1, 0.3, 0) }, uPulseColour: { value: new THREE.Color('#ff9a1f') } } };
    if (data.of) (data.of.subs ??= []).push(part);
    this.parts.push(part);
    return part;
  }

  /** Several pieces as one mesh, with each piece's colour on its corners. */
  oneColour(pieces) {
    return mergeGeometries(pieces.map(([g, m]) => {
      const flat = new THREE.BufferGeometry();
      flat.setAttribute('position', g.attributes.position.isInterleavedBufferAttribute ? g.attributes.position.clone() : g.attributes.position);
      const n = g.attributes.normal, normal = new Float32Array(n.count * 3), c = new Float32Array(n.count * 3);
      for (let i = 0; i < n.count; i++) { normal.set([n.getX(i), n.getY(i), n.getZ(i)], i * 3); c.set([m.color.r, m.color.g, m.color.b], i * 3); }
      flat.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
      flat.setAttribute('color', new THREE.BufferAttribute(c, 3));
      const i = g.index.array;
      flat.setIndex(new THREE.BufferAttribute(new Uint32Array(i), 1));
      return flat;
    }));
  }

  addMesh(part, geometry, look, weight = 1) {
    if (!geometry.attributes.flow) geometry.setAttribute('flow', new THREE.BufferAttribute(new Float32Array(geometry.attributes.position.count), 1));
    const base = look
      ? { color: look.color, map: look.map, metalness: Math.min(look.metalness, 0.55), roughness: Math.max(look.roughness, 0.3), opacity: look.opacity, transparent: look.transparent }
      : { vertexColors: true, metalness: 0.25, roughness: 0.45 };
    if (base.map) { base.map.anisotropy = 8; }
    const material = patch(new THREE.MeshStandardMaterial(base), this.shared, part.uniforms);
    const mesh = new THREE.Mesh(geometry, material);
    mesh.matrixAutoUpdate = false;
    mesh.frustumCulled = false;
    mesh.userData = { part, opacity: material.opacity, glass: !!look?.transparent, weight };
    mesh.onBeforeRender = (r, s, c, g, m) => {
      if (m.uniforms?.uId) { m.uniforms.uId.value = part.id; m.uniforms.uCut.value = part.uniforms.uCut.value; m.uniformsNeedUpdate = true; }
    };
    const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
    depth.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.shared, { uCut: part.uniforms.uCut });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uPlane; uniform float uCut; varying vec3 vAt;')
        .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (uCut > 0.5 && dot(vAt, uPlane.xyz) > uPlane.w) discard;');
    };
    depth.customProgramCacheKey = () => 'goggle depth';
    mesh.customDepthMaterial = depth;
    this.scene.add(mesh);
    part.meshes.push(mesh);
    return mesh;
  }

  /** Everything in its place, solid, uncut and unlit. */
  reset() {
    for (const p of this.parts) {
      p.offset.set(0, 0, 0); p.turn = null; p.show = 1; p.ghost = false; p.mark = null;
      p.uniforms.uCut.value = 0; p.uniforms.uGlow.value.w = 0; p.uniforms.uPulse.value.w = 0;
    }
    this.cut(null);
    this.thread(null);
    this.settle?.();                                 // what else has to go back: worn.js
  }

  /**
   * Parts by "unit/name:where". unit: head, camera, pod, pack or *. name: as in the model, * for anything. where: left, right, low, high,
   * lower or upper (in the battery pack), front, back, near or far (from the eyes) choose between twins. The parts of a board come with it; "head/Board A, main/U1" is one component.
   */
  pick(...patterns) {
    const wild = (w) => new RegExp('^' + w.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*') + '$');
    const found = new Set();
    for (const pattern of patterns.flat()) {
      const [path, where] = pattern.split(':');
      const [unit, name, ref] = path.split('/');
      const u = wild(unit), n = wild(name ?? '*'), r = ref && wild(ref);
      const hits = this.parts.filter((p) => u.test(p.unit) && (r ? p.of && n.test(p.of.name) && r.test(p.ref) : !p.of && n.test(p.name)));
      let k = 0;
      for (const p of hits) {
        const c = p.centre;
        if (!{ undefined: true, left: c.x > 0, right: c.x < 0, low: c.y < -14, high: c.y > -14, lower: c.y < 50, upper: c.y > 50, front: c.z > 80, back: c.z < 80, near: c.z < 60, far: c.z > 60 }[where]) continue;
        k++;
        found.add(p);
        for (const s of p.subs ?? []) found.add(s);
      }
      if (!k) throw new Error(`no part is called ${pattern}`);
    }
    return [...found];
  }

  move(parts, v) { for (const p of parts) p.offset.add(v); }

  /** Thin dashed lines from where parts are now back to where they belong. ways: [[from, to], ...], or the parts that were moved. */
  thread(ways, { colour = '#7b8694', width = 1.5, strength = 1 } = {}) {
    this.threads.visible = !!ways?.length;
    if (!ways?.length) return;
    const ends = ways.map((w) => (Array.isArray(w) ? w : [w.centre.clone().applyMatrix4(this.matrixOf(w)), w.centre])).filter(([a, b]) => a.distanceTo(b) > 0.5);
    this.threads.geometry.dispose();
    this.threads.geometry = new LineSegmentsGeometry();
    this.threads.geometry.setPositions(ends.flatMap(([a, b]) => [...a.toArray(), ...b.toArray()]));
    this.threads.computeLineDistances();
    Object.assign(this.threads.material, { linewidth: width * this.over, opacity: strength });
    this.threads.material.color.set(colour);
  }

  /** Turn parts about an axis through a point, after their other moves. */
  turn(parts, point, axis, degrees, then = new THREE.Vector3()) {
    const m = new THREE.Matrix4().makeTranslation(point.clone().add(then)).multiply(new THREE.Matrix4().makeRotationAxis(axis.clone().normalize(), THREE.MathUtils.degToRad(degrees)))
      .multiply(new THREE.Matrix4().makeTranslation(point.clone().negate()));
    for (const p of parts) p.turn = p.turn ? m.clone().multiply(p.turn) : m;
  }

  /** show 0 to 1; a ghost is a see-through shape behind which the others can be seen. */
  fade(parts, show, ghost = false) { for (const p of parts) { p.show = show; p.ghost = ghost; } }

  glow(parts, colour, strength) { for (const p of parts) { const c = new THREE.Color(colour); p.uniforms.uGlow.value.set(c.r, c.g, c.b, strength); } }

  outline(parts, colour) { for (const p of parts) p.mark = colour && new THREE.Color(colour); }

  /** Pulses along cables: phase counts the pulses that have left, starting at the end nearest to a part. */
  pulse(parts, from, phase, { colour = '#ff9a1f', count = 2, width = 0.35, strength = 1 } = {}) {
    for (const p of parts) {
      const at = from.isVector3 ? from : from.centre;
      if (!p.flowFrom?.equals(at)) {                 // measuring the way along a cable takes a moment: once for each start
        for (const m of p.meshes) m.geometry.setAttribute('flow', flowOf(m.geometry, at));
        p.flowFrom = at.clone();
      }
      p.uniforms.uPulse.value.set(phase, count, width, strength);
      p.uniforms.uPulseColour.value.set(colour);
    }
  }

  /** Cut parts open at a plane: everything beyond distance d along normal n is taken away. */
  cut(n, d = 0, parts = this.parts) {
    for (const p of this.parts) p.uniforms.uCut.value = 0;
    if (!n) { this.shared.uPlane.value.set(0, 0, 0, 1e9); return; }
    const u = n.clone().normalize();
    this.shared.uPlane.value.set(u.x, u.y, u.z, d);
    for (const p of parts) p.uniforms.uCut.value = 1;
  }

  /** The box round parts as they stand now. */
  bounds(parts) {
    const box = new THREE.Box3();
    for (const p of parts) if (p.show > 0) box.union(p.box.clone().applyMatrix4(this.matrixOf(p)));
    return box;
  }

  matrixOf(p) {
    const m = new THREE.Matrix4().makeTranslation(p.offset);
    return p.turn ? new THREE.Matrix4().multiplyMatrices(p.turn, m) : m;
  }

  axes(az, el) {
    const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el);
    const back = P(Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e));
    const right = P(Math.cos(a), -Math.sin(a), 0);
    return { back, right, up: back.clone().cross(right) };
  }

  /** Look at parts from az degrees to the wearer's left of straight ahead and el degrees up, so that they fill the part of the picture given as [left, top, right, bottom] in shares of it. */
  frame(parts, az, el, room = [0.05, 0.05, 0.95, 0.95], fov = 12) {
    const { right, up, back } = this.axes(az, el);
    const lo = [Infinity, Infinity], hi = [-Infinity, -Infinity], deep = [Infinity, -Infinity], v = new THREE.Vector3();
    for (const p of parts) {
      if (p.show <= 0) continue;
      const m = this.matrixOf(p);
      for (const q of p.rim) {
        v.copy(q).applyMatrix4(m);
        [v.dot(right), v.dot(up)].forEach((c, k) => { lo[k] = Math.min(lo[k], c); hi[k] = Math.max(hi[k], c); });
        const d = v.dot(back); deep[0] = Math.min(deep[0], d); deep[1] = Math.max(deep[1], d);
      }
    }
    const aspect = this.width / this.height, [l, t, r, b] = room;
    const size = Math.max((hi[1] - lo[1]) / (b - t), (hi[0] - lo[0]) / (r - l) / aspect);       // height of the picture in mm
    const cx = (lo[0] + hi[0]) / 2 - ((l + r) / 2 - 0.5) * size * aspect, cy = (lo[1] + hi[1]) / 2 + ((t + b) / 2 - 0.5) * size;
    const target = right.clone().multiplyScalar(cx).addScaledVector(up, cy).addScaledVector(back, (deep[0] + deep[1]) / 2);
    this.view = { az, el, target, size, fov };
    return this.view;
  }

  placeCamera() {
    const { az, el, target, size, fov } = this.view, { back, up } = this.axes(az, el);
    const far = size / 2 / Math.tan(THREE.MathUtils.degToRad(fov / 2));
    const c = this.camera;
    c.fov = fov; c.near = Math.max(1, far - 1500); c.far = far + 3000;
    c.position.copy(target).addScaledVector(back, far);
    c.up.copy(up); c.lookAt(target);
    c.updateProjectionMatrix(); c.updateMatrixWorld();
    const { right } = this.axes(az, el);
    const reach = Math.max(size * Math.max(1, c.aspect) * 0.62, 60);
    this.key.target.position.copy(target);
    this.key.position.copy(target).addScaledVector(back, 500).addScaledVector(up, 560).addScaledVector(right, -330);
    Object.assign(this.key.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 10, far: 2200 });
    this.key.shadow.camera.updateProjectionMatrix();
    this.key.shadow.radius = 4;
    this.key.shadow.normalBias = (2 * reach / 2048) * 3.5;          // a few shadow pixels, or a surface shades itself in stripes
    this.fill.target.position.copy(target);
    this.fill.position.copy(target).addScaledVector(back, 300).addScaledVector(up, 60).addScaledVector(right, 600);
    this.key.target.updateMatrixWorld(); this.fill.target.updateMatrixWorld();
    this.pixel = size / this.height;
  }

  render() {
    this.placeCamera();
    const r = this.renderer, solid = [], ghosts = [];
    const data = this.marks.image.data;
    data.fill(0);
    for (const p of this.parts) {
      const m = this.matrixOf(p), shown = p.show > 0.004;
      if (p.mark) data.set([p.mark.r, p.mark.g, p.mark.b, 1], p.id * 4);
      for (const mesh of p.meshes) {
        mesh.matrix.copy(m); mesh.matrixWorld.copy(m); mesh.visible = shown;
        // a lens the plane runs through is solid, or its outline would be lost
        const { opacity, glass, weight } = mesh.userData, thin = p.ghost || (glass && !this.crossed(p)) || p.show < 0.996;
        if (weight < 1 && !p.mark) data[p.id * 4 + 3] = 0;
        mesh.material.opacity = opacity * p.show;
        if (mesh.material.transparent !== thin) { mesh.material.transparent = thin; mesh.material.needsUpdate = true; }
        mesh.material.depthWrite = !thin;
        mesh.material.side = p.uniforms.uCut.value && !thin ? THREE.DoubleSide : THREE.FrontSide;
        mesh.castShadow = !thin && !SMALL.test(p.name); mesh.receiveShadow = !p.ghost;
        if (shown) (thin ? ghosts : solid).push(mesh);
      }
    }
    this.marks.needsUpdate = true;
    this.scene.matrixWorldAutoUpdate = true;
    r.setRenderTarget(this.colour); r.render(this.scene, this.camera);
    const cut = this.layCaps(solid);
    if (cut) this.drawCaps(this.colour, 0);
    this.gMaterial ??= new THREE.ShaderMaterial({ vertexShader: G_VERTEX, fragmentShader: G_FRAGMENT, side: THREE.DoubleSide, uniforms: { ...this.shared, uCut: { value: 0 }, uId: { value: 0 } } });
    const back = this.scene.background, shadows = r.shadowMap.enabled;
    const threads = this.threads.visible;
    this.threads.visible = false;
    const numbers = (target, meshes, others) => {
      others.forEach((m) => { m.visible = false; });
      this.scene.background = null; this.scene.overrideMaterial = this.gMaterial; r.shadowMap.enabled = false;
      r.setRenderTarget(target); r.setClearColor(0, 0); r.clear(); r.render(this.scene, this.camera);
      this.scene.background = back; this.scene.overrideMaterial = null; r.shadowMap.enabled = shadows;
      others.forEach((m) => { m.visible = true; });
    };
    numbers(this.g, solid, ghosts);
    if (cut) this.drawCaps(this.g, 1);
    const shown = ghosts.filter((m) => m.userData.part.show > 0.02);
    if (shown.length) numbers(this.ghost, shown, [...solid, ...ghosts.filter((m) => !shown.includes(m))]);
    this.threads.visible = threads;
    const f = this.finalPass.uniforms, a = this.aoPass.uniforms;
    if (this.ao > 0) {
      a.tG.value = this.g.texture; a.uSize.value.set(this.width, this.height); a.uPixel.value = this.pixel; a.uRadius.value = this.aoRadius ?? 3;
      r.setRenderTarget(this.aoMap); r.render(this.aoPass.scene, this.flat);
    }
    f.tColour.value = this.colour.texture; f.tG.value = this.g.texture; f.tGhost.value = this.ghost.texture; f.tAo.value = this.aoMap.texture;
    f.uSize.value.set(this.width, this.height); f.uPixel.value = this.pixel; f.uAo.value = this.ao; f.uInk.value = this.ink; f.uGhosts.value = shown.length ? 1 : 0;
    f.uStep.value = this.over > 1.4 ? 1 : 0.75;
    r.setRenderTarget(null); r.render(this.finalPass.scene, this.flat);
  }

  /** Whether the cutting plane runs through a part. */
  crossed(p) {
    if (!p.uniforms.uCut.value) return false;
    const { x, y, z, w } = this.shared.uPlane.value, n = new THREE.Vector3(x, y, z), m = this.matrixOf(p), v = new THREE.Vector3();
    let near = Infinity, far = -Infinity;
    for (const q of p.rim) { const d = v.copy(q).applyMatrix4(m).dot(n); near = Math.min(near, d); far = Math.max(far, d); }
    return near < w && far > w;
  }

  /**
   * Faces where parts are cut open. For each part the walls behind the plane are counted at every pixel, inner sides up and outer sides
   * down: where some are left over, the plane runs through the part's material.
   */
  layCaps(meshes) {
    const { x, y, z, w } = this.shared.uPlane.value, n = new THREE.Vector3(x, y, z);
    this.caps.clear();
    if (n.lengthSq() < 0.5 || n.dot(this.camera.position) <= w) return false;
    const bodies = new Map();
    for (const m of meshes) {
      const p = m.userData.part;
      if (!p.uniforms.uCut.value) continue;
      const key = m.userData.weight < 1 ? `${p.id} small` : p.id;
      if (!bodies.has(key)) bodies.set(key, []);
      bodies.get(key).push(m);
    }
    const flat = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), n), into = flat.clone().invert(), crossing = [];
    for (const list of bodies.values()) {
      const box = new THREE.Box3(), v = new THREE.Vector3();
      let near = Infinity, far = -Infinity;
      for (const m of list) {
        const b = m.geometry.boundingBox;
        for (let i = 0; i < 8; i++) {
          v.set(i & 1 ? b.min.x : b.max.x, i & 2 ? b.min.y : b.max.y, i & 4 ? b.min.z : b.max.z).applyMatrix4(m.matrixWorld);
          near = Math.min(near, v.dot(n)); far = Math.max(far, v.dot(n));
          box.expandByPoint(v.applyQuaternion(into));
        }
      }
      if (near < w && far > w) crossing.push({ list, box, size: (box.max.x - box.min.x) * (box.max.y - box.min.y) });
    }
    // the small ones last: where bodies overlap, as a squeezed seal does, they stay in sight
    crossing.sort((a, b) => b.size - a.size);
    crossing.forEach(({ list, box }, i) => {
      for (const m of list) for (const material of this.counting) {
        const c = new THREE.Mesh(m.geometry, material);
        c.matrixAutoUpdate = false; c.matrix.copy(m.matrixWorld); c.frustumCulled = false; c.renderOrder = 2 * i;
        this.caps.add(c);
      }
      // all faces lie in one plane: if one left its depth behind, the next one would only win over it at every other pixel
      const part = list[0].userData.part;
      const cap = new THREE.Mesh(this.square ??= new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ vertexShader: G_VERTEX, fragmentShader: CAP_FRAGMENT, depthWrite: false, stencilWrite: true, stencilRef: 0,
        stencilFunc: THREE.NotEqualStencilFunc, stencilFail: THREE.ZeroStencilOp, stencilZFail: THREE.ZeroStencilOp, stencilZPass: THREE.ZeroStencilOp,
        uniforms: { ...this.shared, uNumbers: this.capNumbers, uColour: { value: this.innerColour(list) }, uId: { value: part.id } } }));
      cap.position.set((box.min.x + box.max.x) / 2, (box.min.y + box.max.y) / 2, w).applyQuaternion(flat);
      cap.quaternion.copy(flat);
      cap.scale.set(box.max.x - box.min.x + 1, box.max.y - box.min.y + 1, 1);
      cap.renderOrder = 2 * i + 1; cap.frustumCulled = false;
      this.caps.add(cap);
    });
    return crossing.length > 0;
  }

  drawCaps(target, numbers) {
    const r = this.renderer, clear = r.autoClear;
    this.capNumbers.value = numbers;
    r.autoClear = false;
    r.setRenderTarget(target); r.clearStencil(); r.render(this.caps, this.camera);
    r.autoClear = clear;
  }

  /** The colour most of a body has, for its cut face. */
  innerColour(list) {
    const m = list.find((q) => !q.material.map) ?? list[0], c = m.geometry.attributes.color;
    if (!c) return m.material.color;
    if (!m.userData.inner) {
      const n = new Map(), g = m.geometry, at = [0, 1, 2].map(() => new THREE.Vector3());
      for (let i = 0; i < g.index.count; i += 3) {
        at.forEach((v, k) => v.fromBufferAttribute(g.attributes.position, g.index.getX(i + k)));
        const j = g.index.getX(i), k = [c.getX(j), c.getY(j), c.getZ(j)].map((q) => q.toFixed(3)).join();
        n.set(k, (n.get(k) ?? 0) + at[1].sub(at[0]).cross(at[2].sub(at[0])).length());
      }
      m.userData.inner = new THREE.Color(...[...n].sort((a, b) => b[1] - a[1])[0][0].split(',').map(Number));
    }
    return m.userData.inner;
  }

  /** Where a point is in the picture, in shares of its width and height. */
  project(v) {
    const q = v.clone().project(this.camera);
    return [(q.x + 1) / 2, (1 - q.y) / 2];
  }

  /** For each part number, a spot where the part can really be seen: {id: {at: [x, y] in shares, area in pixels, spread}}. Call after render. */
  spots() {
    const w = this.width, h = this.height, step = Math.max(1, Math.round(w / 900));
    const out = {}, seen = {};
    for (const target of [this.g, this.ghost]) {
      if (target === this.ghost && !this.finalPass.uniforms.uGhosts.value) continue;
      const px = new Float32Array(w * h * 4);
      this.renderer.readRenderTargetPixels(target, 0, 0, w, h, px);
      for (let y = 0; y < h; y += step) for (let x = 0; x < w; x += step) {
        const id = Math.round(px[(y * w + x) * 4 + 3]);
        if (id > 0) (seen[id] ??= []).push([x, h - 1 - y]);
      }
    }
    for (const [id, list] of Object.entries(seen)) {
      const mx = list.reduce((s, q) => s + q[0], 0) / list.length, my = list.reduce((s, q) => s + q[1], 0) / list.length;
      // the seen spot that is deepest inside the part's visible area, near its middle
      const has = new Set(list.map((q) => q[0] * 100000 + q[1]));
      let best = null;
      const every = Math.max(1, Math.floor(list.length / 400));
      for (let i = 0; i < list.length; i += every) {
        const [x, y] = list[i];
        let room = 0;
        while (room < 12 && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => has.has((x + a * step * (room + 1)) * 100000 + y + b * step * (room + 1)))) room++;
        const score = room * step - 0.12 * Math.hypot(x - mx, y - my);
        if (!best || score > best[0]) best = [score, x, y];
      }
      out[id] = { at: [best[1] / w, best[2] / h], area: list.length * step * step };
    }
    return out;
  }

  /** The part under a point of the picture, given in shares. */
  partAt(x, y) {
    const px = new Float32Array(4), X = Math.round(x * this.width), Y = Math.round((1 - y) * this.height);
    for (const t of [this.g, this.ghost]) {
      if (t === this.ghost && !this.finalPass.uniforms.uGhosts.value) continue;
      this.renderer.readRenderTargetPixels(t, X, Y, 1, 1, px);
      const id = Math.round(px[3]);
      if (id > 0) return this.parts[id - 1];
    }
    return null;
  }
}
