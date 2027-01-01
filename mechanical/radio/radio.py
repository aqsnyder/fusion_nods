"""A radio beside the goggle (ENV-12): what its waves do to the goggle, and where the goggle's clocks meet radio channels.

    radio.py [--before OLDER.glb]           the goggle's 3D file, or that of the version before: four and a half minutes, writes radio.json and docs/assets/img/radio.svg
    radio.py --face [--before OLDER.glb]    the same with the goggle further from the face, and with nobody wearing it: three minutes, adds it to radio.json
    radio.py --inside [--before OLDER.glb]  how much of a radio's field is left inside: five and a half minutes, adds it to radio.json
    radio.py --test                         the waves against textbooks and sums by hand, one minute

Needs numba, numpy, scipy and manifold3d.

The weak spot is a ring. Each pod slides on two steel pins. Since v0.15 the pins' holes are hard coated, and the carrier that holds the pins
stands on the housing with a coat on both. To radio waves a coat is a capacitor. The only other metal from pod to housing is the cable of the screen: its
thirty shields end at the boards' plugs. So pins and cable close a ring of an inductor and a capacitor, and that rings.

The goggle is only one end of an antenna: battery cable, pack, helmet and head go with it, so all of them stand in one box. Its cells are 2 mm wide at the
goggle and grow to 8 mm further out. The head damps this antenna. So how near to the face the goggle sits decides how hard it rings: --face tries that.

waves.py tells how waves get into the ring: the impedances between two places of each pod's ring, at its pins and in its cable, and the volts that plain
waves bring about there. What joins the places is added afterwards, so that no size of a capacitor and no cure needs new waves.
"""
import itertools
import json
import math
import pathlib
import sys
import time

import numpy as np
from scipy import ndimage

import waves

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

RECORD, PICTURE = ROOT / "mechanical/radio/radio.json", ROOT / "docs/assets/img/radio.svg"

# ---- what is asked
FIELD = 50.0                    # V/m, RS103 for the Army's things on the ground: https://apps.dtic.mil/sti/pdfs/AD1065509.pdf . --test shows that 5 W make as much 0.3 m away
WATTS = 5.0                     # of the radio, ENV-12
BEARS = 0.050, 0.100, 450e6     # V in common on both lines of a pair that a MIPI input bears, below and above 450 MHz: https://www.ti.com/lit/pdf/sllseo9
HEARS = -119                    # dBm at its antenna that a good hand-held radio still understands, 0.25 uV
TELLS = 0.025, 0.015, 450e6     # V in common that the FPGA's MIPI outputs may add, peak below 450 MHz and rms above: https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf

# ---- what the waves meet, mm, as worn: x to the wearer's left, f ahead, z up
WORN = np.array([-112.0, -224.0, -128.0]), np.array([112.0, 152.0, 152.0])          # goggle, mount, helmet, head and battery pack
NEAR = np.array([-54.0, 14.0, -28.0]), np.array([58.0, 104.0, 52.0])                # the goggle
CELL, LARGE = 2.0, 8.0          # cells there, and far out
FINE, ROUGH = 0.5, 2.0          # to find out what a cell holds, the 3D files are cut into still smaller ones, at the goggle and further out
METAL = ("Sensor housing", "Rear cover", "Bottom cover", "Button lid", "Key plate", "Mount bridge", "Socket chamber cap", "Dovetail mount shoe", "Pod carrier", "Pod cover", "Pod body",
         "Lens cell", "Display carrier", "Field lens retaining ring", "Eyepiece front ring", "Pod cable frame", "Thermal window ring", "Camera cell", "Camera nut", "Camera window cap",
         "Thermal core", "Battery socket", "Board A: board", "Board A: J4", "Board A: J5", "Board B: board", "Board D: board", "Board D: J1", "Board F: board")
PINS, CABLE = "Eye-spacing pin", "Pod cable, micro-coax"
FREE = (47.0, 70.0, -12.0)      # the cable is kept one cell away from the metal from here to here ahead of the eye, below this height
COVER = 45.0                    # the pods' covers stand further from the eye than this
CUT = 56.5                      # between pod and housing
PLACES = {"at the screen's face": ((22, 37, -10), (42, 39, 10)), "round board D": ((18, 40, -10), (46, 49, 12)), "round board A": ((-40, 70, -23), (40, 92, -15)),
          "behind the camera's board": ((21, 72, -10), (41, 78, 10))}
LOOKED = 88, 155, 300, 465, 850 # MHz, at which the field there is told
BATTERY = ((0, 100, 41), (0, 72, 41), (-4, 68, 41), (-23, 65, 51), (-40, 67, 70), (-48, 54, 82), (-52, 20, 80), (-60, 14, 77), (-86, -36, 85), (-97, -86, 85), (-97, -132, 85),
           (-62, -193, 86), (-51, -204, 74), (-47, -211, 58), (-49, -209, 18))                       # the middle of the battery cable from the goggle's socket to the pack's, out of the 3D files
