#!/usr/bin/env python3
"""layout: build board F from its schematic, with KiCad's Python (pcbnew). The method is board C's
(hw/thermal-adapter/gen/layout.py), and so are the helper functions.

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see README.md):
    python3 hw/ui-board/gen/layout.py build  WORK     # footprints, outline, planes, power copper; WORK/route.in
    g++ -O2 -o WORK/route hw/display-board/gen/route.cpp && WORK/route 8 1.2 20 < WORK/route.in > WORK/route.out
    python3 hw/ui-board/gen/layout.py finish WORK     # read WORK/route.out, fill, save

Drawn here: the outline, every placement, the planes, the battery path, both converters and the LED paths. The
router (board D's route.cpp) draws the logic. Change a table here and run all three steps again; do not move parts in the board
editor, the next run would put them back.

Frame: millimetres, seen from the wearer's left, which is the button side (F.Cu). x to the right (the rear of the
goggle), y down, origin at the board's centre. mechanical/ecad/ui-board_interface.json has y the other way.
"""
import math
import os
import re
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import stackups  # noqa: E402
BOARD_DIR = os.path.normpath(os.path.join(HERE, '..'))
NAME = 'ui-board'
PCB = os.path.join(BOARD_DIR, NAME + '.kicad_pcb')
SCH = os.path.join(BOARD_DIR, NAME + '.kicad_sch')
STOCK_FP = os.path.join(os.environ.get('KICAD_SHARE', '/usr/share/kicad'), 'footprints')
UUID_NS = uuid.UUID('b8b1a3f0-91d5-4c0b-8f0e-2f5f0f0c6d11')
MM = pcbnew.FromMM
ORIGIN = (140.0, 100.0)
F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
LETTERS = 0.8, 1.0                                 # mm, how wide and how high a label is printed: JLCPCB asks for 1.0 and a stroke of 0.15

# ---------------------------------------------------------------- the board (mechanical/ecad/ui-board_*)
XL, XR, YT, YB = -12.8, 12.8, -11.55, 11.55
RADIUS = 1.2
FLOOD, SPOT = (-7.0, -7.5), (-15.6, -7.5)          # where each converter's own frame sits

# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen). On the bottom, 180 is the footprint
# seen through the board with its own top edge still up.
PLACE = {
    'SW1': (-5.1, -3.15, 0, 'F'), 'SW2': (6.9, -3.15, 0, 'F'), 'SW3': (0.9, 5.95, 0, 'F'),
    'H1': (-11.2, -9.05, 0, 'F'), 'H2': (11.2, -9.05, 0, 'F'), 'H3': (-11.2, 1.35, 0, 'F'), 'H4': (11.2, 9.15, 0, 'F'),
    'J1': (-4.9, 6.9, 180, 'B'), 'J2': (7.8, 4.9, 180, 'B'),
    # on top, outside the 10 mm circles of the button caps
    'C5': (-11.2, 4.6, 180, 'F'), 'R4': (-9.2, 4.6, 180, 'F'), 'R3': (-7.2, 4.6, 180, 'F'),
    'R5': (7.4, 2.9, 0, 'F'), 'R6': (9.4, 2.9, 0, 'F'), 'C6': (11.4, 2.9, 0, 'F'),
    'R7': (7.4, 4.5, 0, 'F'), 'R8': (9.4, 4.5, 0, 'F'), 'C7': (11.4, 4.5, 0, 'F'),
    'R2': (7.4, 6.1, 0, 'F'), 'C4': (9.4, 6.1, 0, 'F'),
    'C3': (-11.2, 6.2, 0, 'F'), 'R1': (-11.4, 7.8, 0, 'F'),
    'F1': (-6.3, 6.6, 0, 'F'), 'C1': (-8.3, 8.4, 0, 'F'), 'C2': (-8.3, 10.4, 0, 'F'),
    'FID1': (-11.8, -4.5, 0, 'B'), 'FID2': (12.0, -5.6, 0, 'B'), 'FID3': (4.5, 10.3, 0, 'B'),
}
for _n, _g in ((0, 4.2), (1, -4.3)):               # the logic of each channel
    _r, _c = 20 + 10 * _n, 20 + 10 * _n
    PLACE.update({
        'R%d' % (_r + 2): (_g - 2.1, -3.1, 0, 'B'), 'R%d' % (_r + 3): (_g, -3.1, 0, 'B'), 'C%d' % (_c + 2): (_g + 2.1, -3.1, 0, 'B'),
        'U%d' % (3 + _n): (_g - 1.85, -0.8, 0, 'B'), 'U%d' % (5 + _n): (_g + 1.8, -0.8, 0, 'B'),
        'C%d' % (_c + 1): (_g - 2.45, 1.1, 0, 'B'), 'R%d' % (_r + 1): (_g - 0.55, 1.1, 0, 'B'), 'R%d' % (_r + 4): (_g + 1.32, 1.1, 0, 'B'),
    })
for _n, (_dx, _dy) in ((0, FLOOD), (1, SPOT)):     # the converters
    _r, _c = 20 + 10 * _n, 20 + 10 * _n
    for _ref, _x, _y, _a in (('U%d' % (1 + _n), 10.25, 0.35, 180), ('C%d' % (_c + 4), 10.35, -1.85, 0),
                             ('C%d' % (_c + 3), 10.25, -3.06, 0), ('L%d' % (1 + _n), 13.75, -0.3, 90),
                             ('C%d' % (_c + 6), 13.95, -3.06, 0), ('C%d' % (_c + 5), 13.35, 2.2, 0),
                             ('R%d' % (_r + 5), 9.95, 3.05, 0)):
        PLACE[_ref] = (_x + _dx, _y + _dy, (_a + 180) % 360, 'B')
