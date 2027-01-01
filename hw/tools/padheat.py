#!/usr/bin/env python3
"""padheat: how hot a board gets when soft pads lead part of its heat into a metal wall.

    python3 hw/tools/padheat.py hw/<board>          needs kicad-physics (hw/requirements-tools.txt); writes hw/<board>/<board>.pads/
    python3 hw/tools/padheat.py hw/<board> --check  is the record about the board as it is now? Needs nothing but Python

kicad-physics gives every point of a face the same heat transfer, so it can't describe a pad. This runs its solver on the
same board with the pads of <board>.pads.toml put in: where a pad lies, heat goes through it into the wall, everywhere else
to the air, as in the tool. Each [[case]] of that file is a [[heat]] table of <board>.physics.toml with two more keys:

    wall_C = 41                       the wall's temperature (the air's is ambient_C)
    pads = [{ side = "bottom", box = [-12.6, -3.6, -8.6, 0.5], mm = 0.8, W_mK = 6.2 }]
                                      box: x0, y0, x1, y1 in mm from the board's middle, x to the right and y down, seen from the top

A pad's two contact faces are taken as perfect, so allow a few kelvin.

Where the pad lies on a chip and not on the board, the heat goes through the chip, both ways: its own into the wall and the
board, and the board's into the wall. Such chips stand in a table of their own instead of in watts:

    [case.through]
    U7 = { W = 0.40, board_K_W = 26.9, wall_K_W = 51.4 }
                                      what it gives off, and the K/W from inside the chip down to the board and, with the
                                      pad, up to the wall

    makers = true                     no part's pads may get warmer than its maker allows, by order/climate.csv
    also = ["U11"]                    the record lists the ten warmest parts, and these
"""
import csv
import hashlib
import json
import os
import re
import sys
import tomllib


def files(folder):
    """What a record depends on: the board, its physics settings (the build) and the pads."""
    name = os.path.basename(os.path.normpath(folder))
    return name, {end: os.path.join(folder, name + end) for end in ('.kicad_pcb', '.physics.toml', '.pads.toml')}


def digests(paths):
    return {os.path.basename(p): hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in paths.values()}


def state(folder):
    """("ok", "stale", "missing" or "failing", why) of the board's record."""
    name, paths = files(folder)
    at = os.path.join(folder, name + '.pads', 'summary.json')
    if not os.path.exists(at):
        return 'missing', f'no {name}.pads/: python3 hw/tools/padheat.py hw/{name}'
    record = json.load(open(at, encoding='utf-8'))
    changed = [f for f, d in digests(paths).items() if record['files'].get(f) != d]
    if changed:
        return 'stale', f"{name}.pads/: {', '.join(changed)} changed since"
    over = [c['name'] for c in record['heat'] if c['status'] != 'ok']
    return ('failing', 'too hot: ' + '; '.join(over)) if over else ('ok', '')


def allowed(board):
    """{ref: (part number, the highest temperature its maker allows)} of every part with a number in the board file."""
    with open(os.path.join(os.path.dirname(__file__), '..', '..', 'order', 'climate.csv'), encoding='utf-8') as f:
        rows = [(re.compile(row['Part numbers']), float(row['To (°C)'])) for row in csv.DictReader(f)]
    out, ref = {}, None
    for key, value in re.findall(r'\(property "(Reference|MPN)" "([^"]*)"', open(board, encoding='utf-8').read()):
        if key == 'Reference':
            ref = value
        elif value:
            top = [top for part, top in rows if part.fullmatch(value)]
            if not top:
                raise SystemExit(f'{value} is not in order/climate.csv')
            out[ref] = value, top[0]
    return out