DAMPED = (-60, 14, 77), 150.0   # the port in it, and its ohms: with them the antenna doesn't ring for long. Afterwards they are taken out again
SOFT = ("Eyecup", "Pod cable", "Battery cable", "Battery plug", "Light wires", "Camera flex", "O-ring")
SHELL = 3.5                     # permittivity of the helmet
HEAD = 43.5, 0.87               # permittivity and S/m of a head at 450 MHz: https://avestia.com/EECSS2016_Proceedings/files/paper/ICBES/109.pdf

# ---- what joins the ring
EPS, MU = waves.EPS, 4e-7 * math.pi
COAT = 0.025, 7.0, 10.0         # mm of hard coat, and its permittivity, from and to: https://finishing.com/523/05.shtml
LOSS = 0.01, 0.05               # of the coat's current that warms it: a guess
GREASE = 2.1                    # permittivity of PFPE
PIN = 2.995                     # mm, FN-313
HOLES = {BEFORE: None, NOW: ((11.0, 0.014, 0.035), (9.0, 0.017, 0.043))}           # mm that a pod lies on its front pin and between the flats on its rear one, and their play
FEET = 205.0, 0.010             # mm2 on which the carrier stands, and how much air the coats' roughness leaves
SPARE = 0.076, (1.25, 1.6), 1.1 # m of the 0.1 m of cable that lie along walls, how far its middle is from them, its radius
SHIELDS = 0.05                  # ohm of thirty shields and two pins at 100 MHz: a guess
PLUG = 0.1e-9                   # H that the signals share with the shields in each of the cable's two plugs, with their 19 joints to the board: a guess
FOIL = 102.9, 36e6, 0.81        # TDK IFF08: this law of Cole and Cole gives its 102 - 5j at 1 MHz and 80 - 30j at 13.56 MHz: https://www.farnell.com/datasheets/3680536.pdf
SHEET = 0.1, 0.03, 3            # mm of foil and of adhesive in each turn, turns
STRIPS = (14.0, SPARE[2]), (60.0, 2.4)                                              # mm of cable under it and the cable's radius: two strips round a screen's cable, one round the battery cable
CURES = {"bare": (0, 0), "foil on the screens' cables": (1, 0), "with foil": (1, 1)}

# ---- what the goggle itself brings into the ring
PAIRS = 2                       # clocks of the screen's two links in one cable. Each may wobble in common by TELLS, into the 25 ohm of two lines side by side
ROWS, LINES = 135e3, 16         # rows a second, and the lines of the eight data lanes: each goes up to 1.2 V and down again once in a row
EDGE, LOAD = (1.2, 8e-9), 15e-12# V, s at the steepest that MIPI allows, 150 mV a nanosecond; F of 0.1 m of coaxial wire and the input behind it
CLOCKS = {"the crystal and the thermal core's picture": 27.0, "to the cameras": 37.125, "the links' cores": 99.0, "the picture": 148.5, "the screens' commands": 19.8, "the memory": 1242.0,
          "the cameras' lanes": 891.0, "the screens' lanes": 445.5}                 # MHz, docs/processing.md "Clocks"; all but the memory's and the lanes' own come from one generator
CHANNELS = (("aircraft in distress", 121.5, 0.0125), ("ships in distress, channel 16", 156.8, 0.0125), ("ships' positions", 161.975, 0.0125), ("ships' positions", 162.025, 0.0125),
            ("military aircraft in distress", 243.0, 0.0125), ("distress beacons", 406.05, 0.05), ("weather radio", 162.475, 0.0875), ("MURS", 151.88, 0.0725), ("MURS", 154.585, 0.025),
            ("FRS and GMRS", 462.6375, 0.1), ("FRS and GMRS", 467.6375, 0.1), ("GPS L1", 1575.42, 1.023), ("GPS L2", 1227.6, 1.023), ("GPS L5", 1176.45, 10.23))     # MHz, and how far to both sides

AT = np.geomspace(28e6, 1000e6, 60)                                                 # where the waves are taken apart
SHOWN = np.geomspace(30e6, 960e6, 1400)
FACES, COARSE = {"5 mm further from the face": 5.0, "on nobody": None}, 3.0         # how far the head is moved back for --face, and the cells at the goggle there
SIX = ((1, 0), (1, 2), (0, 1), (0, 2), (2, 0), (2, 1))                              # waves from ahead, from the side, from above, each with its electric field both ways


def everywhere():
    """Waves from the 26 directions in which the faces, edges and corners of a cube lie, each with its electric field both ways."""
    for way in itertools.product((-1, 0, 1), repeat=3):
        if any(way):
            way = np.array(way) / np.linalg.norm(way)
            side = np.cross(way, (0, 0, 1) if abs(way[2]) < 0.9 else (1, 0, 0))
            side /= np.linalg.norm(side)
            yield way, side
            yield way, np.cross(way, side)