FACE = {'C24': ('1', 'e'), 'C23': ('1', 'e'), 'C34': ('1', 'e'), 'C33': ('1', 'e'),       # supply pad toward VIN
        'L1': ('1', 's'), 'L2': ('1', 's'), 'C26': ('1', 'e'), 'C36': ('1', 'e'),
        'C25': ('1', 'w'), 'C35': ('1', 'w'), 'R25': ('1', 'e'), 'R35': ('1', 'e'),
        'C1': ('1', 'e'), 'C2': ('1', 'e'), 'F1': ('1', 'e')}
TESTPOINTS = {'Spot DIM': (-10.5, -5.9), '3V3': (-5.9, -9.6), 'VBAT': (-2.4, -9.6), 'GND': (2.8, -9.6), 'Flood DIM': (6.4, -9.6)}

def X(v):
    return ORIGIN[0] + v


def Y(v):
    return ORIGIN[1] + v


def V(x, y):
    return pcbnew.VECTOR2I(MM(X(x)), MM(Y(y)))


# ---------------------------------------------------------------- netlist
def read_netlist():
    xml = os.path.join(os.environ.get('TMPDIR', '/tmp'), NAME + '-netlist.xml')
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml, SCH], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = ET.parse(xml).getroot()
    comps = {}
    for c in r.iter('comp'):
        f = {x.get('name'): (x.text or '') for x in c.find('fields')} if c.find('fields') is not None else {}
        props = {p.get('name'): p.get('value') for p in c.iter('property')}
        sp = c.find('sheetpath')
        f.setdefault('Datasheet', c.findtext('datasheet') or '')
        f.setdefault('Description', c.findtext('description') or '')
        comps[c.get('ref')] = dict(ref=c.get('ref'), value=c.findtext('value'), footprint=c.findtext('footprint'),
                                   fields=f, dnp='dnp' in props, bom='exclude_from_bom' not in props,
                                   board='exclude_from_board' not in props, sheet=sp.get('names'),
                                   sheetfile=props.get('Sheetfile', ''),
                                   path=sp.get('tstamps') + c.findtext('tstamps').split()[0], pins={})
    for n in r.iter('net'):
        for nd in n.iter('node'):
            if nd.get('ref') in comps:
                comps[nd.get('ref')]['pins'][nd.get('pin')] = n.get('name')
    return comps


def lib_table():
    t = open(os.path.join(BOARD_DIR, 'fp-lib-table'), encoding='utf-8').read()
    return {name: os.path.normpath(uri.replace('${KIPRJMOD}', BOARD_DIR))
            for name, uri in re.findall(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', t)}


class Board:
    def __init__(self, board):
        self.b = board
        self.nets = {}
        self.fps = {}
        self.tp = {}

    def net(self, name):
        if name not in self.nets:
            n = self.b.FindNet(name)
            if n is None:
                n = pcbnew.NETINFO_ITEM(self.b, name)
                self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def pad(self, key):
        ref, num = key.split('.')
        return next(p for p in self.fps[ref].Pads() if p.GetNumber() == num)

    def pad_at(self, key):
        p = self.pad(key).GetPosition()
        return (pcbnew.ToMM(p.x) - ORIGIN[0], pcbnew.ToMM(p.y) - ORIGIN[1])

    def pad_box(self, key):
        bb = self.pad(key).GetBoundingBox()
        return (pcbnew.ToMM(bb.GetLeft()) - ORIGIN[0], pcbnew.ToMM(bb.GetTop()) - ORIGIN[1],
                pcbnew.ToMM(bb.GetRight()) - ORIGIN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGIN[1])

    # ---- copper
    def track(self, net, pts, width, layer=F, locked=True):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(V(x0, y0))
            t.SetEnd(V(x1, y1))
            t.SetWidth(MM(width))
            t.SetLayer(layer)
            t.SetNet(self.net(net))
            t.SetLocked(locked)
            self.b.Add(t)

    def via(self, net, x, y, d=0.6, drill=0.3, locked=True):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(V(x, y))
        v.SetWidth(pcbnew.F_Cu, MM(d)) if _via_width_per_layer() else v.SetWidth(MM(d))
        v.SetDrill(MM(drill))
        v.SetNet(self.net(net))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(F, B)
        v.SetLocked(locked)
        self.b.Add(v)
        return v

    def zone(self, net, layer, pts, priority=0, name='', clearance=None, min_w=0.2, solid=True):
        if priority:                                     # zones that overlap need distinct priorities
            self.zones = getattr(self, 'zones', 0) + 1
            priority = priority * 20 + self.zones
        z = pcbnew.ZONE(self.b)
        z.SetLayer(layer)
        z.SetNet(self.net(net))
        z.SetZoneName(name)
        z.SetAssignedPriority(priority)
        z.SetMinThickness(MM(min_w))
        if clearance is not None:
            z.SetLocalClearance(MM(clearance))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.25))
        z.SetThermalReliefSpokeWidth(MM(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(X(x)), MM(Y(y)))
        self.b.Add(z)
        return z

    # ---- graphics
    def line(self, x0, y0, x1, y1, layer, width=0.15):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(x0, y0))
        s.SetEnd(V(x1, y1))
        s.SetLayer(layer)
        s.SetWidth(MM(width))
        self.b.Add(s)

    def arc(self, cx, cy, r, a0, layer, width):
        """A quarter circle from angle a0 to a0 + 90 degrees (screen angles, y down)."""
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        pm = (cx + r * math.cos(math.radians(a0 + 45)), cy + r * math.sin(math.radians(a0 + 45)))
        p1 = (cx + r * math.cos(math.radians(a0 + 90)), cy + r * math.sin(math.radians(a0 + 90)))
        s.SetArcGeometry(V(*p0), V(*pm), V(*p1))
        s.SetLayer(layer)
        s.SetWidth(MM(width))
        self.b.Add(s)

    def text(self, s, x, y, layer=pcbnew.F_SilkS, size=None, thick=0.15, rot=0, justify='center'):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(*(MM(q) for q in ((size, size) if size else LETTERS))))
        t.SetTextThickness(MM(thick))
        t.SetTextAngleDegrees(rot)
        if layer in (pcbnew.B_SilkS, pcbnew.B_Fab, pcbnew.B_Cu):
            t.SetMirrored(True)
        t.SetHorizJustify({'left': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'right': pcbnew.GR_TEXT_H_ALIGN_RIGHT,
                           'center': pcbnew.GR_TEXT_H_ALIGN_CENTER}[justify])
        self.b.Add(t)
        return t