def solve(b, copper, cfg, case, cache, makers=None):
    """One case in the shape of kicad-physics's own heat results, and what its picture needs. makers is what allowed() returns."""
    import numpy as np
    from kicad_physics.checks import thermal
    from kicad_physics.solvers import heat
    from scipy.sparse import diags
    from scipy.sparse.linalg import LinearOperator, cg
    model = thermal._model(b, copper, cfg, float(case.get('mesh', 0.5)), cache)
    amb, h = float(case['ambient_C']), float(case.get('h_W_m2K', thermal.STILL_AIR))
    lap, _, _ = heat.matrix(model, h * 1e-6, h * 1e-6)
    xs, ys = zip(*(p for line in b.edge for p in line))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    extra, into = np.zeros(model.size), []
    for p in case.get('pads', []):
        x0, y0, x1, y1 = p['box']
        x, y = model.xy[:, 0] - cx, model.xy[:, 1] - cy
        layer = 0 if p['side'] == 'top' else len(b.copper) - 1
        mine = np.flatnonzero((model.on == layer) & (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1))
        g = (float(p['W_mK']) / float(p['mm']) * 1e-3 - h * 1e-6) * model.mm2[mine]
        extra[mine] += g
        into.append((p, mine, g))
    wall = float(case.get('wall_C', amb)) - amb
    q = extra * wall
    sources = [(k, thermal._pads(b, k), float(w)) for k, w in case['watts'].items()]
    load, _, _ = thermal._load(model, sources, [])
    for node, w in load:
        q[node] += w
    chips = {}
    for ref, t in case.get('through', {}).items():      # a chip between the board and the wall is a source with a resistance
        down, up = float(t['board_K_W']), float(t['wall_K_W'])
        chips[ref] = thermal._load(model, [(ref, thermal._pads(b, ref), 1.0)], [])[0], float(t['W']), down, up
        sources.append((ref, thermal._pads(b, ref), float(t['W'])))
        for node, share in chips[ref][0]:
            extra[node] += share / (down + up)
            q[node] += share * (float(t['W']) * up + wall) / (down + up)
    a = (lap + diags(extra, format='csr')).tocsr()
    d = a.diagonal()
    live = d > 0
    rise = np.zeros(model.size)
    rise[live], info = cg(a[live][:, live], q[live], rtol=1e-10, maxiter=200_000, M=LinearOperator((live.sum(),) * 2, lambda v: v / d[live]))
    if info:
        raise SystemExit('the solve did not settle')
    k = int(np.argmax(rise[:model.n_cu]))
    top, layer, (x, y) = float(rise[k]), b.copper[model.on[k]], model.xy[k]
    near = min((p for p in b.all_pads() if layer in p.layers), key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2)
    parts = sorted(((r[0], ref) for ref, r in thermal._part_rises(b, model, rise).items()), reverse=True)
    result = {'name': case['name'], 'status': 'ok' if amb + top <= float(case.get('max_C', 1e9)) else 'over', 'ambient_C': amb,
              'wall_C': amb + wall, 'h_W_m2K': h, 'mesh_mm': model.mesh, 'heat_W': round(sum(w for _, _, w in sources), 4),
              'pads': [{**p, 'through_W': round(float((g * (rise[mine] - wall)).sum()), 3)} for p, mine, g in into],
              'through': [],
              'hottest_C': round(amb + top, 1), 'rise_K': round(top, 1),
              'hottest': {'layer': layer, 'x': round(float(x), 2), 'y': round(float(y), 2), 'near': near.ref},
              'parts': [{'ref': ref, 'C': round(amb + r, 1)} for r, ref in parts[:10]]}
    if 'also' in case:
        rises = {ref: r for r, ref in parts}
        result['also'] = [{'ref': ref, 'C': round(amb + rises[ref], 1)} for ref in case['also']]
    for ref, (nodes, w, down, up) in chips.items():
        under = sum(rise[node] * share for node, share in nodes)
        chip = (under / down + wall / up + w) / (1 / down + 1 / up)
        result['through'].append({'ref': ref, 'W': w, 'board_K_W': down, 'wall_K_W': up, 'through_W': round(float((chip - wall) / up), 3),
                                  'chip_C': round(float(amb + chip), 1)})
    if 'max_C' in case:
        result['max_C'] = float(case['max_C'])
    if makers:
        tight = sorted((makers[ref][1] - amb - r, ref) for r, ref in parts if ref in makers)
        result['makers'] = [{'ref': ref, 'part': makers[ref][0], 'C': round(makers[ref][1] - left, 1), 'max_C': makers[ref][1]} for left, ref in tight[:12]]
        if case.get('makers') and tight[0][0] < 0:
            result['status'] = 'over'
    return result, thermal.Solved(model=model, rise=rise, ambient=amb, sources=sources, hottest=(layer, float(x), float(y)), rails=[])


def main(folder):
    from kicad_physics import board as kboard, plot
    from kicad_physics.geometry import Copper
    name, paths = files(folder)
    b = kboard.load(paths['.kicad_pcb'])
    copper = Copper(b)
    cfg, pads = (tomllib.load(open(paths[k], 'rb')) for k in ('.physics.toml', '.pads.toml'))
    out = os.path.join(folder, name + '.pads')
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):
        os.remove(os.path.join(out, old))
    cache, results, makers = {}, [], allowed(paths['.kicad_pcb'])
    print('| Case | Heat (W) | Through the pads (W) | Hottest parts (°C) | Nearest to what their makers allow (°C) |\n|---|---|---|---|---|')
    for i, case in enumerate(pads['case'], 1):
        r, solved = solve(b, copper, cfg, case, cache, makers)
        r['plot'] = f"heat{i}_{re.sub(r'[^A-Za-z0-9]+', '_', r['name'])[:48].strip('_')}.png"
        plot.heat(b, solved, r, os.path.join(out, r['plot']))
        results.append(r)
        print('| %s | %.2f | %s | %s | %s |' % (r['name'], r['heat_W'], ', '.join('%.2f' % p['through_W'] for p in r['pads'] + r['through']) or '–',
                                                ', '.join('%s %.1f' % (p['ref'], p['C']) for p in r['parts'][:4] + r.get('also', [])),
                                                ', '.join('%s %.1f of %g' % (p['ref'], p['C'], p['max_C']) for p in r['makers'][:6])))
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump({'made_by': "hw/tools/padheat.py, on kicad-physics's solver", 'files': digests(paths), 'heat': results}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    return any(r['status'] != 'ok' for r in results)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--check']
    if len(args) != 1:
        raise SystemExit(__doc__)
    if '--check' in sys.argv:
        word, why = state(args[0])
        print(word, why)
        sys.exit(word != 'ok')
    sys.exit(main(args[0]))
