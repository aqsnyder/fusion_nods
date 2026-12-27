// Draws the exploded views and the animations of the goggle from docs/viewer/goggle.glb.
//
//   npm ci                             once
//   node draw.mjs                      every picture, into docs/assets/img/exploded/
//   node draw.mjs pod cut-eye          only these
//   node draw.mjs --steps              one small picture for every step of building, into docs/assets/img/steps/
//   node draw.mjs --views              what the wearer sees through a red dot sight, into docs/assets/img/views/
//   node draw.mjs --sets               the printed goggle to try on, into docs/assets/img/try-on/
//   node draw.mjs --stands             the printed stand of the first camera, into docs/assets/img/bench/
//   node draw.mjs --case               goggle and battery pack in the foam of their case, into docs/assets/img/case/
//   node draw.mjs --films              every animation, into docs/assets/video/ (a few minutes each: several browsers draw side by side)
//   node draw.mjs --films build cut    only these
//   node draw.mjs --films --same       after a change that the films may not show, such as another part number: compares one picture in every
//                                      two seconds with the film's own. A film that still looks the same counts as up to date
//   node draw.mjs --films --mend       after a change of a few words: compares in the same way and draws only the stretches that look different now
//   node draw.mjs --moving             the README's moving picture, cut out of the film "apart" (goes with that film by itself)
//   node draw.mjs --check              says what is older than the model, its layout or its labels (no browser needed)
//
// What a picture shows, from where, and its labels: docs/viewer/views.js. How far the parts move: moves.js. The animations: films.js.
// The steps: build-order.json. Needs Playwright's Chromium, and ffmpeg for the animations.
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(HERE, '../..');
const VIEWER = path.join(REPO, 'docs/viewer');
const KINDS = {
  still: { out: path.join(REPO, 'docs/assets/img/exploded'), ending: 'png', sources: ['goggle.glb', 'helmet.glb', 'stage.js', 'labels.js', 'moves.js', 'worn.js', 'views.js', 'rifle.glb', 'aiming.js'] },
  step: { out: path.join(REPO, 'docs/assets/img/steps'), ending: 'jpg', sources: ['goggle.glb', 'stage.js', 'films.js', 'build-order.json'] },
  view: { out: path.join(REPO, 'docs/assets/img/views'), ending: 'jpg', sources: ['rifle.glb', '../../mechanical/views/sight.js'] },
  set: { out: path.join(REPO, 'docs/assets/img/try-on'), ending: 'png', sources: ['try-on.glb', 'helmet.glb', 'stage.js', 'labels.js', 'worn.js', '../../mechanical/views/tryon.js'] },
  stand: { out: path.join(REPO, 'docs/assets/img/bench'), ending: 'png', sources: ['camera-stand.glb', 'stage.js', 'labels.js', '../../mechanical/views/stand.js'] },
  case: { out: path.join(REPO, 'docs/assets/img/case'), ending: 'png', sources: ['case-foam.glb', 'goggle.glb', 'stage.js', 'labels.js', '../../mechanical/views/case.js'] },
  film: { out: path.join(REPO, 'docs/assets/video'), ending: 'mp4', sources: ['goggle.glb', 'helmet.glb', 'stage.js', 'moves.js', 'worn.js', 'films.js', 'build-order.json'] },
};
const hash = (kind) => {
  const h = crypto.createHash('sha256');
  for (const f of KINDS[kind].sources) h.update(fs.readFileSync(path.join(VIEWER, f)));
  return h.digest('hex').slice(0, 16);
};
const record = (kind) => path.join(KINDS[kind].out, 'made-from.json');
const recorded = (kind) => (fs.existsSync(record(kind)) ? JSON.parse(fs.readFileSync(record(kind), 'utf8')) : { made: {} });
const keep = (kind, id, about) => {
  const all = recorded(kind);
  all.about = `What these were drawn from (mechanical/views/draw.mjs)`;
  all.made[id] = { ...about, from: hash(kind) };
  fs.writeFileSync(record(kind), JSON.stringify(all, null, 1) + '\n');
};

const names = process.argv.slice(2).filter((a) => !a.startsWith('--')), kind = process.argv.includes('--films') ? 'film' : process.argv.includes('--steps') ? 'step' : process.argv.includes('--views') ? 'view' : process.argv.includes('--sets') ? 'set' : process.argv.includes('--stands') ? 'stand' : process.argv.includes('--case') ? 'case' : 'still';
if (process.argv.includes('--check')) {
  let bad = 0;
  for (const k of Object.keys(KINDS)) {
    const { made } = recorded(k), old = Object.keys(made).filter((id) => made[id].from !== hash(k) || !fs.existsSync(path.join(KINDS[k].out, `${id}.${KINDS[k].ending}`)));
    console.log(old.length || !Object.keys(made).length ? `${k}s to draw again: ${old.join(', ') || 'all'}` : `${Object.keys(made).length} ${k}s are up to date`);
    bad += old.length || !Object.keys(made).length ? 1 : 0;
  }
  process.exit(bad ? 1 : 0);
}