def _via_width_per_layer():
    return False


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------------------------------------------------------- footprints
SHOW_REF = ('U', 'J', 'JP', 'D', 'L', 'FB')


def make_footprint(bd, comp, libs):
    lib, name = comp['footprint'].split(':', 1)
    path = libs.get(lib, os.path.join(STOCK_FP, lib + '.pretty'))
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit('footprint not found: %s for %s' % (comp['footprint'], comp['ref']))
    fp.SetParent(bd.b)
    for g in fp.GraphicalItems():                      # the fab's narrowest silkscreen stroke is 0.15 mm
        if (g.GetClass() == 'PCB_SHAPE' and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
                and 0 < g.GetWidth() < MM(0.15)):
            g.SetWidth(MM(0.15))
    fp.SetFPIDAsString(comp['footprint'])
    fp.SetReference(comp['ref'])
    fp.SetValue(comp['value'])
    fp.SetPath(pcbnew.KIID_PATH(comp['path']))
    fp.SetSheetname('/' + comp['sheet'].strip('/').split('/')[-1] + '/')
    fp.SetSheetfile(comp['sheetfile'])
    for k, v in comp['fields'].items():
        if k in ('Reference', 'Value', 'Footprint'):
            continue
        if k == 'Datasheet':
            fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(v)
        elif k == 'Description':
            fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(v)
        elif fp.HasField(k):
            fp.GetField(k).SetText(v)
        else:
            f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k)
            f.SetText(v)
            f.SetVisible(False)
            f.SetLayer(pcbnew.F_Fab)
            fp.Add(f)
    fp.SetDNP(comp['dnp'])
    fp.SetExcludedFromBOM(not comp['bom'])
    for p in fp.Pads():
        n = comp['pins'].get(p.GetNumber())
        if n:
            p.SetNet(bd.net(n))
    ref = fp.Reference()
    ref.SetTextSize(pcbnew.VECTOR2I(*map(MM, LETTERS)))
    ref.SetTextThickness(MM(0.15))
    prefix = re.match(r'[A-Z]+', comp['ref']).group(0)
    if prefix not in SHOW_REF:
        ref.SetVisible(False)
    return fp


def place(fp, x, y, rot, side):
    fp.SetPosition(V(x, y))
    if side == 'B':
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    want = FACE.get(fp.GetReference())
    if want:
        pad = next(p for p in fp.Pads() if p.GetNumber() == want[0])
        d = pad.GetPosition() - fp.GetPosition()
        now = ('e' if d.x > 0 else 'w') if abs(d.x) > abs(d.y) else ('s' if d.y > 0 else 'n')
        if now != want[1]:
            fp.SetOrientationDegrees(rot + 180)
            d = pad.GetPosition() - fp.GetPosition()
            now = ('e' if d.x > 0 else 'w') if abs(d.x) > abs(d.y) else ('s' if d.y > 0 else 'n')
            assert now == want[1], 'cannot face %s pad %s to %s' % (fp.GetReference(), want[0], want[1])



# ---------------------------------------------------------------- build
TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')     # the board as kicad-project-template's new-board made it


def drop_block(lines, head):
    """Remove a top-level item (one tab deep) that starts with `head`."""
    out, skip = [], False
    for ln in lines:
        if not skip and ln.startswith('\t(' + head):
            skip = True
        if not skip:
            out.append(ln)
        elif ln.rstrip() == '\t)':
            skip = False
    return out