# ---------------------------------------------------------------- the goggle in cells
class Cells:
    """Small cells between two corners, each with the number of what fills it."""

    def __init__(self, low, high, size):
        self.low, self.high, self.size = low, high, size
        self.who = np.zeros(np.round((high - low) / size).astype(int), np.uint8)

    def put(self, solid, number):
        who, start, size = self.who, self.low, self.size
        low, high = np.array(solid.bounding_box()).reshape(2, 3)
        if solid.is_empty() or (low > self.high).any() or (high < start).any():
            return
        for k in range(max(int((low[2] - start[2]) / size), 0), min(int((high[2] - start[2]) / size) + 1, who.shape[2])):
            inside = np.zeros(who.shape[:2], np.int32)
            for loop in solid.slice(start[2] + (k + 0.5) * size).to_polygons():     # one way round fills, the other empties
                a = (np.asarray(loop) - start[:2]) / size - 0.5
                for (x0, y0), (x1, y1) in zip(a, np.roll(a, -1, axis=0)):
                    if x0 == x1:
                        continue
                    x = np.arange(max(math.ceil(min(x0, x1)), 0), min(math.ceil(max(x0, x1)), who.shape[0]))
                    y = np.clip(np.ceil(y0 + (x - x0) * (y1 - y0) / (x1 - x0)), 0, who.shape[1]).astype(int)
                    way = 1 if x1 > x0 else -1
                    for i, j in zip(x, y):
                        inside[i, :j] -= way
            who[:, :, k][inside != 0] = number

    def share(self, which, nodes):
        """How much of the cells between these nodes `which` fills. After the last node on each axis stands an empty one."""
        out = which.astype(np.float32)
        for axis, places in enumerate(nodes):
            flat = [-1 if n == axis else 1 for n in range(3)]
            sums = np.concatenate([np.zeros_like(out.take([0], axis)), np.cumsum(out, axis)], axis)
            where = np.clip((places - self.low[axis]) / self.size, 0, which.shape[axis])
            whole = np.minimum(where.astype(int), which.shape[axis] - 1)
            rest = (where - whole).astype(np.float32).reshape(flat)
            sums = sums.take(whole, axis) * (1 - rest) + sums.take(whole + 1, axis) * rest
            out = np.diff(sums, axis=axis, append=sums.take([-1], axis)) / np.append(np.diff(places) / self.size, 1).astype(np.float32).reshape(flat)
        return out


