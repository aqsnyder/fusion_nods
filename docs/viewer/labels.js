// Names round a picture, each with a thin line to its part. Works from what can be seen: a line ends on a visible spot of the part.
const SVG = 'http://www.w3.org/2000/svg';
const make = (kind, attrs, parent) => {
  const e = document.createElementNS(SVG, kind);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent?.appendChild(e);
  return e;
};
const FONT = "'Inter', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif";

/** Places as near as possible to the wanted ones, in the same order, each with its own room. */
function spread(wanted, rooms, low, high) {
  const blocks = [], before = [];
  let sum = 0;
  for (const r of rooms) { before.push(sum); sum += r; }
  wanted.forEach((w, i) => {
    blocks.push({ from: i, to: i, sum: w - before[i], n: 1 });
    while (blocks.length > 1 && blocks.at(-2).sum / blocks.at(-2).n > blocks.at(-1).sum / blocks.at(-1).n) {
      const b = blocks.pop(), a = blocks.at(-1);
      a.to = b.to; a.sum += b.sum; a.n += b.n;
    }
  });
  const out = [];
  for (const b of blocks) for (let i = b.from; i <= b.to; i++) out.push(Math.max(low, Math.min(b.sum / b.n, high - sum)) + before[i]);
  return out;
}

const side = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
const cross = (a, b, c, d) => side(a, b, c) * side(a, b, d) < 0 && side(c, d, a) * side(c, d, b) < 0;

/**
 * items: [{parts, title, note, side}]. layout "columns" writes the names at the left and right edge, "rows" above and below. size is
 * the text height in pixels. Returns the items whose parts can't be seen, and those whose names stick out of the picture.
 */