def fresh_board():
    """Write the board file anew from the template: four copper layers, the stack-up of hw/tools/stackups.py, nothing drawn."""
    lines = open(TEMPLATE, encoding='utf-8').read().split('\n')
    for head in ('gr_rect', 'gr_text'):
        lines = drop_block(lines, head)
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == '(0 "F.Cu" signal)':
            out += [ln, '\t\t(4 "In1.Cu" mixed)', '\t\t(6 "In2.Cu" power)']
        else:
            out.append(ln)
        i += 1
    with open(PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(stackups.put('\n'.join(out), NAME))


def outline(bd):
    L, w, r = pcbnew.Edge_Cuts, 0.1, RADIUS
    bd.line(XL + r, YT, XR - r, YT, L, w)
    bd.line(XR, YT + r, XR, YB - r, L, w)
    bd.line(XR - r, YB, XL + r, YB, L, w)
    bd.line(XL, YB - r, XL, YT + r, L, w)
    bd.arc(XR - r, YT + r, r, 270, L, w)
    bd.arc(XR - r, YB - r, r, 0, L, w)
    bd.arc(XL + r, YB - r, r, 90, L, w)
    bd.arc(XL + r, YT + r, r, 180, L, w)


def battery(bd):
    """VBAT_IN from both ends of J1, under the connector, up to F1 on top; +BATT from F1 down to its plane."""
    Y0 = 7.6
    for a, b in ((3, 4), (18, 17)):
        pts = [bd.pad_at('J1.%d' % n) for n in (a, b)]
        x = (pts[0][0] + pts[1][0]) / 2
        for px, py in pts:
            bd.track('VBAT_IN', [(px, py), (px, py + 1.0), (x, py + 1.3)], 0.3, B)
        bd.track('VBAT_IN', [(x, pts[0][1] + 1.3), (x, Y0)], 0.7, B)
        bd.track('VBAT_IN', [(x, Y0), (-4.7, Y0)], 0.8, B)
    for a, b, side in ((1, 2, 1), (20, 19, -1)):         # J1's ground pins
        (ax, ay), (bx, _) = bd.pad_at('J1.%d' % a), bd.pad_at('J1.%d' % b)
        bd.track('GND', [(bx, ay), (bx, ay + 1.0), (ax, ay + 1.0), (ax, ay)], 0.3, B)
        bd.track('GND', [(ax, ay + 1.0), (ax + 0.3 * side, ay + 1.3)], 0.3, B)
        bd.via('GND', ax + 0.3 * side, ay + 1.3, 0.5, 0.2)
    f1 = bd.pad_at('F1.1')
    for y in (6.3, 7.0):
        bd.via('VBAT_IN', -4.7, y)
        bd.track('VBAT_IN', [(-4.7, y), (f1[0], 6.6)], 0.5)
    bd.track('VBAT_IN', [(-4.7, Y0), (-4.7, 6.3)], 0.8, B)
    bd.zone('+BATT', F, rect(-7.8, 6.0, -5.9, 11.1), 2, '+BATT after the fuse')
    for y in (8.6, 9.3, 10.0, 10.7):
        bd.via('+BATT', -6.3, y, 0.5, 0.2)


def converter(bd, d, u, cin, cinhf, cboot, cout, rs, l, pre):
    """One converter's copper, in its own frame, moved by d. Returns where its LED current comes out and goes in."""
    dx, dy = d
    out = lambda pts: [(x + dx, y + dy) for x, y in pts]                             # noqa: E731
    at = lambda k: (bd.pad_at(k)[0] - dx, bd.pad_at(k)[1] - dy)                      # noqa: E731
    tr = lambda net, pts, w: bd.track(net, out(pts), w, B)                           # noqa: E731
    via = lambda net, x, y, dia=0.6, h=0.3: bd.via(net, x + dx, y + dy, dia, h)      # noqa: E731
    box = lambda net, x0, y0, x1, y1, name: bd.zone(net, B, out(rect(x0, y0, x1, y1)), 2, name)  # noqa: E731
    net = lambda k: bd.pad(k).GetNetname()                                           # noqa: E731
    vin, sw, boot = at(u + '.4'), at(u + '.5'), at(u + '.6')
    gnd, fb = at(u + '.3'), at(u + '.1')
    # hot loop: input capacitors across VIN and GND, both beside the driver
    box('+BATT', 10.62, -3.65, 11.97, vin[1] + 0.3, pre + ' supply in')
    box('GND', 7.6, -3.65, 10.08, gnd[1] + 0.3, pre + ' input ground')
    for y in (-3.35, -2.7, -2.05, -1.4):
        via('+BATT', 11.68, y, 0.5, 0.2)                 # 0.1 mm beside the capacitor's pad, so that no solder runs into them
    for y in (-3.3, -2.5, -1.9, -1.3, -0.7):
        via('GND', 7.95, y, 0.5, 0.2)
    # switch node to the inductor and the bootstrap capacitor
    l1, cb1, cb2 = at(l + '.1'), at(cboot + '.1'), at(cboot + '.2')
    tr(net(u + '.5'), [sw, (l1[0], sw[1] + 0.2), l1], 0.8)
    tr(net(u + '.5'), [cb2, (cb2[0], l1[1])], 0.4)
    tr(net(u + '.6'), [boot, (boot[0] + 0.55, boot[1] + 0.35), cb1], 0.25)
    # output: inductor to output capacitor; FB from the sense resistor's own pad
    l2, co1 = at(l + '.2'), at(cout + '.1')
    tr(net(l + '.2'), [l2, (co1[0], l2[1] - 0.6), co1], 0.8)
    r1, r2 = at(rs + '.1'), at(rs + '.2')
    tr(net(rs + '.1'), [r1, (10.3, 2.4), (10.3, 1.6), (10.0, fb[1]), fb], 0.2)
    via('GND', 9.5, 2.3, 0.5, 0.2)
    tr('GND', [r2, (9.5, 2.3)], 0.4)
    return bd.pad_at(cout + '.1'), bd.pad_at(rs + '.1')


def led_paths(bd, flood, spot):
    """LED current between the converters and J2: the flood on the bottom, the spot across on top."""
    n = lambda k: '/Illuminator drivers/' + k                                        # noqa: E731
    fa, fk, sk, sa = (bd.pad_at('J2.%d' % i) for i in (1, 2, 5, 6))
    (ax, ay), (kx, ky) = flood
    bd.track(n('FLOOD_LED_A'), [(ax, ay), (8.55, ay), (8.95, ay + 0.4), (8.95, -7.2), (fa[0], -5.4), fa], 0.6, B)    # 1.95 mm from H2's middle
    bd.track(n('FLOOD_LED_K'), [(kx, ky), (9.0, ky), (fk[0], ky + 0.7), fk], 0.6, B)
    (ax, ay), (kx, ky) = spot
    bd.track(n('SPOT_LED_A'), [(ax, ay), (-0.5, ay), (-0.05, ay + 0.4), (-0.05, -6.4)], 0.6, B)
    bd.track(n('SPOT_LED_K'), [(kx, ky), (1.2, ky), (0.75, ky + 0.65)], 0.6, B)
    for x, y in ((-0.05, -7.1), (-0.05, -6.4), (sa[0] - 0.7, 2.0), (sa[0], 2.0)):
        bd.via(n('SPOT_LED_A'), x, y)
    for x, y in ((1.2, ky), (0.75, ky + 0.65), (sk[0], 2.0), (sk[0] + 0.7, 2.0)):
        bd.via(n('SPOT_LED_K'), x, y)
    bd.track(n('SPOT_LED_A'), [(-0.05, -7.1), (-0.05, 1.6), (0.3, 2.0), (sa[0], 2.0)], 0.6, F)
    bd.track(n('SPOT_LED_K'), [(0.75, ky + 0.65), (1.2, ky + 1.1)], 0.6, F)
    bd.track(n('SPOT_LED_K'), [(1.2, ky), (1.2, ky + 1.1), (1.2, 0.7), (1.6, 1.1), (sk[0] - 0.4, 1.1), (sk[0], 1.5), (sk[0], 2.0),
                               (sk[0] + 0.7, 2.0)], 0.6, F)
    bd.track(n('SPOT_LED_A'), [(sa[0] - 0.7, 2.0), (sa[0], 2.0), sa], 0.6, B)
    bd.track(n('SPOT_LED_K'), [(sk[0] + 0.7, 2.0), (sk[0], 2.0), sk], 0.6, B)


def logic_grounds(bd):
    """Ground for the pads between the logic parts, where plane_vias() would find no room."""
    x, y = 5.87, -1.1                                    # under U5, between its rows of pins
    bd.via('GND', x, y, 0.5, 0.2)
    for sw, r in (('U5', 'R23'), ('U6', 'R33')):
        p2, p3, pr = bd.pad_at(sw + '.2'), bd.pad_at(sw + '.3'), bd.pad_at(r + '.2')
        bd.track('GND', [pr, (pr[0], -2.2), (p3[0], -1.8), p3, p2], 0.2, B)
        if sw == 'U5':
            bd.track('GND', [p3, (x, y), p2], 0.2, B)
    px, py = bd.pad_at('C32.2')
    bd.track('GND', [(px, py), (-0.82, py)], 0.25, B)
    bd.via('GND', -0.82, py, 0.5, 0.2)


def inner_planes(bd):
    whole = rect(XL, YT, XR, YB)
    bd.zone('+BATT', IN1, whole, 0, '+BATT plane')
    bd.zone('GND', IN2, whole, 0, 'GND plane')


def outer_pours(bd):
    whole = rect(XL, YT, XR, YB)
    bd.zone('GND', F, whole, 0, 'GND fill, top', solid=False)
    bd.zone('GND', B, whole, 0, 'GND fill, bottom', solid=False)


def fiducial_keepouts(bd):
    """No copper but the fiducial's own inside its mask opening."""
    for ref in ('FID1', 'FID2', 'FID3'):
        x, y = PLACE[ref][:2]
        z = pcbnew.ZONE(bd.b)
        z.SetIsRuleArea(True)
        z.SetZoneName('keep clear, ' + ref)
        z.SetLayer(B)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        o = z.Outline()
        o.NewOutline()
        for k in range(8):
            a = math.pi / 8 + k * math.pi / 4
            o.Append(MM(X(x + 0.95 * math.cos(a))), MM(Y(y + 0.95 * math.sin(a))))
        bd.b.Add(z)


def testpoints(bd, comps):
    for ref, c in sorted(comps.items()):
        if ref.startswith('TP'):
            x, y = TESTPOINTS[c['value']]
            place(bd.fps[ref], x, y, 0, 'F')


def silkscreen(bd):
    T, U = pcbnew.F_SilkS, pcbnew.B_SilkS
    bd.text('BOARD F  REV ${REVISION}', 0.4, 10.6, T)
    bd.text('LEDS', 7.4, 8.4, U)
    bd.text('BOARD A', -4.9, 2.9, U)


def name_uuids(board):
    """UUIDs from what an item is and where it lies, so that a rebuild writes the same file."""
    seen = {}

    def put(item, *key):
        text = '|'.join(str(k) for k in key)
        seen[text] = seen.get(text, 0) + 1
        item.SetUuid(pcbnew.KIID(str(uuid.uuid5(UUID_NS, '%s#%d' % (text, seen[text])))))

    def at(p):
        return '%d,%d' % (p.x, p.y)

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        put(fp, 'footprint', ref)
        for f in fp.GetFields():
            put(f, ref, 'field', f.GetName())
        for kind, items in (('pad', fp.Pads()), ('graphic', fp.GraphicalItems()), ('zone', fp.Zones())):
            for i, item in enumerate(items):
                put(item, ref, kind, i)
    try:
        tracks = list(board.GetTracks())
    except TypeError:
        tracks = []
    for t in tracks:
        if t.GetClass() == 'PCB_VIA':
            put(t, 'via', t.GetNetname(), at(t.GetPosition()))
        else:
            put(t, 'track', t.GetNetname(), t.GetLayerName(), at(t.GetStart()), at(t.GetEnd()), t.GetWidth())
    for d in board.GetDrawings():
        if d.GetClass() == 'PCB_TEXT':
            put(d, 'text', d.GetLayerName(), at(d.GetPosition()), d.GetText())
        else:
            put(d, 'shape', d.GetLayerName(), d.GetShape(), at(d.GetStart()), at(d.GetEnd()), at(d.GetCenter()))
    for i in range(board.GetAreaCount()):
        z = board.GetArea(i)
        put(z, 'zone', z.GetZoneName(), z.GetLayerName(), z.GetNetname())


def build(work):
    comps = read_netlist()
    libs = lib_table()
    fresh_board()
    board = pcbnew.LoadBoard(PCB)
    assert board.GetCopperLayerCount() == 4
    bd = Board(board)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        fp = make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
        fp.Reference().SetVisible(False)                 # no room: the assembly drawing (F.Fab) shows them
        fp.Value().SetVisible(False)                     # there the values would cover the names
        if ref.startswith('TP'):                         # this footprint has no reference on F.Fab, so move its own there
            fp.SetExcludedFromPosFiles(False)            # as its symbol says; kicad-fab-package lists it as not placed
            t = fp.Reference()
            t.SetLayer(pcbnew.F_Fab)
            t.SetPosition(fp.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I_MM(0.5, 0.5))
            t.SetTextThickness(pcbnew.FromMM(0.08))
            t.SetVisible(True)
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    for ref, (x, y, rot, side) in PLACE.items():
        place(bd.fps[ref], x, y, rot, side)
    for ref in ('H1', 'H2', 'H3', 'H4'):                             # solid copper: the screws carry the drivers' heat away
        for p in bd.fps[ref].Pads():
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for key in ('C21.2', 'R31.2', 'R33.2', 'U4.3', 'J2.3', 'SW3.1'):    # too hemmed in for two thermal spokes
        ref, num = key.split('.')
        for p in [p for p in bd.fps[ref].Pads() if p.GetNumber() == num]:    # a switch has two pads of a name
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    testpoints(bd, comps)
    outline(bd)
    battery(bd)
    flood = converter(bd, FLOOD, 'U1', 'C23', 'C24', 'C25', 'C26', 'R25', 'L1', 'Flood')
    spot = converter(bd, SPOT, 'U2', 'C33', 'C34', 'C35', 'C36', 'R35', 'L2', 'Spot')
    led_paths(bd, flood, spot)
    logic_grounds(bd)
    fiducial_keepouts(bd)
    silkscreen(bd)
    os.makedirs(work, exist_ok=True)
    tp = next(f for f in bd.fps.values() if f.GetValue() == 'VBAT').GetReference()
    bd.track('+BATT', [(-4.05, -9.55), bd.pad_at(tp + '.1')], 0.4, F)
    n = plane_vias(board, {'GND': None, '+BATT': None})
    write_route_input(bd, work)
    inner_planes(bd)
    outer_pours(bd)
    name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print('%d footprints placed, %d vias to the planes added, board saved, route.in written' % (len(bd.fps), n))


# ---------------------------------------------------------------- finish: vias to the planes
def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _box_dist(px, py, box):
    dx = max(box[0] - px, 0.0, px - box[2])
    dy = max(box[1] - py, 0.0, py - box[3])
    return math.hypot(dx, dy)


def _inside(px, py, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


class Copper:
    """What is on the board, in the layout frame, for the clearance tests of plane_vias()."""

    def __init__(self, board):
        mm = pcbnew.ToMM
        self.tracks, self.vias, self.pads, self.keepouts, self.keepout_layers = [], [], [], [], []
        areas = [board.GetArea(i) for i in range(board.GetAreaCount())]
        for z in areas + [z for fp in board.GetFootprints() for z in fp.Zones()]:
            if z.GetIsRuleArea() and z.GetDoNotAllowVias():
                bb = z.GetBoundingBox()
                self.keepouts.append((mm(bb.GetLeft()) - ORIGIN[0], mm(bb.GetTop()) - ORIGIN[1],
                                      mm(bb.GetRight()) - ORIGIN[0], mm(bb.GetBottom()) - ORIGIN[1]))
                self.keepout_layers.append([L for L in (F, B) if z.IsOnLayer(L)])
        for t in board.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                p = t.GetPosition()
                self.vias.append((mm(p.x) - ORIGIN[0], mm(p.y) - ORIGIN[1], mm(t.GetWidth(F)) / 2, t.GetNetname()))
            else:
                a, e = t.GetStart(), t.GetEnd()
                self.tracks.append((t.GetLayer(), mm(a.x) - ORIGIN[0], mm(a.y) - ORIGIN[1], mm(e.x) - ORIGIN[0],
                                    mm(e.y) - ORIGIN[1], mm(t.GetWidth()) / 2, t.GetNetname()))
        for fp in board.GetFootprints():
            for p in fp.Pads():
                bb = p.GetBoundingBox()
                box = (mm(bb.GetLeft()) - ORIGIN[0], mm(bb.GetTop()) - ORIGIN[1],
                       mm(bb.GetRight()) - ORIGIN[0], mm(bb.GetBottom()) - ORIGIN[1])
                layers = (F, IN1, B) if p.HasHole() else tuple(L for L in (F, B) if p.IsOnLayer(L))
                self.pads.append((layers, box, p.GetNetname(), (p.GetPosition().x, p.GetPosition().y, layers)))

    def free(self, x, y, r, layers, net, own=None, clr=0.2):
        """True if a disc of radius r at (x, y) on these layers keeps its clearance from everything else."""
        if not (XL + 0.3 + r < x < XR - 0.3 - r and YT + 0.3 + r < y < YB - 0.3 - r):
            return False
        if any(_box_dist(x, y, box) < r + 0.02 for box in self.keepouts):
            return False
        for L, ax, ay, bx, by, hw, n in self.tracks:
            if L in layers and n != net and _seg_dist(x, y, ax, ay, bx, by) < r + hw + clr:
                return False
        for vx, vy, vr, n in self.vias:
            if math.hypot(x - vx, y - vy) < r + vr + (clr if n != net else 0.1):
                return False
        for Ls, box, n, p in self.pads:
            if p == own or not set(Ls) & set(layers):
                continue
            if _box_dist(x, y, box) < r + (clr + 0.05 if n != net else 0.1):
                return False
        return True


def _groups(cu, net, pads):
    """The copper of one net as connected groups: lists of ('pad', i) / ('via', i) / ('track', i)."""
    tracks = [t for t in cu.tracks if t[6] == net]
    vias = [v for v in cu.vias if v[3] == net]
    items = [('pad', i) for i in range(len(pads))] + [('via', i) for i in range(len(vias))] + \
            [('track', i) for i in range(len(tracks))]
    parent = {k: k for k in items}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def join(a, b):
        parent[find(a)] = find(b)

    for i, (L, ax, ay, bx, by, hw, n) in enumerate(tracks):
        for end in ((ax, ay), (bx, by)):
            for j, (layers, box) in enumerate(pads):
                if L in layers and _box_dist(end[0], end[1], box) < 0.02:
                    join(('track', i), ('pad', j))
            for j, (vx, vy, vr, n2) in enumerate(vias):
                if math.hypot(end[0] - vx, end[1] - vy) < vr:
                    join(('track', i), ('via', j))
            for j, (L2, cx, cy, dx, dy, hw2, n2) in enumerate(tracks):
                if j != i and L2 == L and _seg_dist(end[0], end[1], cx, cy, dx, dy) < max(hw2, 0.02):
                    join(('track', i), ('track', j))
    for j, (vx, vy, vr, n2) in enumerate(vias):                # a via on a pad
        for k, (layers, box) in enumerate(pads):
            if _box_dist(vx, vy, box) < 0.02:
                join(('via', j), ('pad', k))
    out = {}
    for k in items:
        out.setdefault(find(k), []).append(k)
    return list(out.values())


def plane_vias(board, nets):
    """A via to its plane for every group of connected copper of these nets that has none: the
    logic tracks cut the outer pours into islands, so a pour alone does not reach every pad."""
    cu = Copper(board)
    mm = pcbnew.ToMM
    made = 0
    for net, plane in nets.items():
        pads, info = [], []
        for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
            for p in fp.Pads():
                if p.GetNetname() != net:
                    continue
                c, bb = p.GetPosition(), p.GetBoundingBox()
                px, py = mm(c.x) - ORIGIN[0], mm(c.y) - ORIGIN[1]
                hx, hy = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
                layers = (F, IN1, B) if p.HasHole() else tuple(L for L in (F, B) if p.IsOnLayer(L))
                pads.append((layers, (px - hx, py - hy, px + hx, py + hy)))
                info.append((p, px, py, hx, hy, fp.GetLayer(), p.HasHole(), (c.x, c.y, layers)))
        for group in _groups(cu, net, pads):
            if any(kind == 'via' or (kind == 'pad' and info[i][6]) for kind, i in group):
                continue                                          # already on the plane
            best = None
            for kind, i in group:
                if kind != 'pad':
                    continue
                p, px, py, hx, hy, layer, hole, key = info[i]
                if plane and not _inside(px, py, plane):
                    continue
                for k in range(16):
                    ang = k * math.pi / 8
                    ux, uy = math.cos(ang), math.sin(ang)
                    edge = min(hx / abs(ux) if abs(ux) > 1e-6 else 99, hy / abs(uy) if abs(uy) > 1e-6 else 99)
                    d = edge + 0.36
                    while d < edge + 2.4:
                        vx, vy = px + ux * d, py + uy * d
                        ok = _box_dist(vx, vy, (px - hx, py - hy, px + hx, py + hy)) > 0.2 and cu.free(vx, vy, 0.25, (F, IN1, B), net, own=key)
                        if ok and plane:                          # its hole stays 0.1 mm off the pad, or it would draw the solder in
                            ok = all(_inside(vx + ex, vy + ey, plane)
                                     for ex, ey in ((0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)))
                        if ok:                                    # and the track from the pad to it
                            n = int(d / 0.05)
                            ok = all(cu.free(px + ux * d * j / n, py + uy * d * j / n, 0.125, (layer,), net, own=key)
                                     for j in range(n + 1))
                        if ok:
                            if best is None or d < best[0]:
                                best = (d, vx, vy, px, py, layer, p)
                            break
                        d += 0.1
            if best is None:
                continue
            d, vx, vy, px, py, layer, p = best
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(V(vx, vy))
            v.SetWidth(MM(0.5))
            v.SetDrill(MM(0.2))
            v.SetNet(p.GetNet())
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(F, B)
            board.Add(v)
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(px, py))
            t.SetEnd(V(vx, vy))
            t.SetWidth(MM(0.25))
            t.SetLayer(layer)
            t.SetNet(p.GetNet())
            board.Add(t)
            cu.vias.append((vx, vy, 0.25, net))
            cu.tracks.append((layer, px, py, vx, vy, 0.125, net))
            made += 1
    return made


def no_via_in_pads(board):
    """Rows for the router that keep its vias out of every pad that gets solder paste, those of its own net too. An open hole there drains the joint,
    and lacquer can't close it; JLCPCB fills holes on boards of 4 layers for a charge only. The hole stays 0.1 mm away from the pad, as wide as the
    narrowest web of lacquer. A block with no layer and no clearance holds off a via's ring, 0.25 mm from its middle."""
    mm, m, rows = pcbnew.ToMM, 0.25 - (0.1 + 0.1), []
    for p in [p for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste)]:
        bb = p.GetBoundingBox()
        rows.append('block - 0 -1 %.4f %.4f %.4f %.4f' % (mm(bb.GetLeft()) - ORIGIN[0] + m, mm(bb.GetTop()) - ORIGIN[1] + m,
                                                          mm(bb.GetRight()) - ORIGIN[0] - m, mm(bb.GetBottom()) - ORIGIN[1] - m))
    return rows


