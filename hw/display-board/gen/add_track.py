#!/usr/bin/env python3
"""add_track: the router's input for one more track of a net, with everything already routed held in place.

    python3 add_track.py WORK NET WIDTH X0,Y0 X1,Y1 > extra.in      (points on two pads of the net, top layer)
    route < extra.in >> WORK/route.out

The router joins each net once, as a tree. A supply that feeds J2 at both ends needs a second way round: see README.md.
"""
import sys

work, net, width, *ends = sys.argv[1:]
read = lambda name: [ln.split() for ln in open('%s/%s' % (work, name), encoding='utf-8')]    # noqa: E731
rows = read('route.in')
out = [r for r in rows if r[0] in ('area', 'layers')] + [['net', net, width, '0.5', '0.15']]
for g, p in enumerate(ends):
    x, y = map(float, p.split(','))
    out.append(['term', net, str(g), '1'] + ['%.3f' % v for v in (x - 0.03, y - 0.15, x + 0.03, y + 0.15)])
out += [r for r in rows if r[0] in ('block', 'seg')]
for r in read('route.out'):
    if r[0] == 'track':
        out.append(['seg', r[1], str(1 << int(r[2])), '0.15'] + r[4:8] + ['%g' % (float(r[3]) / 2)])
    elif r[0] == 'via':
        out.append(['seg', r[1], '7', '0.15'] + r[2:4] * 2 + ['%g' % (float(r[4]) / 2)])
print('\n'.join(' '.join(r) for r in out))