def scene(path, back=0, cell=CELL):
    """Goggle, mount, helmet, head, battery cable and pack in one box, with five ports: pins and cable of the left pod, then of the right one, and the battery
    cable. The head stands so many mm further back, None: there is none."""
    fine, rough = Cells(*NEAR, FINE), Cells(*WORN, ROUGH)                           # fine: 1 for what hangs on the housing, 2 and 3 for the pods, 4 and 5 for their cables, 6 for the pins
    for unit, name, solid in helmet.read_glb(path, pack=True, boards=True)[1]:
        side = {"left pod": 2, "right pod": 3}.get(unit, 1)
        x, f = np.array(solid.bounding_box()).reshape(2, 3).mean(axis=0)[:2] if not solid.is_empty() else (0, 0)
        if name.startswith(PINS):
            fine.put(solid, 6)
        elif name.startswith(CABLE):
            fine.put(solid, 4 if x > 0 else 5)
        elif name.startswith(METAL):
            fine.put(solid, (2 if x > 0 else 3) if name.startswith("Pod cable frame") and f < CUT else side)
        if not name.startswith(SOFT):
            rough.put(solid, 1)
    worn = helmet.read_glb(ROOT / "docs/viewer/helmet.glb")[1]
    block = ndimage.binary_fill_holes(ndimage.binary_closing(rough.who == 1, iterations=2))                         # from outside the goggle is one piece, and so is the pack
    for number, names in ((3, ("Head",)), (2, ("Helmet shell",)), (4, ("Mount ", "Front plate"))):
        for _, name, solid in worn:
            if name.startswith(names) and not (number == 3 and back is None):
                rough.put(solid if number != 3 else solid.translate((0, -back, 0)), number)
                if number == 4:
                    fine.put(solid, 1)
    rough.who[block] = 1

    box = waves.Box(WORN[0] / 1000 - 0.024, WORN[1] / 1000 + 0.024, LARGE / 1000, (NEAR[0] / 1000, NEAR[1] / 1000, cell / 1000))
    nodes = [1000 * a for a in box.at]
    middles = [a + 500 * w for a, w in zip(nodes, box.wide)]
    x, f, z = (((a > low) & (a < high)).reshape([-1 if n == axis else 1 for n in range(3)]) for axis, (a, low, high) in enumerate(zip(middles, *NEAR)))
    here = x & f & z
    in_fine, in_rough = (lambda *numbers, of=cells: of.share(np.isin(of.who, numbers), nodes) for cells in (fine, rough))
    beside = lambda a: ndimage.binary_dilation(a, np.ones((3, 3, 3)))
    pins = in_fine(6) >= 0.25
    house = np.where(here, (in_fine(1) >= 0.25) | pins, (in_rough(1) >= 0.3) | (in_rough(4) >= 0.1))                 # the mount's arm is a thin yoke
    pods, cables = [in_fine(k) >= 0.25 for k in (2, 3)], [in_fine(k) >= 0.12 for k in (4, 5)]
    covers = beside(house) & (middles[1] > COVER)[None, :, None]         # one cell stays free between pod and housing: a thin cover that stands there moves a cell towards the eye, or the pod were open
    pods = [(pod | np.roll(pod & covers, -1, 1)) & ~beside(house) for pod in pods]
    free = here & ((middles[1] > FREE[0]) & (middles[1] < FREE[1]))[None, :, None] & (middles[2] < FREE[2])[None, None, :]
    cut = int(np.argmin(np.abs(middles[1] - CUT)))
    for k in (0, 1):
        room = beside(cables[k]) & free
        house, pods[k] = house & ~room, pods[k] & ~room
        cables[k][:, cut] = False
    box.metal = house | pods[0] | pods[1] | cables[0] | cables[1]
    head = (in_rough(3) >= 0.5) & ~box.metal
    box.eps = np.where(head, HEAD[0], np.where((in_rough(2) >= 0.4) & ~box.metal, SHELL, 1)).astype(np.float32)
    box.sigma = np.where(head, HEAD[1], 0).astype(np.float32)

    def touched(part):
        for axis in range(3):
            part = part | np.roll(part, 1, axis)
        return part

    pins = touched(pins)
    for k in (0, 1):
        pod, cable, joint, gap = touched(pods[k]), touched(cables[k]), {}, {}
        for axis in range(3):
            for way, one, two in ((1, pod, pins), (-1, pins, pod)):
                for at in np.argwhere(one & np.roll(two, -1, axis)):
                    joint[(axis, *map(int, at))] = way
        for x, h in np.argwhere(cable[:, cut] & cable[:, cut + 1]):
            gap[(1, int(x), cut, int(h))] = 1
        box.ports += [(joint, 50.0), (gap, 50.0)]
    way = box.lead(np.array(BATTERY, float) / 1000)
    edge, turn = min(way, key=lambda e: np.linalg.norm(1000 * box.middle(e[0]) - DAMPED[0]))
    box.ports.append(({edge: turn}, DAMPED[1]))
    return box


def net(path, back=0, cell=CELL, one=False):
    """Of a 3D file: the impedances between the ports, and for 1 V/m of each wave the volts there with nothing joined. If one: only the left pod's ring and the
    battery cable, while the right pod's ports stay closed by their ohms."""
    box, (ways, fields), runs, volts = scene(path, back, cell), zip(*everywhere()), [], []
    if one:
        for edges, ohms in box.ports[2:4]:
            box.siemens |= {edge: 1 / ohms / len(edges) for edge in edges}
        del box.ports[2:4]
    for port in range(len(box.ports)):
        run = box.run(waves.pulse(), 40e-9, AT, drive=port, hears=box.shell(), quiet=1e-3)
        volts.append(box.arriving(run, port, AT, ways, fields))
        runs.append({"volts": run["volts"]})
    z = box.impedances(runs)
    return z, box.open(z, np.stack(volts, axis=-1))


def inside(path):
    """The most V/m that any of six waves of 50 V/m leaves in PLACES. The battery cable's port is closed: what flows there then is added from a run in which it is
    driven."""
    box = scene(path)
    ears = [tuple(box.node(np.array(corner) / 1000) for corner in place) for place in PLACES.values()]
    run = lambda drive=None: box.run(waves.pulse(), 40e-9, AT, drive=drive, hears=ears, quiet=1e-3)
    driven, most = run(4), []
    for along, way in SIX:
        box.sheet = (way, along, box.shape[along] - waves.SKIN - 4)
        found = run()
        share = (-found["volts"][:, 4] / driven["volts"][:, 4])[:, None, None, None, None]
        most.append([np.sqrt((np.abs(e + share * d) ** 2).sum(axis=1)).reshape(len(AT), -1).max(axis=1) for e, d in zip(found["fields"][::2], driven["fields"][::2])])
    look = [int(np.argmin(np.abs(AT - 1e6 * f))) for f in LOOKED]
    return {"MHz": list(LOOKED)} | {name: [round(FIELD * float(v), 1) for v in e[look]] for name, e in zip(PLACES, np.max(most, axis=0))}


# ---------------------------------------------------------------- what is joined to it
def hole(length, play, eps):
    """Farads between a pin and the coated round hole that it touches on one side. Lengths in mm, play is the difference of the diameters."""
    coat, gap = COAT[0] / eps, play / 2 / GREASE
    return 2 * math.pi * EPS * PIN / 2 / 1000 * length / math.sqrt(coat * (coat + 2 * gap))