// GitHub plays no film in a README, but it does show a moving picture. So: taken apart, one turn at double speed, back together.
const moving = () => new Promise((yes, no) => {
  const cut = (name, from, to, speed) => `[${name}]trim=${from}:${to},setpts=(PTS-STARTPTS)/${speed}[${name}1]`;
  const parts = `[0:v]crop=1500:900:210:0,split=3[a][b][c];${cut('a', 8.5, 14, 1)};${cut('b', 20.4, 30, 2)};${cut('c', 33, 36.5, 1)};[a1][b1][c1]concat=n=3:v=1,fps=12,scale=900:-2:flags=lanczos`;
  spawn('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(KINDS.film.out, 'apart.mp4'), '-filter_complex', parts, '-c:v', 'libwebp_anim', '-loop', '0', '-quality', '60', '-compression_level', '5', '-an',
    path.join(KINDS.film.out, 'apart.webp')], { stdio: 'inherit' }).on('close', (c) => (c ? no(new Error(`ffmpeg ended with ${c}`)) : yes()));
});
if (process.argv.includes('--moving')) { await moving(); process.exit(0); }

const require = createRequire(path.join(HERE, 'x.js'));
const { chromium } = await import('playwright').catch(() => require('playwright')).then((m) => m.default ?? m);
const sharp = require('sharp');
const three = path.dirname(path.dirname(require.resolve('three')));
const roots = { '/viewer/': VIEWER, '/three/': three, '/': HERE };
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((q, r) => {
  const url = decodeURIComponent(q.url.split('?')[0]), key = Object.keys(roots).find((k) => url.startsWith(k)), file = path.join(roots[key], url.slice(key.length));
  if (!file.startsWith(roots[key]) || !fs.existsSync(file)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(file)] ?? 'application/octet-stream' });
  fs.createReadStream(file).pipe(r);
}).listen(0, '127.0.0.1');
const browsers = [];
async function open() {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  browsers.push(browser);
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error('page:', e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/draw.html`);
  await page.waitForFunction('window.ready', null, { timeout: 90000 });
  const ready = await page.evaluate('window.ready');
  if (ready !== 'ok') throw new Error(ready);
  return page;
}
const page = await open();
const { out, ending } = KINDS[kind];
fs.mkdirSync(out, { recursive: true });
const STEP = [840, 480];
if (kind === 'step') await page.setViewportSize({ width: STEP[0], height: STEP[1] });
const all = await page.evaluate(kind === 'film' ? 'window.films' : kind === 'step' ? `prepareSteps(${STEP})` : `window.${kind}s`);
const list = all.filter((q) => !names.length || names.includes(q.id));
let bad = 0;
for (const id of names) if (!list.some((q) => q.id === id)) { console.error(`no ${kind} is called ${id}`); bad++; }

async function still({ id, title, size: [width, height] }) {
  const file = path.join(out, `${id}.${ending}`);
  await page.setViewportSize({ width, height });
  const lost = await page.evaluate(([k, i]) => window[k](i), [kind, id]);
  await sharp(await page.screenshot()).png({ palette: true, quality: 92, effort: 8 }).toFile(file);
  if (lost.length) bad++;
  console.log(`  ${id}.png: ${width} x ${height}, ${Math.round(fs.statSync(file).size / 1024)} kB${lost.length ? `, NOT SEEN: ${lost.join('; ')}` : ''}`);
  keep(kind, id, { title });
}

async function step({ id, title }) {
  const file = path.join(out, `${id}.${ending}`);
  await page.evaluate((i) => window.step(i), all.findIndex((q) => q.id === id));
  await sharp(await page.screenshot()).jpeg({ quality: 84 }).toFile(file);
  console.log(`  ${id}.jpg: ${title}, ${Math.round(fs.statSync(file).size / 1024)} kB`);
  keep(kind, id, { title });
}

async function view({ id, title }) {
  const file = path.join(out, `${id}.${ending}`), began = Date.now();
  await sharp(Buffer.from(await page.evaluate((k) => window.view(k), id), 'base64')).jpeg({ quality: 86, mozjpeg: true }).toFile(file);
  console.log(`  ${id}.jpg: ${title}, ${Math.round(fs.statSync(file).size / 1024)} kB, ${Math.round((Date.now() - began) / 1000)} s`);
  keep(kind, id, { title });
}

// A browser draws on one core. So several of them draw a film side by side, two seconds each at a time, and ffmpeg gets the pictures in order.
const RATE = 24, EVERY = 2 * RATE, LIMIT = 24;
const crew = kind === 'film' && list.length ? [page, ...await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) - 1 }, open))] : [];
const since = (began) => Math.round((Date.now() - began) / 1000);

const run = (program, ...options) => new Promise((yes, no) => {
  const said = [], p = spawn(program, options, { stdio: ['ignore', 'pipe', 'inherit'] });
  p.stdout.on('data', (c) => said.push(c));
  p.on('close', (c) => (c ? no(new Error(`${program} ended with ${c}`)) : yes(Buffer.concat(said).toString())));
});

async function load(id) { // in every browser; gives the film's length in seconds
  let seconds;
  for (const p of crew) {
    await p.setViewportSize({ width: 1920, height: 1080 });
    seconds = await p.evaluate(([k, w, h]) => window.film(k, w, h), [id, 1920, 1080]);
  }
  return seconds;
}

async function draw(id, file, from, to) { // the film's pictures from one number up to another
  const began = Date.now(), waiting = new Map();
  const pack = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(RATE), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '30', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const over = new Promise((yes, no) => { pack.on('close', (c) => (c ? no(new Error(`ffmpeg ended with ${c}`)) : yes())); });
  let taken = from, written = from, writing = Promise.resolve();
  async function write() {
    for (; waiting.has(written); written += EVERY) {
      for (const shot of waiting.get(written)) if (!pack.stdin.write(shot)) await new Promise((r) => pack.stdin.once('drain', r));
      waiting.delete(written);
      if ((written - from) % (RATE * 10) === 0) console.log(`  ${id}: ${Math.round(written / RATE)} of ${Math.round(to / RATE)} s after ${since(began)} s`);
    }
  }
  await Promise.all(crew.map(async (p) => {
    while (taken < to) {
      const first = taken, shots = [];
      taken += EVERY;
      let shot = null, said = '';
      for (let i = first; i < Math.min(first + EVERY, to); i++) {
        const { drawn, words } = await p.evaluate(([k, t]) => window.moment(k, t), [id, i / RATE]);
        // the bar at the bottom moves on all the time: four times a second is enough while nothing else does
        if (!shot || drawn || words !== said || i % 6 === 0) shot = await p.screenshot({ type: 'jpeg', quality: 96 });
        said = words;
        shots.push(shot);
      }
      waiting.set(first, shots);
      await (writing = writing.then(write));
    }
  }));
  pack.stdin.end();
  await over;
}

async function finish({ id, title }, seconds, how) {
  // the picture shown before it plays
  const poster = await page.evaluate((k) => window.poster(k), id);
  await sharp(await page.screenshot()).resize(1280).jpeg({ quality: 84 }).toFile(path.join(out, `${id}.jpg`));
  console.log(`  ${id}.mp4: ${Math.round(seconds)} s, ${(fs.statSync(path.join(out, `${id}.${ending}`)).size / 1e6).toFixed(1)} MB, poster at ${poster.toFixed(1)} s, ${how}`);
  keep(kind, id, { title, seconds: Math.round(seconds) });
  if (id === 'apart') await moving();
}

async function film(q) {
  const began = Date.now(), seconds = await load(q.id);
  await draw(q.id, path.join(out, `${q.id}.${ending}`), 0, Math.round(seconds * RATE));
  await finish(q, seconds, `drawn in ${since(began)} s`);
}

// Does a film still show what it would show now? One picture in every two seconds, at a quarter of its size, compared in squares of 8 pixels. The
// film's compression changes the colour of a square by up to 16 steps of 255 where something moves; another sentence changes it by about 40.
async function compare(id, file) {
  const [W, H, SQUARE] = [480, 270, 8], chunks = [];
  const read = spawn('ffmpeg', ['-loglevel', 'error', '-i', file, '-vf', `select=not(mod(n\\,${EVERY})),scale=${W}:${H}:flags=area`, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { stdio: ['ignore', 'pipe', 'inherit'] });
  read.stdout.on('data', (c) => chunks.push(c));
  await new Promise((r) => read.on('close', r));
  const film = Buffer.concat(chunks), size = W * H * 3, seconds = await load(id), apart = Array(film.length / size).fill(0);
  let taken = 0;
  await Promise.all(crew.map(async (p) => {
    while (taken < apart.length) {
      const i = taken++;
      await p.evaluate(([k, t]) => window.moment(k, t), [id, i * EVERY / RATE]);
      const shot = await sharp(await p.screenshot({ type: 'jpeg', quality: 96 })).removeAlpha().raw().toBuffer(), now = new Float32Array(size), then = film.subarray(i * size, (i + 1) * size);
      for (let y = 0; y < 4 * H; y++) for (let x = 0; x < 4 * W; x++) for (let c = 0; c < 3; c++) now[3 * ((y >> 2) * W + (x >> 2)) + c] += shot[3 * (y * 4 * W + x) + c] / 16;
      for (let y = 0; y + SQUARE <= H; y += SQUARE) for (let x = 0; x + SQUARE <= W; x += SQUARE) {
        let d = 0;
        for (let r = y; r < y + SQUARE; r++) for (let c = 3 * (r * W + x); c < 3 * (r * W + x + SQUARE); c++) d += Math.abs(now[c] - then[c]);
        apart[i] = Math.max(apart[i], d / (3 * SQUARE * SQUARE));
      }
    }
  }));
  const has = +(await run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', file));
  return { seconds, apart, fits: has === Math.round(seconds * RATE) };       // a scene lasts as long as its words take to read
}

async function same({ id, title }) {
  const file = path.join(out, `${id}.${ending}`), began = Date.now();
  if (!fs.existsSync(file)) { console.log(`  ${id}: there is none`); bad++; return; }
  const { apart, fits } = await compare(id, file), most = Math.max(...apart), ok = fits && most <= LIMIT;
  console.log(`  ${id}: ${ok ? 'still the same' : 'DRAW IT AGAIN'}${fits ? '' : ', it would be longer or shorter now'}, ${apart.length} pictures compared, at most ${most.toFixed(1)} apart, at ${apart.indexOf(most) * EVERY / RATE} s, in ${since(began)} s`);
  if (ok) keep(kind, id, { ...recorded(kind).made[id], title }); else bad++;
}

// After a change of a few words most of a film is as good as before. Only the stretches that show something else now are drawn again, each from
// one key picture of the film to another, and put between the others, which are copied as they are.
async function mend(q) {
  const { id, title } = q, file = path.join(out, `${id}.${ending}`), began = Date.now();
  if (!fs.existsSync(file)) return film(q);
  const { seconds, apart, fits } = await compare(id, file), count = Math.round(seconds * RATE);
  if (!fits) { console.log(`  ${id}: longer or shorter than before, so drawn whole`); return film(q); }
  const keys = (await run('ffprobe', '-v', 'error', '-select_streams', 'v', '-skip_frame', 'nokey', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', file)).split('\n').filter(Boolean).map((t) => Math.round(parseFloat(t) * RATE));
  const again = [];
  apart.forEach((d, i) => {
    if (d <= LIMIT) return;
    const from = keys.findLast((k) => k <= Math.max(0, i - 1) * EVERY), to = keys.find((k) => k >= (i + 1) * EVERY) ?? count, last = again.at(-1);
    if (last && from <= last.to) last.to = to; else again.push({ from, to });
  });
  if (!again.length) { console.log(`  ${id}: still the same`); keep(kind, id, { ...recorded(kind).made[id], title }); return; }
  console.log(`  ${id}: to be drawn again: ${again.map(({ from, to }) => `${(from / RATE).toFixed(1)} to ${(to / RATE).toFixed(1)} s`).join(', ')}`);
  const cuts = [...new Set(again.flatMap(({ from, to }) => [from, to]))].filter((k) => k > 0 && k < count), edges = [0, ...cuts, count];
  if (!cuts.length) return film(q);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'film-')), at = (name) => path.join(dir, name), parts = edges.slice(1).map((_, i) => `${String(i).padStart(3, '0')}.mp4`);
  await run('ffmpeg', '-loglevel', 'error', '-i', file, '-c', 'copy', '-f', 'segment', '-segment_frames', cuts.join(','), '-reset_timestamps', '1', at('%03d.mp4'));
  for (const [i, part] of parts.entries()) if (again.some(({ from, to }) => from <= edges[i] && edges[i] < to)) await draw(id, at(part), edges[i], edges[i + 1]);
  fs.writeFileSync(at('list'), parts.map((part, i) => `file '${part}'\nduration ${(edges[i + 1] - edges[i]) / RATE}\n`).join(''));
  await run('ffmpeg', '-loglevel', 'error', '-f', 'concat', '-i', at('list'), '-c', 'copy', '-movflags', '+faststart', at('whole.mp4'));
  const after = await compare(id, at('whole.mp4')), most = Math.max(...after.apart), good = after.fits && most <= LIMIT;
  if (good) fs.copyFileSync(at('whole.mp4'), file);
  fs.rmSync(dir, { recursive: true });
  if (!good) { console.log(`  ${id}: MENDING FAILED (${most.toFixed(1)} apart, ${after.apart.length} pictures), the film is as it was: draw it whole`); bad++; return; }
  await finish(q, seconds, `mended in ${since(began)} s`);
}

const way = kind !== 'film' ? { step, still, set: still, stand: still, case: still, view }[kind] : process.argv.includes('--same') ? same : process.argv.includes('--mend') ? mend : film;
for (const q of list) await way(q);
await Promise.all(browsers.map((b) => b.close())); server.close();
process.exit(bad ? 1 : 0);