export function annotate(stage, svg, items, { size = 24, margin = 28, top = 34, bottom = 34, layout = 'columns', colour = '#1c2128', faint = '#5b6470', halo = '#ffffff' } = {}) {
  svg.replaceChildren();
  const W = svg.clientWidth || +svg.getAttribute('width'), H = svg.clientHeight || +svg.getAttribute('height');
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const spots = stage.spots(), hidden = [], shown = [], across = layout === 'rows';
  const lead = make('g', { fill: 'none', 'stroke-linejoin': 'round' }, svg), text = make('g', { 'font-family': FONT, 'font-size': size, stroke: halo, 'stroke-width': size * 0.2, 'stroke-linejoin': 'round', 'paint-order': 'stroke' }, svg);
  const small = size * 0.84, gap = size * 0.66, lineHeight = size * 1.22;
  for (const it of items) {
    const seen = it.parts.map((p) => spots[p.id]).filter(Boolean).sort((a, b) => b.area - a.area);
    if (!seen.length) { hidden.push(it); continue; }
    // among twins that are seen about equally well, the one nearest to the edge the name will stand at
    const good = seen.filter((s) => s.area > seen[0].area * 0.35).map((s) => [s.at[0] * W, s.at[1] * H]);
    shown.push({ ...it, good, at: good[0] });
  }
  const middle = shown.map((s) => (across ? s.at[1] : s.at[0])).sort((a, b) => a - b)[shown.length >> 1];
  for (const s of shown) {
    const t = make('text', { fill: colour }, text);
    make('tspan', { 'font-weight': 600 }, t).textContent = s.title;
    if (s.note) make('tspan', { x: 0, dy: lineHeight, fill: faint, 'font-size': small }, t).textContent = s.note;
    s.text = t; s.wide = t.getBBox().width; s.tall = lineHeight * (s.note ? 2 : 1);
    s.room = across ? s.wide + size * 1.5 : s.tall + gap;
  }
  const groups = [[], []];
  if (across) {
    // from left to right, by turns above and below, so that neighbours have room
    shown.sort((a, b) => a.at[0] - b.at[0]);
    const load = [0, 0];
    for (const s of shown) { const k = s.side ? (s.side === 'top' ? 0 : 1) : load[0] <= load[1] ? 0 : 1; groups[k].push(s); load[k] += s.room; }
  } else {
    for (const s of shown) groups[(s.side ?? (s.at[0] < middle ? 'left' : 'right')) === 'left' ? 0 : 1].push(s);
    const load = (c) => c.reduce((t, s) => t + s.room, 0), space = H - top - bottom;
    for (const [a, b, way] of [[groups[0], groups[1], 1], [groups[1], groups[0], -1]]) {
      while (load(a) > space && load(b) + size * 3 < space) {
        const i = a.reduce((k, s, j) => (!s.side && (k < 0 || s.at[0] * way > a[k].at[0] * way) ? j : k), -1);
        if (i < 0) break;
        b.push(...a.splice(i, 1));
      }
    }
  }
  groups.forEach((group, k) => {
    const first = k === 0;
    for (const s of group) if (s.good.length > 1) s.at = s.good.reduce((a, b) => { const v = (q) => (across ? q[1] : q[0]) * (first ? 1 : -1); return v(b) < v(a) - size ? b : a; });
    const key = across ? 0 : 1, start = (s) => (across ? s.wide / 2 : size * 0.6);
    group.sort((a, b) => a.at[key] - b.at[key]);
    const place = () => {
      const at = spread(group.map((s) => s.at[key] - start(s)), group.map((s) => s.room), across ? margin : top, across ? W - margin + size * 1.5 : H - bottom + gap);
      group.forEach((s, i) => {
        s.pos = at[i];
        if (across) {
          const y = first ? top + s.tall : H - bottom - s.tall, x = Math.max(s.pos + size * 0.5, Math.min(s.pos + s.wide - size * 0.5, s.at[0]));
          s.from = [x, first ? y + size * 0.1 : y - size * 0.2];
        } else s.from = [first ? margin + s.wide + size * 0.4 : W - margin - s.wide - size * 0.4, s.pos + size * 0.66];
        s.elbow = across ? [s.from[0], s.from[1] + (first ? 1 : -1) * size * 0.9] : [first ? Math.max(s.from[0], Math.min(s.from[0] + size * 1.4, s.at[0])) : Math.min(s.from[0], Math.max(s.from[0] - size * 1.4, s.at[0])), s.from[1]];
      });
    };
    place();
    // neighbours whose lines cross change places
    for (let pass = 0; pass < 40; pass++) {
      let swapped = false;
      for (let i = 0; i + 1 < group.length; i++) {
        const [a, b] = [group[i], group[i + 1]];
        if (!cross(a.elbow, a.at, b.elbow, b.at)) continue;
        [group[i], group[i + 1]] = [b, a]; place(); swapped = true;
        if (cross(b.elbow, b.at, a.elbow, a.at)) { [group[i], group[i + 1]] = [a, b]; place(); swapped = false; }
      }
      if (!swapped) break;
    }
    for (const s of group) {
      const x = across ? s.pos : first ? margin : W - margin, y = across ? (first ? top : H - bottom - s.tall) : s.pos;
      s.text.setAttribute('x', x); s.text.setAttribute('y', y + size * 0.95);
      s.text.setAttribute('text-anchor', !across && !first ? 'end' : 'start');
      for (const t of s.text.children) if (t.hasAttribute('x')) t.setAttribute('x', x);
      const d = `M${s.from} L${s.elbow} L${s.at}`;
      make('path', { d, stroke: halo, 'stroke-width': size * 0.2, opacity: 0.85 }, lead);
      make('path', { d, stroke: colour, 'stroke-width': Math.max(1, size * 0.06) }, lead);
      make('circle', { cx: s.at[0], cy: s.at[1], r: size * 0.18, fill: colour, stroke: halo, 'stroke-width': size * 0.09 }, lead);
      const b = s.text.getBBox();
      if (b.x < 0 || b.y < 0 || b.x + b.width > W || b.y + b.height > H) hidden.push({ ...s, title: `${s.title} (sticks out)` });
    }
  });
  return hidden;
}