def flats(length, play, eps):
    """The same for a pin between two coated flats: it touches one of them."""
    return sum(math.pi * EPS / 1000 * length * math.sqrt(PIN * GREASE / (COAT[0] / eps + gap / GREASE)) for gap in (0, play))


def farads(when):
    """From pod to housing through the coats, the least and the most. None: metal on metal."""
    feet = EPS * FEET[0] / 1000 / (2 * COAT[0] / COAT[1] + FEET[1])
    if not HOLES[when]:                                                             # bare holes: only the carrier's feet are left, or a screw that goes through its coat
        return feet, None
    (a, a0, a1), (b, b0, b1) = HOLES[when]
    least, most = hole(a, a1, COAT[1]) + flats(b, b1, COAT[1]), hole(a, a0, COAT[2]) + flats(b, b0, COAT[2])
    return 1 / (1 / least + 1 / feet), most


def spare():
    """Henry of the cable's ends along the walls, the least and the most."""
    length, above, radius = SPARE
    return [2e-7 * length * math.acosh(h / radius) for h in above]


def foil(f, strip):
    """Ohms that a strip of magnetic foil adds to the cable round which it is wound."""
    mu, peak, wide = FOIL
    (long, radius), (thick, glue, turns) = strip, SHEET
    girth = 2 * math.pi * (radius + (thick + glue) * turns / 2)
    return 2j * math.pi * f * MU * (mu / (1 + (1j * f / peak) ** wide)) * long * thick * turns / girth / 1000


def smooth(f, values):
    """Between the frequencies at which the waves were taken apart: what a capacitor does is straight only times its frequency."""
    w = 2 * np.pi * AT
    a = values.reshape(len(AT), -1) * w[:, None]
    out = np.stack([np.interp(f, AT, c.real) + 1j * np.interp(f, AT, c.imag) for c in a.T], axis=1) / (2 * np.pi * f)[:, None]
    return out.reshape((len(f),) + values.shape[1:])


def currents(z, volts, pins, henry, loss, strips=(0, 0), f=SHOWN):
    """Amperes on a screen's cable's shields for 1 V/m at each of the frequencies f, for the worst pod, direction and way of the electric field; and on the
    battery cable. z and volts are for these frequencies too, the volts with one column for each wave."""
    w, last = 2 * np.pi * f, z.shape[2] - 1
    t = np.zeros(z.shape, complex)
    for k in range(0, last, 2):
        t[:, k, k] = 0.001 if pins is None else (loss - 1j) / (w * pins)
        t[:, k + 1, k + 1] = SHIELDS * np.sqrt(f / 100e6) + 1j * w * (henry + 2 * PLUG) + strips[0] * foil(f, STRIPS[0])
    t[:, last, last] = strips[1] * foil(f, STRIPS[1])
    a = np.abs(np.linalg.solve(z + t, volts))
    both = np.hypot(a[:, :, ::2], a[:, :, 1::2])                                    # the worst way in which the field of a wave may swing
    return both[:, 1:last:2].max(axis=(1, 2)), both[:, last].max(axis=1)


def share_of_limit(f, amperes):
    """How large the volts in the two plugs are beside what the screens' inputs bear."""
    return amperes * 2 * np.pi * f * 2 * PLUG / np.where(f < BEARS[2], BEARS[0], BEARS[1])


def received(f, amperes):
    """dBm that the radio receives from the goggle 0.3 m away. What 5 W of the radio do to the ring, the ring does to the radio: if 5 W bring I amperes into
    it, then V volts in it bring V2 I2 / (4 x 5 W) to the radio (antennas work the same both ways). The volts stand in the cable's plugs. First those of
    the clocks of the screen's links, if one of their lines lay at this frequency, then those of the edges with which each row begins."""
    (high, rise), n = EDGE, f / ROWS
    clocks = PAIRS * np.where(f < TELLS[2], TELLS[0] / math.sqrt(2), TELLS[1]) / 25
    edges = LINES * math.sqrt(2) * high / (math.pi ** 2 * n ** 2 * ROWS * rise) * 2 * np.pi * f * LOAD
    return [10 * np.log10((a * 2 * np.pi * f * 2 * PLUG * amperes) ** 2 / (4 * WATTS) / 0.001) for a in (clocks, edges)]


def below(f, dbm):
    """How many dB the goggle stays below what RE102 allows the Army's things on the ground, 1 m away: https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5005.pdf"""
    field = np.sqrt(4 * 73 * 10 ** (dbm / 10) / 1000) * math.pi * f / waves.C * 0.3                                # what a dipole of half a wave has received, V/m at 1 m
    return 24 + 20 * np.log10(np.maximum(f, 100e6) / 100e6) - 20 * np.log10(field * 1e6)