BLIND = ('GND', '+BATT', 'VBAT_IN')                    # drawn above, or on a plane
MASK = {F: 1, IN1: 2, B: 4}
LAYERS = (F, IN1, B)              # In1 is the +BATT plane: the router pays three times the price there


def write_route_input(bd, work):
    """What route.cpp needs: the logic nets' pads to join and everything they must keep clear of."""
    board, cu, mm = bd.b, Copper(bd.b), pcbnew.ToMM
    out = ['area %g %g %g %g 0.05' % (XL, YT, XR, YB), 'layers 3 1 3 1']
    rows = []
    by_net = {}
    for layers, box, net, _ in cu.pads:
        by_net.setdefault(net, []).append((layers, box))
    for net, pads in sorted(by_net.items()):
        drawn = any(t[6] == net for t in cu.tracks)
        if not net or net in BLIND or drawn or len(pads) < 2:
            continue
        out.append('net %s 0.15 0.5 0.15' % net)
        for g, (layers, b) in enumerate(pads):
            m = 0.07                                       # end well inside the pad's rounded corners
            rows.append('term %s %d %d %.4f %.4f %.4f %.4f'
                        % (net, g, sum(MASK[L] for L in layers), b[0] + m, b[1] + m, b[2] - m, b[3] - m))
    logic = {ln.split()[1] for ln in out if ln.startswith('net ')}
    clr = lambda net: 0.15 if net in logic or not net else 0.2                       # noqa: E731
    name = lambda net: net or '-'                                                    # noqa: E731
    for layers, box, net, _ in cu.pads:
        rows.append('block %s %d %g %.4f %.4f %.4f %.4f' % ((name(net), sum(MASK[L] for L in layers), clr(net)) + box))
    rows += no_via_in_pads(board)
    for L, ax, ay, bx, by, hw, net in cu.tracks:
        rows.append('seg %s %d %g %.4f %.4f %.4f %.4f %.4f' % (name(net), MASK[L], clr(net), ax, ay, bx, by, hw))
    for vx, vy, vr, net in cu.vias:
        rows.append('seg %s 7 %g %.4f %.4f %.4f %.4f %.4f' % (name(net), clr(net), vx, vy, vx, vy, vr))
    for box, layers in zip(cu.keepouts, cu.keepout_layers):
        rows.append('block - %d -1 %.4f %.4f %.4f %.4f' % ((sum(MASK[L] for L in layers),) + box))
    for ref in ('H1', 'H2', 'H3', 'H4'):                   # no logic under the posts, 4.4 mm wide on top and 3.5 mm below, nor where a screw off centre takes them
        x, y = PLACE[ref][:2]
        rows += ['seg GND %d -1 %g %g %g %g %g' % (MASK[L], x, y, x, y, h) for L, h in ((F, 2.2), (B, 1.93))]
    for i in range(board.GetAreaCount()):                  # the supply pours; the ground fills give way
        z = board.GetArea(i)
        if z.GetIsRuleArea() or z.GetLayer() not in MASK or z.GetAssignedPriority() == 0:
            continue
        bb = z.GetBoundingBox()
        rows.append('block %s %d 0.2 %.4f %.4f %.4f %.4f' % (
            z.GetNetname(), MASK[z.GetLayer()], mm(bb.GetLeft()) - ORIGIN[0], mm(bb.GetTop()) - ORIGIN[1],
            mm(bb.GetRight()) - ORIGIN[0], mm(bb.GetBottom()) - ORIGIN[1]))
    for e in ((XL - 1, YT - 1, XR + 1, YT), (XL - 1, YB, XR + 1, YB + 1), (XL - 1, YT, XL, YB), (XR, YT, XR + 1, YB)):
        rows.append('block - 7 0.25 %g %g %g %g' % e)
    with open(os.path.join(work, 'route.in'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + rows).replace('/Illuminator drivers/', '/Illuminator~drivers/') + '\n')


