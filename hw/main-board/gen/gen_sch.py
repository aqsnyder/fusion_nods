#!/usr/bin/env python3
"""gen_sch: draw the main board's design sheets from design.py, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/main-board/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/main-board

The schematic is this script's output: change design.py for a connection, this file for the drawing. Every pin gets
its net from design.py as a label, so a sheet cannot disagree with the table. Positions are in steps of 2.54 mm.
"""
import io
import json
import os

import design
import shared

G = shared.gen_sch()
TOP = G.TOP
P = design.parts()
DONE = set()
FLAGGED = set()
NEED_FLAG = ('VBAT', 'VBUS', 'GND', '+0V95_A', '+0V85_PLL', '+1V8_MIPI')


class Page(G.Page):
    def new(self, ref, unit=1):
        q = P[ref]
        kw = {}
        fp = q.fp
        if not q.mpn:
            kw['in_bom'] = False
        self.add(ref, q.lib, q.value, fp, q.mpn, q.mfr, fields=dict(q.fields), unit=unit, **kw)
        DONE.add(ref)

    def net_at(self, at, name, side):
        if name == 'GND' and side == 'down':
            self.gnd(at)
        else:
            self.gl(name, at, side)
        if name in NEED_FLAG and name not in FLAGGED:
            FLAGGED.add(name)
            self.flags = getattr(self, 'flags', []) + [name]

    def chip(self, ref, x, y, unit=1, stub=1, **kw):
        """A chip or connector with a labelled stub on every pin."""
        q = P[ref]
        self.new(ref, unit)
        part = self.put(ref, x, y, unit=unit, **kw)
        seen = {}
        for num, pin in part.pins.items():
            seen.setdefault(pin['at'], []).append(num)
        for at, nums in seen.items():
            nets = {q.nets[n] for n in nums}
            assert len(nets) == 1, (ref, nums, nets)
            net = nets.pop()
            p = (at[0] / G.U, at[1] / G.U)
            if net is None:
                if any(part.pins[n]['type'] != 'no_connect' for n in nums):
                    self.nc(p)
                continue
            d = part.pins[nums[0]]['out']
            side = {(-1, 0): 'left', (1, 0): 'right', (0, -1): 'up', (0, 1): 'down'}[(round(d[0]), round(d[1]))]
            n = 0 if len(nums) > 2 else stub             # stacked supply pins take the label on the pin itself
            end = (p[0] + d[0] * n, p[1] + d[1] * n)
            if n:
                self.w(p, end)
            self.net_at(end, net, side)
        return part

    def row(self, ref, x, y, wide=8):
        """A two pin part lying down between its two labels; ground goes down."""
        q = P[ref]
        self.new(ref)
        a, b = q.nets['1'], q.nets['2']
        rot = 0 if q.lib.startswith('Device:D_') else 90
        part = self.put(ref, x + 1.5, y, rot, fields='split')
        p1, p2 = self.pin(part, '1'), self.pin(part, '2')
        if p1[0] > p2[0]:
            p1, p2, a, b = p2, p1, b, a
        for p, net, d in ((p1, a, -1), (p2, b, 1)):
            e = (p[0] + d, p[1])
            if net == 'GND':
                self.w(p, e, (e[0], e[1] + 0.5))
                self.net_at((e[0], e[1] + 0.5), 'GND', 'down')
            else:
                self.w(p, e)
                self.net_at(e, net, 'left' if d < 0 else 'right')

    def column(self, refs, x, y, pitch=4):
        for i, r in enumerate(refs):
            self.row(r, x, y + i * pitch)

    def bank(self, refs, x, y, pitch=5):
        """Capacitors of one rail side by side: the rail's label at the left, ground under each."""
        net = P[refs[0]].nets['1']
        assert all(P[r].nets['1'] == net and P[r].nets['2'] == 'GND' for r in refs), refs
        self.w((x - 1.5, y), (x + pitch * (len(refs) - 1), y)) if len(refs) > 1 else self.w((x - 1.5, y), (x, y))
        self.net_at((x - 1.5, y), net, 'left')
        for i, r in enumerate(refs):
            self.new(r)
            xx = x + i * pitch
            self.w((xx, y), (xx, y + 0.5))
            self.gnd(self.vert(r, xx, y + 0.5, fields='right'))

    def flag_row(self, x, y):
        for i, net in enumerate(getattr(self, 'flags', [])):
            xx = x + 11 * i
            self.w((xx, y), (xx + 2, y))
            self.flag((xx + 2, y))
            if net == 'GND':
                self.w((xx, y), (xx, y + 0.5))
                self.gnd((xx, y + 0.5))
            else:
                self.gl(net, (xx, y), 'left')