def meets():
    """Where a clock, or a multiple of it, falls into a channel."""
    return [[what, mhz, n, round(n * mhz, 3), name] for what, mhz in CLOCKS.items() for n in range(1, int(1600 / mhz) + 1)
            for name, middle, side in CHANNELS if abs(n * mhz - middle) <= side]


def rings(when, z, volts, curves):
    """What waves of 50 V/m drive round the screens' cables, over every way in which the rings may be joined, and what the goggle sends out by them: with and
    without foil. With curves: over the frequency too."""
    least, most = farads(when)
    most, out, keep = most or 4 * least, {}, np.arange(0, len(SHOWN), 4)
    z, volts = smooth(SHOWN, z), smooth(SHOWN, np.moveaxis(volts, 0, -1))
    joined = [(pins, henry, loss) for pins in np.geomspace(least, most, 120 if curves else 40) for henry in np.linspace(*spare(), 3) for loss in LOSS]
    links = np.abs(SHOWN / 1e6 / CLOCKS["the screens' lanes"] - 1) < 0.1
    short = lambda a: [float(f"{x:.3g}") for x in 1000 * a[keep]]
    for name, strips in CURES.items():
        a, battery = FIELD * np.array([currents(z, volts, *one, strips) for one in joined]).transpose(1, 0, 2)      # A, for each way in which a ring may be joined
        tops, bears = a.argmax(axis=1), share_of_limit(SHOWN, a).max(axis=1)
        clocks, edges = received(SHOWN, a.max(axis=0))
        out[name] = {"rings_at_MHz": [round(float(SHOWN[t]) / 1e6) for t in (tops.min(), tops.max())]} if name == "bare" else {}
        out[name] |= {"mA": [round(1000 * float(x), 1) for x in (a.max(axis=1).min(), a.max())],
                      "of_what_the_inputs_bear": [round(float(x), 2) for x in (bears.min(), bears.max())], "battery_cable_mA": round(1000 * float(battery.max())),
                      "edges_dBm": round(float(edges.max())), "edges_below_RE102_dB": round(float(below(SHOWN, edges).min())),
                      "clocks_dBm": round(float(clocks[links].max())), "clocks_below_RE102_dB": round(float(below(SHOWN, clocks)[links].min()))}
        if curves:
            one = FIELD * currents(z, volts, math.sqrt(least * most), np.mean(spare()), math.sqrt(LOSS[0] * LOSS[1]), strips)[0]
            out[name] |= {"least": short(a.min(axis=0)), "most": short(a.max(axis=0)), "one": short(one)}
    if curves:
        out["MHz"] = [round(float(f) / 1e6, 1) for f in SHOWN[keep]]
        out["metal_on_metal_mA"] = round(1000 * FIELD * float(currents(z, volts, None, spare()[0], LOSS[0])[0][SHOWN < 300e6].max()), 1)
    return out


def study(when, path):
    """Everything about one version's rings."""
    begin = time.time()
    z, volts = net(path)
    ring = [(z[:, k + 1, k + 1] - z[:, k + 1, k] * z[:, k, k + 1] / z[:, k, k]).imag / (2 * np.pi * AT) for k in (0, 2)]                    # with the pins joined
    mid = int(np.argmin(np.abs(AT - 150e6)))
    out = {"ring_nH": [round(1e9 * float(r[mid]), 1) for r in ring], "spare_nH": [round(1e9 * h, 1) for h in spare()],
           "pF": [round(1e12 * c) if c else None for c in farads(when)],
           "both_ways_percent": round(100 * float(np.abs(z / z.transpose(0, 2, 1) - 1)[mid].max()), 2)} | rings(when, z, volts, True)
    return out | {"seconds": round(time.time() - begin)}