def into_test_points(board, bd):
    """The router stops as soon as a line meets its pad. At a round test point that can be by a corner of 0.07 mm, and on some of them the line goes
    on from the other side: lead every such end on to the middle."""
    n = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads() if fp.GetReference().startswith('TP') else ():
            c, net = pad.GetPosition(), pad.GetNetname()
            for t in [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and pad.IsOnLayer(t.GetLayer())]:
                for end in (t.GetStart(), t.GetEnd()):
                    off, r, w = (end - c).EuclideanNorm(), pad.GetSize().x / 2, t.GetWidth() / 2
                    if r - w < off < r + w:
                        bd.track(net, [tuple(pcbnew.ToMM(v) - o for v, o in zip((q.x, q.y), ORIGIN)) for q in (end, c)], pcbnew.ToMM(t.GetWidth()), t.GetLayer(), locked=False)
                        n += 1
    return n


def one_hole(rows):
    """The router's answer, with one hole where it changed layer twice within a few tenths of a millimetre: the fab wants 0.28 mm between two holes,
    and a hole reaches every layer anyway. The short way between the two moves to the layer that the dropped one led to."""
    at = lambda k, i: (round(float(k[i]), 3), round(float(k[i + 1]), 3))                     # noqa: E731
    ends = lambda k: (at(k, 4), at(k, 6))                                                   # noqa: E731

    def hop(a):
        """The tracks from this via to one that stands too close, all on one layer."""
        here, net = at(a, 2), [k for k in rows if k[1] == a[1]]
        holes = {at(k, 2) for k in net if k[0] == 'via'} - {here}
        for layer in '012':
            line, p = [], here
            while len(line) < 8:
                step = [k for k in net if k[0] == 'track' and k[2] == layer and k not in line and p in ends(k)]
                if len(step) != 1:
                    break
                line += step
                p = next(q for q in ends(step[0]) if q != p)
                if p in holes:
                    if math.dist(p, here) < 0.28 + 0.2:
                        return line
                    break
        return []

    again = True
    while again:
        again = False
        for a in [k for k in rows if k[0] == 'via']:
            line = hop(a)
            rest = {k[2] for k in rows if k[0] == 'track' and k[1] == a[1] and at(a, 2) in ends(k) and k not in line}
            if line and len(rest) == 1:
                for k in line:
                    k[2] = min(rest)
                rows.remove(a)
                again = True
                break
    return rows


def finish(work):
    board = pcbnew.LoadBoard(PCB)
    bd = Board(board)
    left = []
    for k in one_hole([[w.replace('~', ' ') for w in ln.split()] for ln in open(os.path.join(work, 'route.out'), encoding='utf-8')]):    # a sheet name has a space in it
        if k[0] == 'track':
            x0, y0, x1, y1 = map(float, k[4:8])
            bd.track(k[1], [(x0, y0), (x1, y1)], float(k[3]), LAYERS[int(k[2])], locked=False)
        elif k[0] == 'via':
            bd.via(k[1], float(k[2]), float(k[3]), float(k[4]), 0.2, locked=False)
        else:
            left.append(k[1])
    into_test_points(board, bd)
    n = plane_vias(board, {'GND': None, '+BATT': None})
    name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print('routes read, %d vias to the planes added, zones filled, board saved: %d tracks and vias%s'
          % (n, len(list(board.GetTracks())), '; OPEN: ' + ' '.join(left) if left else ''))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('build', 'finish'):
        raise SystemExit(__doc__)
    {'build': build, 'finish': finish}[sys.argv[1]](sys.argv[2])