def beside(x, y, side='right'):
    """The two texts of a chip to the right or left of the ground symbol under it, which stands at (x, y)."""
    d, how = (0.8, 'left') if side == 'right' else (-0.8, 'right')
    return dict(ref_at=(G.m(x + d), G.m(y - 0.6), how), val_at=(G.m(x + d), G.m(y + 0.3), how))


def refs_of(prefix, net, lo=0, hi=999):
    out = [r for r, q in P.items() if r.startswith(prefix) and r[len(prefix):].isdigit() and lo <= int(r[len(prefix):]) <= hi
           and q.nets.get('1') == net]
    return sorted(out, key=lambda r: int(r[len(prefix):]))


# ================================================================ the sheets
def input_sheet(page):
    g = Page('Power input and USB', 'input.kicad_sch', page, ('Battery and USB-C in, priority power mux,', 'USB 2.0 switch between the MCU and the thermal core.'))
    g.block(8, TOP, 60, 56, 'BATTERY AND POWER MUX', 'Battery first (5.3 V to 8.4 V), USB-C 5 V when the battery is off or below 5.2 V')
    g.chip('J1', 22, 26)
    g.row('D1', 45, 22)
    g.chip('U13', 25, 45)
    g.column(['R4', 'R5', 'R6', 'C2', 'R7'], 46, 30, 5)
    g.block(62, TOP, 160, 56, 'USB-C', 'J2: service port. It runs the goggle on the bench and reaches the MCU, or the thermal core when USB_SEL is high')
    g.chip('J2', 80, 34)
    g.column(['R1', 'R2'], 100, 24)
    g.chip('U21', 104, 40, ref_at=(G.m(106), G.m(35.5)), val_at=(G.m(106), G.m(36.5)))
    g.chip('U20', 138, 30, **beside(138, 35))
    g.row('R3', 135, 44)
    g.chip('U18', 135, 50, fields='tl')
    g.bank(['C1'], 118, 48)
    g.bank(['C14'], 152, 48)
    g.block(8, 58, 100, 84, 'INPUT CAPACITORS AND VOLTAGE SENSE', 'Sense dividers for the MCU: battery 3.49:1, USB 2:1')
    g.bank(['C3'], 18, 66)
    g.bank(['C4'], 33, 66)
    g.bank(['C5', 'C6'], 48, 66, 6)
    g.column(['R8', 'R9', 'C7'], 73, 65, 5)
    g.column(['R10', 'R11'], 20, 75, 5)
    g.flag_row(48, 78)
    g.block(8, 86, 80, 102, 'BATTERY DATA LINES', 'The cable unplugs at the goggle, so these two contacts can be touched. U23 clamps a discharge, R127 and R128 hold back the rest')
    g.chip('U23', 27, 95)
    g.row('R127', 56, 93, 4)
    g.row('R128', 56, 97, 4)
    g.callout('CAUTION: TWO SUPPLIES\nThe battery and USB-C may both be present. U13 blocks reverse current both ways. Its limit is '
              '2.5 A, above the 2.24 A limit of board E, so the pack trips first.', 104, 60, 54, 'caution')
    return g