# ---------------------------------------------------------------- the picture
def draw(found):
    """What waves of 50 V/m drive along the shields of a screen's cable, over their frequency: as the ring is, and with the foil."""
    INK, SOFTER, LINE, WHITE = "#191919", "#666666", "#dddddd", "#ffffff"
    left, right, top, foot, highest, out, mhz = 64, 846, 112, 432, 2000, [], found["MHz"]

    def x(f):
        return left + (right - left) * math.log(f / 30) / math.log(960 / 30)

    def y(ma):
        return foot - (foot - top) * math.log(min(max(ma, 1), highest)) / math.log(highest)

    def text(a, b, words, ink=INK, anchor="start", weight="normal"):
        out.append(f'<text x="{a:.0f}" y="{b:.0f}" fill="{ink}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')

    def way(fs, values):
        return "L".join(f"{x(f):.1f} {y(v):.1f}" for f, v in zip(fs, values))

    text(left, 22, "Radios that may be near send at", SOFTER)
    for low, high, name, up in ((30, 88, "the Army's", 0), (118, 137, "aircraft", 17), (137, 174, "hand-held", 0), (225, 400, "military aircraft", 0), (400, 512, "hand-held", 0)):
        out.append(f'<rect x="{x(low) + 1:.1f}" y="62" width="{x(high) - x(low) - 2:.1f}" height="9" fill="#c7ccd3"/>')
        text((x(low) + x(high)) / 2, 55 - up, name, SOFTER, "middle")
    text(left, 98, "mA on the shields of a screen's cable, in waves of 50 V/m", SOFTER)
    for v in (1, 10, 100, 1000):
        out.append(f'<path d="M{left} {y(v):.1f}H{right}" stroke="{SOFTER if v == 1 else LINE}"/>')
        text(left - 8, y(v) + 5, f"{v:,}", SOFTER, "end")
    for f in (30, 50, 100, 200, 300, 500, 960):
        out.append(f'<path d="M{x(f):.1f} {foot}v5" stroke="{SOFTER}"/>')
        text(x(f), foot + 21, f"{f} MHz" if f == 960 else f, SOFTER, "end" if f == 960 else "middle")
    for name, pale, ink in (("bare", "#ebebeb", "#9a9a9a"), ("with foil", "#d8e8fb", "#257de0")):
        a = found[name]
        out.append(f'<path d="M{way(mhz, a["most"])}L{way(mhz[::-1], a["least"][::-1])}Z" fill="{pale}"/>')
        out.append(f'<path d="M{way(mhz, a["one"])}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>')
    bears = [1000 * (BEARS[0] if f < BEARS[2] / 1e6 else BEARS[1]) / (2 * math.pi * f * 1e6 * 2 * PLUG) for f in mhz]
    first = next(n for n, v in enumerate(bears) if v <= highest)
    out.append(f'<path d="M{way(mhz[first:], bears[first:])}" fill="none" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    text(x(270), y(230), "what the screens' inputs bear", SOFTER)
    text(x(31), y(100) + 17, "as the ring is:", weight="bold")
    text(x(31), y(100) + 35, "somewhere in the grey")
    text(x(31), y(100) + 53, "field, such as the line")
    text(x(265), y(40), "with the foil", weight="bold")
    PICTURE.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 466" font-family="sans-serif" font-size="14"><rect width="100%" height="100%" fill="{WHITE}"/>'
                       + "".join(out) + "</svg>\n")


