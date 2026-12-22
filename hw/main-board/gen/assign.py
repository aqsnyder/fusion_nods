#!/usr/bin/env python3
"""assign: choose the FPGA ball of every signal that may move, nearest first, and write assign.json.

    python3 hw/main-board/gen/assign.py          (needs numpy and scipy)

What may move: a GPIO inside its voltage group, a bit of the memory bus inside its byte, a lane inside a MIPI port
(the Ti180's MIPI blocks take any lane on any pair, with either polarity). design.py reads assign.json, so run this
only when the placement changes, then gen_sch.py and layout.py.
"""
import csv
import itertools
import json
import math
import os

import numpy as np
from scipy.optimize import linear_sum_assignment

import place as P
from assign_core import CORE, CORE_SLOW

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = list(csv.DictReader(open(os.path.join(HERE, 'ti180_j484.csv'))))
BALL = {p['name']: p['ball'] for p in PINS}
DRAM = {r['name']: r['ball'] for r in csv.DictReader(open(os.path.join(HERE, 'lpddr4_200ball.csv')))
        if r['name'] not in ('VSS', 'VDD1', 'VDD2', 'VDDQ', 'NC', 'DNU')}

CAM = {23: 'INCK', 21: 'XVS', 20: 'XHS', 18: 'XCLR', 17: 'SCL', 16: 'SDA', 15: 'EN'}
POD = {1: 'EN', 25: 'TE', 26: 'RST_N', 29: 'SDA', 30: 'SCL'}
STROBE = {'FLOOD_STROBE': (-33, -4), 'SPOT_STROBE': (-33, -4)}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def crossing(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def match(targets, balls, where, weight=1.5, ok=lambda s, b: True):
    """signal -> ball: shortest total, then swaps while they take crossings out."""
    sig = sorted(targets)
    cost = np.array([[dist(targets[s], where(b)) if ok(s, b) else 1e4 for b in balls] for s in sig])
    r, c = linear_sum_assignment(cost)
    pick = {sig[i]: balls[j] for i, j in zip(r, c)}

    def score(p):
        seg = [(targets[s], where(b)) for s, b in p.items()]
        return sum(dist(*s) for s in seg) + weight * sum(crossing(*a, *b) for a, b in itertools.combinations(seg, 2))
    best, moved = score(pick), True
    while moved:
        moved = False
        for a, b in itertools.combinations(sig, 2):
            if not (ok(a, pick[b]) and ok(b, pick[a])):
                continue
            q = dict(pick, **{a: pick[b], b: pick[a]})
            s = score(q)
            if s < best - 1e-6:
                pick, best, moved = q, s, True
    return pick


def main():
    out = {}
    # ---- memory: bits inside a byte; the DM ball and the strobes stay
    for byte in range(4):
        ch, k = 'AB'[byte // 2], byte % 2
        targets = {'DQ%d_%s' % (8 * k + i, ch): P.dram_ball(DRAM['DQ%d_%s' % (8 * k + i, ch)]) for i in range(8)}
        balls = [BALL['DDR_DQ[%d]' % (8 * byte + i)] for i in range(8)]
        got = match(targets, balls, P.fpga_ball)
        for s, b in got.items():
            out[b] = 'DDR_' + s
    # ---- the thermal core's video in bank 2B, its slow lines in bank 3A
    b2 = [p['ball'] for p in PINS if p['bank'] == 'BANK2B' and p['name'].startswith('GPIO')]
    name = {p['ball']: p['name'] for p in PINS}
    got = match({v: P.fh26_pin(P.CORE, k) for k, v in CORE.items()}, b2, P.fpga_ball,
                ok=lambda s, b: s != 'CMOS_PCLK' or ('CLK' in name[b] and name[b].endswith('_P')))
    out.update({b: s for s, b in got.items()})
    b3 = [p['ball'] for p in PINS if p['bank'] == 'BANK3A' and p['name'].startswith('GPIO')]
    got = match({v: P.fh26_pin(P.CORE, k) for k, v in CORE_SLOW.items()}, b3, P.fpga_ball)
    out.update({b: s for s, b in got.items()})
    # ---- cameras, pods and strobes in what is left of banks 3 and 4
    targets = {}
    for side, cam, pod in (('L', P.CAM_L, P.POD_L), ('R', P.CAM_R, P.POD_R)):
        targets.update({'CAM_%s_%s' % (side, s): P.fh26_pin(cam, k) for k, s in CAM.items()})
        targets.update({'POD_%s_%s' % (side, s): P.pod_pin(pod, k) for k, s in POD.items()})
    targets.update(STROBE)
    free = [p['ball'] for p in PINS if p['bank'] in ('BANK3A', 'BANK3B', 'BANK4A', 'BANK4B') and p['ball'] not in out
            and p['name'].startswith('GPIO') and not any(k in p['name'] for k in ('CBSEL', 'TEST_N', 'NSTATUS', 'SSU_N'))]
    got = match(targets, free, P.fpga_ball, 0.5)
    out.update({b: s for s, b in got.items()})
    # ---- MIPI lanes: the order round the corner. Pairs that run outermost reach the contact furthest away.
    lanes = {}

    def pair(block, d, lane):
        a, b = BALL['MIPI%d_%sDP%d' % (block, d, lane)], BALL['MIPI%d_%sDN%d' % (block, d, lane)]
        (xa, ya), (xb, yb) = P.fpga_ball(a), P.fpga_ball(b)
        return (xa + xb) / 2, (ya + yb) / 2
    order = '12345'                                           # the FPGA can put any lane, or the clock, on any pair
    for net, block, key in (('DSI_R1', 0, 1), ('DSI_R2', 1, 1), ('DSI_L1', 2, 1), ('DSI_L2', 3, 1)):
        # contacts from the wearer's right to the left; pairs from the front (right pod) or from the rear (left pod)
        ls = sorted(range(5), key=lambda l: (key * pair(block, 'TX', l)[1], pair(block, 'TX', l)[0]))
        for f, l in zip(order, ls):
            lanes['%s_%s' % (net, f)] = (block, 'TX', l)
    for net, block in (('CSI_R', 2), ('CSI_L', 3)):
        # J6/J7 from the wearer's right to the left: D3 (25), D1, clock, D2, D0 (38)
        ls = sorted(range(5), key=lambda l: pair(block, 'RX', l)[1])
        for f, l in zip(('D3', 'D1', 'CK', 'D2', 'D0'), ls):
            lanes['%s_%s' % (net, f)] = (block, 'RX', l)
    for net, (block, d, l) in lanes.items():
        for q in 'PN':
            out[BALL['MIPI%d_%sD%s%d' % (block, d, q, l)]] = '%s_%s' % (net, q)
    json.dump(dict(sorted(out.items(), key=lambda kv: (len(kv[0]), kv[0]))), open(os.path.join(HERE, 'assign.json'), 'w'), indent=1)
    print('%d balls assigned' % len(out))
    print(' '.join('%s=%s' % (k, v) for k, v in out.items() if not v.startswith(('DDR', 'CMOS', 'DSI', 'CSI'))))


if __name__ == '__main__':
    main()
