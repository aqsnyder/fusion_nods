#!/usr/bin/env python3
"""padheat: how hot a board gets when soft pads lead part of its heat into a metal wall.

    python3 hw/tools/padheat.py hw/<board>          needs kicad-physics (hw/requirements-tools.txt)

kicad-physics gives every point of a face the same heat transfer, so it can't describe a pad. This runs its solver on the
same board with the pads of <board>.pads.toml put in: where a pad lies, heat goes through it into the wall, everywhere else
to the air, as in the tool. Each [[case]] of that file is a [[heat]] table of <board>.physics.toml with two more keys:

    wall_C = 41                       the wall's temperature (the air's is ambient_C)
    pads = [{ side = "bottom", box = [-12.6, -3.6, -8.6, 0.5], mm = 1.0, W_mK = 6.2 }]
                                      box: x0, y0, x1, y1 in mm from the board's middle, x to the right and y down, seen from the top

It prints a table and writes nothing. A pad's two contact faces are taken as perfect, so allow a few kelvin.
"""
import os
import sys
import tomllib

import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import LinearOperator, cg

from kicad_physics import board as kboard
from kicad_physics.checks import thermal
from kicad_physics.geometry import Copper
from kicad_physics.solvers import heat


def middle(b):
    xs, ys = zip(*(p for line in b.edge for p in line))
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def solve(b, copper, cfg, case, cache):
    mesh = float(case.get('mesh', 0.5))
    model = thermal._model(b, copper, cfg, mesh, cache)
    h = float(case.get('h_W_m2K', thermal.STILL_AIR)) * 1e-6
    lap, top, bottom = heat.matrix(model, h, h)
    cx, cy = middle(b)
    extra, into = np.zeros(model.size), []
    for p in case.get('pads', []):
        x0, y0, x1, y1 = p['box']
        x, y = model.xy[:, 0] - cx, model.xy[:, 1] - cy
        layer = 0 if p['side'] == 'top' else len(b.copper) - 1
        mine = np.flatnonzero((model.on == layer) & (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1))
        g = (float(p['W_mK']) / float(p['mm']) * 1e-3 - h) * model.mm2[mine]
        extra[mine] += g
        into.append((p, mine, g))
    wall = float(case.get('wall_C', case['ambient_C'])) - float(case['ambient_C'])
    q = extra * wall
    sources = [(k, thermal._pads(b, k), float(w)) for k, w in case['watts'].items()]
    load, _, _ = thermal._load(model, sources, [])
    for node, w in load:
        q[node] += w
    a = (lap + diags(extra, format='csr')).tocsr()
    d = a.diagonal()
    live = d > 0
    rise = np.zeros(model.size)
    x, info = cg(a[live][:, live], q[live], rtol=1e-10, maxiter=200_000,
                 M=LinearOperator((live.sum(),) * 2, lambda v: v / d[live]))
    if info:
        raise SystemExit('the solve did not settle')
    rise[live] = x
    amb = float(case['ambient_C'])
    parts = sorted(((r + amb, ref) for ref, (r, *_) in thermal._part_rises(b, model, rise).items()), reverse=True)
    through = [float((g * (rise[mine] - wall)).sum()) for _, mine, g in into]
    return parts, through, sum(w for _, _, w in sources)


def main(folder):
    name = os.path.basename(os.path.normpath(folder))
    b = kboard.load(os.path.join(folder, name + '.kicad_pcb'))
    copper = Copper(b)
    cfg = tomllib.load(open(os.path.join(folder, name + '.physics.toml'), 'rb'))
    cases = tomllib.load(open(os.path.join(folder, name + '.pads.toml'), 'rb'))['case']
    cache = {}
    print('| Case | Heat (W) | Through the pads (W) | Hottest parts (°C) |\n|---|---|---|---|')
    for case in cases:
        parts, through, total = solve(b, copper, cfg, case, cache)
        print('| %s | %.2f | %s | %s |' % (case['name'], total, ', '.join('%.2f' % t for t in through) or '–',
                                           ', '.join('%s %.0f' % (ref, c) for c, ref in parts[:4])))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
