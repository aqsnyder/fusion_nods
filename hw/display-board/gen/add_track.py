#!/usr/bin/env python3
"""add_track: the router's input for one more track of a net, with everything already routed held in place.

    python3 add_track.py WORK NET WIDTH X0,Y0 X1,Y1 > extra.in      (points on two pads of the net, top layer, or on vias of it)
    route < extra.in >> WORK/route.out

The router joins each net once, as a tree. A supply that feeds J2 at both ends needs a second way round: see README.md.
"""
import sys

work, net, width, *ends = sys.argv[1:]
read = lambda name: [ln.split() for ln in open('%s/%s' % (work, name), encoding='utf-8')]    # noqa: E731
rows = read('route.in')
answer = read('route.out')
holes = [tuple(map(float, r[2:4])) for r in answer if r[0] == 'via' and r[1] == net]
holes += [tuple(map(float, r[4:6])) for r in rows if r[0] == 'seg' and r[1:3] == [net, '7']]
out = [r for r in rows if r[0] in ('area', 'layers')] + [['net', net, width, '0.5', '0.15']]
for g, p in enumerate(ends):
    x, y = map(float, p.split(','))
    via = any(abs(x - a) < 0.01 and abs(y - b) < 0.01 for a, b in holes)                    # it reaches every layer
    dx, dy = (0.05, 0.05) if via else (0.03, 0.15)
    out.append(['term', net, str(g), '7' if via else '1'] + ['%.3f' % v for v in (x - dx, y - dy, x + dx, y + dy)])
out += [r for r in rows if r[0] in ('block', 'seg')]
for r in answer:
    if r[0] == 'track':
        out.append(['seg', r[1], str(1 << int(r[2])), '0.15'] + r[4:8] + ['%g' % (float(r[3]) / 2)])
    elif r[0] == 'via':
        out.append(['seg', r[1], '7', '0.15'] + r[2:4] * 2 + ['%g' % (float(r[4]) / 2)])
print('\n'.join(' '.join(r) for r in out))