# ---------------------------------------------------------------- does it calculate right?
def test():
    """Waves, an antenna and a wire's inductance against textbooks; and a ring with a capacitor, once with the capacitor among the cells and once joined afterwards."""
    good, pulse, w = [], waves.pulse(), 2 * np.pi

    def row(what, got, should, within):
        good.append(abs(got / should - 1) <= within)
        print(f"{what:112s}{got:9.4g}{should:9.4g}  {'ok' if good[-1] else 'OFF'}", flush=True)

    box = waves.Box((-0.045,) * 3, (0.045,) * 3, 0.003)
    box.sheet = (2, 1, box.shape[1] - waves.SKIN - 4)
    here = tuple(int(n) // 2 for n in box.shape)
    f = np.array([30e6, 150e6, 960e6])
    fields = box.run(pulse, 10e-9, f, hears=[(here, tuple(n + 1 for n in here))], quiet=1e-5)["fields"]
    for n, name in enumerate(("electric", "magnetic")):
        for k in (0, 1, 2):
            row(f"the {name} field of a wave of 1 V/m in an empty box, at {f[k] / 1e6:.0f} MHz", np.linalg.norm(np.abs(fields[n][k])), 1, 0.02)

    wire = waves.Box((-0.04, -0.04, -0.19), (0.04, 0.34, 0.19), 0.005)              # 0.3 m of thin wire, driven in its middle
    x, y, z = wire.node((0, 0, 0))
    wire.lead([(0, 0, -0.15), (0, 0, 0.15)])
    wire.ports = [({(2, x, y, z): 1}, 73.0)]
    there, f = wire.node((0, 0.3, 0)), np.linspace(420e6, 520e6, 101)
    found = wire.run(pulse, 40e-9, f, drive=0, hears=[(there, tuple(n + 1 for n in there))], quiet=1e-3)
    amperes = (1 - found["volts"][:, 0]) / 73
    ohms = found["volts"][:, 0] / amperes
    k = int(np.argmin(np.abs(ohms.imag)))
    watts = np.abs(amperes[k]) ** 2 * ohms[k].real
    row(f"an antenna of half a wave, at {f[k] / 1e6:.0f} MHz where it takes the current in step: ohms", ohms[k].real, 73, 0.08)
    row("V/m that it makes 0.3 m away with 5 W", np.abs(found["fields"][0][k, 2, 0, 0, 0]) * math.sqrt(WATTS / watts), 60 * math.sqrt(WATTS / 73) / math.hypot(0.3, 0.15), 0.05)

    side, cell, farad = 0.06, 0.003, 10e-12                                          # a square of wire

    def square(box):
        box.lead([(0, 0, 0), (side, 0, 0), (side, side, 0), (0, side, 0), (0, 0, 0)])
        one, two = (0, *box.node((side / 2, 0, 0))), (0, *box.node((side / 2, side, 0)))
        box.ports = [({one: 1}, 50.0), ({two: -1}, 50.0)]
        return two

    ring = waves.Box((-0.02, -0.02, -0.02), (side + 0.02, side + 0.02, 0.02), cell)
    two = square(ring)
    f = np.array([60e6, 100e6, 118e6, 160e6, 465e6])
    runs = [ring.run(pulse, 60e-9, f, drive=n, hears=ring.shell()) for n in (0, 1)]
    z = ring.impedances(runs)
    ring.sheet = (0, 1, ring.shape[1] - waves.SKIN - 3)
    wave = ring.run(pulse, 60e-9, f)["volts"]
    volts = ring.open(z, wave)
    later = np.abs([np.linalg.solve(z[k] + np.diag([50, 1 / (1j * w * f[k] * farad)]), volts[k])[0] for k in range(len(f))])
    row("nH of a square of thin wire, 60 mm wide, its radius taken as a fifth of a cell", 1e9 * (z[0].sum() / (w * f[0])).imag, 800 * side * (math.log(side / cell / 0.2) - 0.774), 0.06)
    row("the same impedance from the one side to the other and back", abs(z[1, 0, 1]), abs(z[1, 1, 0]), 0.001)
    grown = waves.Box((-0.05, -0.05, -0.05), (side + 0.05, side + 0.05, 0.05), 3 * cell, ((-0.009, -0.009, -0.009), (side + 0.009, side + 0.009, 0.009), cell))
    square(grown)
    row("nH of the same square in a box whose cells grow to 9 mm", 1e9 * (grown.impedances([grown.run(pulse, 60e-9, f, drive=n) for n in (0, 1)])[0].sum() / (w * f[0])).imag,
        1e9 * (z[0].sum() / (w * f[0])).imag, 0.01)
    there = ring.arriving(runs[0], 0, f, [(0, -1, 0)], [(1, 0, 0)])[0]
    for k in (0, 4):
        row(f"mV that a wave of 1 V/m brings to it at {f[k] / 1e6:.0f} MHz: out of what it sends when it is driven, and by the wave itself", 1000 * abs(there[k]), 1000 * abs(wave[k, 0]), 0.005)
    ring.ports, ring.farads = ring.ports[:1], {two: farad}
    ring.wire[two] = False
    direct = np.abs(ring.run(pulse, 60e-9, f)["volts"][:, 0]) / 50
    for k in range(4):
        row(f"mA in it with 10 pF and 50 ohm at {f[k] / 1e6:.0f} MHz for 50 V/m, joined afterwards and among the cells", 50e3 * later[k], 50e3 * direct[k], 0.02)

    turn = np.linspace(0, w, 20001)[:-1]
    gap = COAT[0] / 7 + 0.0175 * (1 - np.cos(turn)) / GREASE
    row("pF between a pin and the coated hole round it, 11 mm long with 0.035 mm of play, against the sum over small pieces", 1e12 * hole(11, 0.035, 7), 1e9 * EPS * PIN / 2 * 11 * (w / 20000 / gap).sum(), 0.001)
    mu, peak, wide = FOIL
    for f, real, lost in ((1e6, 102, 5), (13.56e6, 80, 30)):
        got = mu / (1 + (1j * f / peak) ** wide) + 1
        row(f"the foil's permeability at {f / 1e6:.4g} MHz against its data sheet", got.real, real, 0.02)
        row("    and what it loses", -got.imag, lost, 0.05)
    print("all within their limits" if all(good) else f"{len(good) - sum(good)} are off")
    return 0 if all(good) else 1


def main(*args):
    if "--test" in args:
        return test()
    when, path = (BEFORE, pathlib.Path(args[args.index("--before") + 1])) if "--before" in args else (NOW, ROOT / "docs/viewer/goggle.glb")
    found = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    kept = found.get(when, {})
    if "--inside" in args:
        found[when] = kept | {"inside_V_m": inside(path)}
    elif "--face" in args:
        found[when] = kept | {"face": {name: rings(when, *net(path, back, COARSE, True), False) for name, back in FACES.items()}}
    else:
        found[when], found["meets"] = {k: v for k, v in kept.items() if k in ("inside_V_m", "face")} | study(when, path), meets()
    short = lambda d: {k: short(v) if isinstance(v, dict) else v for k, v in d.items() if not (isinstance(v, list) and len(v) > 9)}
    print(when, json.dumps(short(found[when])), *(" ".join(map(str, r)) for r in found.get("meets", [])), sep="\n")
    RECORD.write_text(json.dumps(found) + "\n")
    if "bare" in found.get(NOW, {}):
        draw(found[NOW])


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