def converters_sheet(page):
    g = Page('Converters', 'converters.kicad_sch', page, ('Seven TPSM82903 modules from VIN_SYS,', 'started in the order the Ti180 asks for.'))
    text = {'U6': 'Always on, 3.398 V for the core', 'U7': 'FPGA core, 0.962 V', 'U8': 'Memory PHY, 0.859 V',
            'U9': 'FPGA I/O, flash, LPDDR4 VDD1', 'U10': 'LPDDR4 and its PHY', 'U11': 'Screens', 'U12': 'Cameras'}
    for k, rail in enumerate(design.RAILS):
        ref, out = rail[0], rail[1]
        x, y = 8 + 38 * (k % 4), TOP + 40 * (k // 4)
        g.block(x, y, x + 37, y + 39, out + '  ' + text[ref])
        g.chip(ref, x + 18, y + 9, fields='tl')
        n = 20 + 10 * k
        rs = [r for r in ('R%d' % n, 'R%d' % (n + 1), 'R%d' % (n + 2)) if r in P]
        g.column(rs, x + 17, y + 19, 4)
        g.bank(['C%d' % n], x + 9, y + 32)
        g.bank(['C%d' % (n + 1), 'C%d' % (n + 2)], x + 21, y + 32, 5)
        g.bank(['C%d' % (n + 3)], x + 31, y + 21)
    x, y = 8 + 38 * 3, TOP + 40
    g.callout('START ORDER (Ti180 DATA SHEET)\n1. VIN_SYS brings up +3V3. The MCU reads the battery, then raises PWR_EN.\n'
              '2. +0V95 and +0V85. Both good raises PG_CORE.\n3. +1V8 and +3V3_FPGA. PG_1V8 starts +1V1.\n4. SYS_PG releases '
              'CRESET_N through D2 and starts +5V3 and +3V8.\nEach soft start is about 1 ms.', x, y, 37, 'bringup')
    return g


def switches_sheet(page):
    g = Page('Switched rails', 'switches.kicad_sch', page, ('Load switches for the FPGA banks, the screens and', 'the thermal core; pulls of the power sequence.'))
    g.block(8, TOP, 160, 44, 'LOAD SWITCHES', 'One per load that must stay off until something is ready')
    for i, (ref, at, cap) in enumerate((('U14', 'C87', None), ('U15', 'C88', 'C11'), ('U16', 'C89', 'C12'))):
        x = 24 + 45 * i
        g.chip(ref, x, 25, fields='tl')
        g.bank([at], x - 9, 34)                                   # at its input
        if cap:
            g.bank([cap], x + 9, 34)
    g.block(8, 46, 160, 76, 'THERMAL CORE SUPPLY', 'Up to 1.03 A, up in 0.5 ms (FLIR wants 1 ms), before the FPGA has its own. U19 holds the core in reset until the FPGA is loaded, then lets go')
    g.chip('U19', 25, 58, ref_at=(G.m(25), G.m(61)), val_at=(G.m(25), G.m(62)))
    g.chip('U17', 65, 58, fields='tl')
    g.row('FB1', 95, 56)
    g.row('C8', 95, 63)
    g.bank(['C13'], 25, 68)
    g.bank(['C9'], 65, 68)
    g.bank(['C10'], 118, 64)
    g.block(8, 78, 86, 102, 'DEFAULTS', 'Everything is off until the MCU drives it')
    g.column(['R12', 'R13', 'R14', 'R15'], 25, 84, 4.5)
    g.column(['R16', 'R17', 'R18'], 60, 84, 4.5)
    g.bank(['C15', 'C16'], 74, 86, 5)
    return g


def control_sheet(page):
    g = Page('Microcontroller', 'control.kicad_sch', page, ('STM32G474: power, buttons, light levels, gauge, USB,', 'FPGA loading. Motion sensor. Cable to board F.'))
    g.block(8, TOP, 72, 70, 'MICROCONTROLLER', 'U4 runs from +3V3, which is on whenever a supply is present')
    g.chip('U4', 40, 42, **beside(40, 61))
    g.block(74, TOP, 118, 40, 'MOTION SENSOR', 'U5, on its own SPI port')
    g.chip('U5', 97, 28, **beside(97, 34))
    g.block(120, TOP, 160, 70, 'BOARD F', 'J3: buttons and light drivers. Pin n is pin 21 - n on board F')
    g.chip('J3', 138, 42)
    g.block(74, 42, 118, 70, 'PULLS')
    g.column(['R120', 'C96', 'R121', 'R122'], 92, 49, 5)
    g.block(8, 72, 100, 86, 'DECOUPLING', 'C90 to C92 one per supply corner, C94 and C95 at VDDA and VREF+')
    g.bank(['C90', 'C91', 'C92', 'C93', 'C94', 'C95'], 18, 79, 6)
    g.bank(['C97', 'C98'], 62, 79, 6)
    g.callout('SAFETY: INFRARED LIGHT\nILLUM_ARM and both levels come from the MCU, the strobes from the FPGA. Light needs all three. '
              'Board F pulls ILLUM_ARM low by itself.', 104, 73, 54, 'caution')
    return g


def config_sheet(page):
    g = Page('FPGA configuration', 'config.kicad_sch', page, ('Flash, clocks, JTAG and the serial links', 'between the Ti180 and the microcontroller.'))
    g.block(8, TOP, 80, 48, 'BANK 4C: CONFIGURATION', 'Active serial x4 from U3 at 1.8 V')
    g.chip('U1', 40, 30, unit=8)
    g.block(82, TOP, 160, 48, 'BANKS BL, BR, TL, TR: 3.3 V', 'The MCU holds JTAG and pulls it up, a SPI port and a UART')
    g.chip('U1', 119, 32, unit=9)
    g.block(8, 50, 80, 104, 'FLASH AND CONFIGURATION PULLS')
    g.chip('U3', 32, 63, **beside(33, 69))
    g.column(['R109', 'R110', 'R111', 'R112', 'R113'], 28, 78, 5)
    g.column(['R114', 'R115', 'R116', 'D2'], 60, 78, 5)
    g.bank(['C17'], 62, 62)
    g.block(82, 50, 160, 82, '27 MHZ', 'One oscillator for all the PLLs, two branches: front MIPI blocks, rear MIPI blocks and memory')
    g.chip('X1', 97, 64, **beside(97, 68))
    g.chip('U22', 127, 64, **beside(127, 68, 'left'))
    g.column(['R118', 'R119'], 140, 74, 4)
    g.bank(['C18', 'C19'], 95, 74, 6)
    return g


def io_sheet(page):
    g = Page('FPGA banks 2 to 4', 'banks.kicad_sch', page, ('1.8 V banks: thermal video, camera and screen control,', 'light strobes, reference resistors.'))
    g.block(8, TOP, 82, 46, 'BANK 2: THERMAL CORE VIDEO', '16 bits, clock and syncs straight from the core, 1.8 V')
    g.chip('U1', 45, 31, unit=5)
    g.block(84, TOP, 160, 74, 'BANK 3: CAMERAS, CORE CONTROL')
    g.chip('U1', 122, 46, unit=6)
    g.block(8, 48, 82, 98, 'BANK 4: SCREENS, STROBES')
    g.chip('U1', 45, 72, unit=7)
    g.block(84, 76, 160, 93, 'BANK REFERENCES', '10 k 1 % each')
    g.column(['R100', 'R101', 'R102'], 98, 82, 4)
    g.column(['R103', 'R104'], 125, 82, 4)
    return g


def cable_sheet(page):
    g = Page('Cameras and thermal core', 'cables.kicad_sch', page, ('Three FH26 flat cables. A pin here is', '40 minus the number on the other board.'))
    for i, (ref, t, s) in enumerate((('J6', 'LEFT CAMERA', 'Board B, wearer\'s left'), ('J8', 'THERMAL CORE', 'Flex to the Boson+; all signals 1.8 V'),
                                     ('J7', 'RIGHT CAMERA', 'Board B, wearer\'s right'))):
        x = 8 + 51 * i
        g.block(x, TOP, x + 50, 68, t, s)
        g.chip(ref, x + 26, 43)
    g.callout('CRITICAL: THERMAL CORE\nIts supply comes before the FPGA\'s, because that pulls all of its lines up until it is loaded. U19 holds CORE_RESET_N low until '
              'then. Later the FPGA may pull it low, but never up. The core\'s pins stand 1.98 V at most.', 8, 71, 72, 'critical')
    g.callout('CAMERAS\nKeep INCK, XVS, XHS, XCLR, SCL and SDA low or undriven while EN is low. Board B pulls EN and the first four down, against the '
              'FPGA\'s own pull-ups while it loads, and SCL and SDA up. After EN falls keep +3V8 on for 0.2 s: board B takes its rails down in order.', 84, 71, 72, 'info')
    return g


def mipi_sheet(page):
    g = Page('MIPI and screens', 'mipi.kicad_sch', page, ('Two four-lane DSI ports per eye, one CSI-2 port', 'per camera, 100 ohm pairs.'))
    g.block(8, TOP, 62, 36, 'TO THE RIGHT SCREEN')
    g.chip('U1', 35, 28, unit=1)
    g.block(64, TOP, 118, 36, 'TO THE LEFT SCREEN')
    g.chip('U1', 91, 28, unit=2)
    g.block(8, 38, 62, 80, 'FROM THE CAMERAS', 'MIPI2 right camera, MIPI3 left camera; MIPI0 and MIPI1 receivers are free')
    g.chip('U1', 35, 60, unit=3)
    g.block(64, 38, 112, 80, 'LEFT SCREEN CABLE', 'J4, pin n is pin 31 - n on board D')
    g.chip('J4', 89, 60)
    g.block(114, 38, 160, 80, 'RIGHT SCREEN CABLE', 'J5')
    g.chip('J5', 138, 60)
    g.block(120, TOP, 160, 36, 'SCREEN CONTROL BUS PULL-UPS')
    g.column(['R123', 'R124', 'R125', 'R126'], 143, 21, 4)
    g.callout('LANE ORDER\nThe Ti180 takes any lane on any pair of a port and either polarity, so the order at the FPGA follows the '
              'layout. Set it in the Interface Designer from gen/assign.json.', 8, 82, 70, 'layout')
    g.callout('SCREENS\nSwitch the two VPOD on one after the other, and raise POD_x_EN 0.5 s after its VPOD. Keep VPOD on for 0.5 s after '
              'POD_x_EN goes low. Board D takes the screen down in order in both cases, and also when the cable or the battery plug is pulled.', 82, 82, 62, 'info')
    return g


def memory_sheet(page):
    g = Page('LPDDR4', 'memory.kicad_sch', page, ('8 Gbit, 32 bits, two channels on one', 'address bus. This FPGA grade: 2.5 Gbit/s per pin.'))
    g.block(8, TOP, 60, 66, 'FPGA MEMORY PORT', 'Bits are swapped inside a byte to suit the layout')
    g.chip('U1', 34, 40, unit=4)
    g.block(62, TOP, 110, 42, 'CHANNEL A')
    g.chip('U2', 86, 31, unit=1)
    g.block(112, TOP, 160, 42, 'CHANNEL B')
    g.chip('U2', 136, 31, unit=2)
    g.block(62, 44, 110, 74, 'SUPPLIES')
    g.chip('U2', 86, 61, unit=3, fields='br')
    g.block(112, 44, 160, 74, 'CALIBRATION AND TERMINATION')
    g.column(['R105', 'R106', 'R107', 'R108'], 132, 51, 5)
    return g


def supply_sheet(page):
    g = Page('FPGA and memory supplies', 'supplies.kicad_sch', page, ('Supply balls, filters and decoupling. The 1 uF parts sit', 'on the bottom, between the balls they serve.'))
    g.block(8, TOP, 54, 64, 'SUPPLY BALLS')
    g.chip('U1', 31, 42, unit=10)
    g.block(8, 66, 54, 100, 'FILTERS')
    g.column(['FB2', 'FB3', 'FB4'], 28, 72, 5)
    g.flag_row(20, 89)
    g.block(56, TOP, 160, 94, 'DECOUPLING')
    y = 21
    n = 100
    for owner, net, small, big in design.DECOUPLE:
        refs = ['C%d' % i for i in range(n, n + small + big)]
        n += small + big
        g.bank(refs, 72, y, 5.5)
        y += 6.5
    return g


def test_sheet(page):
    g = Page('Test pads and mounting', 'testpads.kicad_sch', page, ('Probe pads, screw holes, fiducials.',))
    g.block(8, TOP, 160, 50, 'TEST PADS', '1 mm bare pads. SWD, JTAG and every rail can be reached without a connector')
    for i, net in enumerate(design.TESTPADS):
        ref = 'TP%d' % (i + 1)
        g.new(ref)
        x, y = 22 + 28 * (i % 5), 25 + 6 * (i // 5)
        g.w((x, y), (x + 1.5, y))
        g.put(ref, x + 1.5, y, fields='right', value=False)
        g.net_at((x, y), net, 'left')
    g.block(8, 52, 160, 72, 'MOUNTING')
    for i in range(1, 8):
        g.new('H%d' % i)
        g.gnd(g.pin(g.put('H%d' % i, 15 + 10 * i, 62, fields='above'), '1'))
    for i in range(1, 7):
        g.new('FID%d' % i)
        g.put('FID%d' % i, 85 + 11 * i, 62, fields='below')
    return g


COMMENT = 'Rev 0.1 draft: drawn, placed and routed by script, not ordered. Check the open items in hw/main-board/README.md first.'
OVERVIEW = [
    'Board A of the fusion goggle: it takes two cameras and the thermal core, fuses them in an Efinix Ti180 and drives '
    'two screens with two four-lane DSI ports each.',
    '- FPGA: U1, Ti180 in the 484-ball 0.8 mm package, with 8 Gbit of LPDDR4 (U2) and a 128 Mbit flash (U3).',
    '- Control: U4 (STM32G474) starts the supplies, reads the buttons, the motion sensor and the battery gauge, sets the light '
    'levels and writes a new design into U3 through the FPGA.',
    '- Supplies: battery or USB-C through U13, seven 3 A modules with their inductors inside, load switches for the screens '
    'and the thermal core.',
    '- Requirements and decisions: docs/processing.md, docs/power.md, docs/boards.md, hw/main-board/README.md.',
]
ORDERING = [
    # four lines and no more: the table of 25 layers below them reaches down to the title block
    '12 layers, 1.6 mm, ENIG. Vias 0.15/0.33 mm, filled and plated over (IPC-4761 type VII), many in BGA pads.',
    G.stackups.note('main-board'),
    'Controlled impedance: 100 ohm differential, 30 pairs (CSI_*, DSI_*). Memory and USB as drawn.',
    "Parts on both sides, two BGAs: X-ray the first article. Do not order without Aaron's go-ahead.",
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/main-board/gen.', '2026-12-22', '${FAB}; draft, not ordered']]
SHEETS = ((input_sheet, 'battery, USB-C, power mux, USB switch'), (converters_sheet, 'seven step-down modules and their order'),
          (switches_sheet, 'load switches, thermal core supply'), (control_sheet, 'MCU, motion sensor, cable to board F'),
          (config_sheet, 'flash, clocks, JTAG'), (io_sheet, 'FPGA 1.8 V banks'), (cable_sheet, 'camera and core flat cables'),
          (mipi_sheet, 'screen cables, MIPI blocks'), (memory_sheet, 'LPDDR4'), (supply_sheet, 'supply balls, decoupling'),
          (test_sheet, 'test pads, holes, fiducials'))


DIAGRAM = {
    'caption': 'The six main sheets. Inputs, switched rails, configuration, supply balls and test pads are pages of their own.',
    'columns': [['Converters', 'Microcontroller'], ['FPGA banks 2 to 4', 'LPDDR4'], ['Cameras and thermal core', 'MIPI and screens']],
    'links': [['Converters', 'FPGA banks 2 to 4', '>', 'Power', '0.85 V to 5 V'],
              ['FPGA banks 2 to 4', 'Cameras and thermal core', '<>', 'Bus', 'video, sync, I2C'],
              ['LPDDR4', 'MIPI and screens', '<>', 'Clock', 'picture data']],
}


def front_pages(pages):
    content = {
        '//': 'Written by hw/main-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/main-board/gen/gen_sch.py', 'comment': COMMENT, 'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']], 'overview': OVERVIEW,
        'architecture': 'architecture/main-board_architecture.py',
        'sheets': {p.name: what for p, (_, what) in zip(pages, SHEETS)}, 'ordering': ORDERING, 'diagram': DIAGRAM,
        'labels': {'J1': [None, 'Battery socket, 6 wires'], 'J2': [None, 'USB-C, service port'],
                   'J3': [None, 'Buttons and lights'], 'J4': [None, 'Left screen'], 'J5': [None, 'Right screen'],
                   'J6': [None, 'Left camera'], 'J7': [None, 'Right camera'], 'J8': [None, 'Thermal core']},
        'positions': 'From mechanical/ecad/main-board_*',
        'revisions': REVISIONS, 'revisions_note': 'Oldest first. The rows are REVISIONS in hw/main-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(shared.BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, n = [], 0
    for i, (build, _) in enumerate(SHEETS):
        p = build(i + 3)
        pages.append(p)
    left = set(P) - DONE
    assert not left, 'not drawn: %s' % ' '.join(sorted(left))
    for p in pages:
        for w in p.sh.save(quiet=True):
            print('  lint: %s: %s' % (p.filename, w))
            n += 1
    G.add_root_sheets(pages)
    front_pages(pages)
    print('%d sheets written; %d lint warnings' % (len(pages), n))


if __name__ == '__main__':
    main()
