#!/usr/bin/env python3
"""design: the screen adapter's pin tables. Nothing is written; run it to check them and to print the pin map.

KIT is the 40-way connector to the development kit, POD the 30-way screen cable, wire for wire as on the main board (`pod` in
hw/main-board/gen/design.py). The kit's connectors P3 and P4 are wired alike: each brings two MIPI transmitters with five lanes.
Efinix's names come from the kit's user guide, tables 5 and 6, and from its schematics; the balls from the FPGA's pin table.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = os.path.join(HERE, '..', '..', 'main-board', 'gen', 'ti180_j484.csv')

# ---------------------------------------------------------------- the screen cable
POD = {1: 'POD_EN', 4: 'GND', 9: 'GND', 22: 'GND', 25: 'POD_RST_N', 26: 'VPOD', 27: 'VPOD', 28: 'VPOD', 29: 'POD_SDA', 30: 'POD_SCL'}
PAIR = {('A', 'D3'): 2, ('A', 'D0'): 5, ('A', 'CLK'): 7, ('A', 'D1'): 10, ('A', 'D2'): 12,         # P on this contact, N on the next
        ('B', 'D3'): 14, ('B', 'D0'): 16, ('B', 'CLK'): 18, ('B', 'D1'): 20, ('B', 'D2'): 23}
for (_p, _lane), _n in PAIR.items():
    POD[_n], POD[_n + 1] = 'DSI_%s_%s_P' % (_p, _lane), 'DSI_%s_%s_N' % (_p, _lane)

# ---------------------------------------------------------------- the kit
# The order in which the kit's lanes 0 to 4 meet the cable without a crossing. Every pair arrives turned over, the kit's positive half on
# the cable's negative one: lane and polarity are settings of the FPGA's MIPI block.
ORDER = ('D2', 'D1', 'CLK', 'D0', 'D3')
FIRST = {'A': (7, 13, 19, 25, 31), 'B': (2, 8, 14, 20, 26)}         # the kit's positive half of each lane; its negative one is two pins on
KIT = {1: '+3V3', 3: '+5V_KIT', 32: 'POD_EN', 34: 'POD_RST_N', 38: 'POD_SDA', 40: 'POD_SCL'}
for _p, _pins in FIRST.items():
    for _lane, _n in zip(ORDER, _pins):
        KIT[_n], KIT[_n + 2] = 'DSI_%s_%s_N' % (_p, _lane), 'DSI_%s_%s_P' % (_p, _lane)
KIT_GND = (5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35, 36)
KIT_NC = (37, 39)

# What the FPGA calls each pin of the two connectors. The four slow lines get there only when 0 ohm resistors are fitted that the kit is
# sold without; by default the same pins of the FPGA lead to the FMC connector. J4 and J5 take the lines by wire instead.
FPGA = {'P3': {32: 'GPIOT_P_15', 34: 'GPIOT_N_15', 38: 'GPIOT_P_17', 40: 'GPIOT_N_17'},
        'P4': {32: 'GPIOT_P_18', 34: 'GPIOT_N_18', 38: 'GPIOB_P_18', 40: 'GPIOB_N_18'}}
FIT = {'P3': {32: 'R163', 34: 'R164', 38: 'R171', 40: 'R172'}, 'P4': {32: 'R175', 34: 'R176', 38: 'R189', 40: 'R190'}}
WIRE = {'J4': {1: 'POD_EN', 2: 'GND', 3: 'POD_RST_N'}, 'J5': {1: 'POD_SDA', 2: 'GND', 3: 'POD_SCL'}}
for _c, _blocks in (('P3', (0, 1)), ('P4', (2, 3))):
    for _p, _b in zip('AB', _blocks):
        for _k, _n in enumerate(FIRST[_p]):
            FPGA[_c][_n], FPGA[_c][_n + 2] = 'MIPI%d_TXDP%d' % (_b, _k), 'MIPI%d_TXDN%d' % (_b, _k)


def balls():
    """The FPGA's pin table: name as in FPGA -> (full name, ball, bank)."""
    out = {}
    for r in csv.DictReader(open(PINS, encoding='utf-8')):
        name = r['name']
        key = name if name.startswith('MIPI') else '_'.join(name.split('_')[:3])
        out[key] = (name, r['ball'], r['bank'].replace('BANK', ''))
    return out


def pin_map(connector):
    """Rows of (kit pin, net, cable contact, FPGA pin, ball, bank) for one connector of the kit."""
    table, contact = balls(), {net: n for n, net in POD.items()}
    for n in sorted(FPGA[connector]):
        yield (n, KIT[n], contact.get(KIT[n], '')) + table[FPGA[connector][n]]


def check():
    assert sorted(POD) == list(range(1, 31)), 'cable contacts'
    assert sorted([*KIT, *KIT_GND, *KIT_NC]) == list(range(1, 41)), 'kit pins'
    lanes = [v for v in KIT.values() if v.startswith('DSI_')]
    assert len(lanes) == len(set(lanes)) == 20 and set(lanes) == {v for v in POD.values() if v.startswith('DSI_')}, 'every lane once'
    slow = {n: net for n, net in KIT.items() if net.startswith('POD_')}
    assert set(slow.values()) == {net for h in WIRE.values() for net in h.values() if net != 'GND'}, 'slow lines by wire'
    for c in FPGA:
        assert set(FPGA[c]) == {n for n in KIT if n > 3} | {2} and set(FIT[c]) == set(slow), c
        rows = list(pin_map(c))
        assert all(r[5] in ('2B', '4B') for r in rows if not r[1].startswith('DSI_')), 'the slow lines need banks at 1.8 V'
        clock = {r[0]: r[3] for r in rows if '_CLK_' in r[1]}
        assert {v[-1] for v in clock.values()} == {'2'}, 'the clock lane is the third in both ports'


check()
if __name__ == '__main__':
    print('| J1 pin | Net | J2 contact | On P3 | Ball | On P4 | Ball |\n|---|---|---|---|---|---|---|')
    for a, b in zip(pin_map('P3'), pin_map('P4')):
        print('| %d | `%s` | %s | %s | %s | %s | %s |' % (a[:3] + a[3:5] + b[3:5]))
