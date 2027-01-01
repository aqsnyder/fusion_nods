"""A spark from a charged person (ENV-17) into an eyepiece or a lid: what it drives along the screen's cable, and whether it jumps to a board.

    spark.py            writes spark.json and docs/assets/img/spark.svg, five seconds
    spark.py --test     the spark against the four numbers of its standard, the ring against a sum by hand, the jump against TI's number

The boards' ground is joined to the housing at every screw: what hits the housing runs off on its outside. Two kinds of parts are not joined to it. Every lid
lies on a coat, and so do the heads of its screws. At some 1,000 V a spark breaks through the coat under one of these heads, outside the seals. lids() looks
how far behind each lid the nearest electronics stand: it must take more volts to jump there.

And since v0.15 the pods stand on coats that insulate (D-137). To a spark a coat is a capacitor, so a part of its current takes the other way to the housing, the thirty
shields of the screen's cable. radio.py has worked out that ring of pins and cable for a radio's waves. Here the spark's current is taken apart into its
frequencies and driven through the same ring.

Needs what radio.py needs, and its record.
"""
import itertools
import json
import math
import pathlib
import re
import sys

import numpy as np

import radio
from radio import EPS, NOW, PLUG, SHIELDS, STRIPS

RECORD = pathlib.Path(__file__).with_name("spark.json")
PICTURE = radio.ROOT / "docs/assets/img/spark.svg"
VOLTS = 8.0                     # kV by touch, MIL-STD-461G CS118: 150 pF through 330 ohm, https://www.atecorp.com/compliance-standards/mil/cs118
ASKED = {"peak, A": (30, 0.15), "rise, ns": (0.8, 0.25), "after 30 ns, A": (16, 0.3), "after 60 ns, A": (8, 0.3)}         # of 8 kV, IEC 61000-4-2, and how far off it may be
SPARK = (16.6, 9.3), (1.1e-9, 2e-9, 12e-9, 37e-9), 1.8                             # A at 4 kV, s: the formula of the standard's second edition, https://core.ac.uk/download/228551475.pdf
BREAKS = 1500.0, 2000.0, 0.050  # V that go through 0.05 mm of hard coat: https://www.finishing.com/69/05.shtml
SCREW = 0.5e-9, 0.01            # H and ohm of a screw that goes through its coat, and of the pins themselves: a guess
LINE = 50.0                     # ohm, each line of a screen's link
LIDS = ("Rear cover", "Button lid", "Key plate", "Pod cover", "Thermal window ring", "Thermal window, germanium 25 x 3", "Camera nut", "Camera window cap", "Socket chamber cap",
        "Lens cell", "Field lens retaining ring")                                   # outside parts that lie on coats, with coats under the heads of their screws
BEHIND = re.compile(r"Board [AFBD]: (?!board)|Screen|Image sensor|Thermal core|Battery wires, socket|Infrared")          # what a spark may not get to. Flat cables wear their own film
FAR = 5.0                       # mm
STEP, COUNT = 25e-12, 1 << 17   # s
T = np.arange(COUNT) * STEP
F = np.fft.rfftfreq(COUNT, STEP)
F[0] = 1e3                      # a steady current would find no resistance at all


def spark(t, kilovolts=VOLTS):
    (one, two), (a, b, c, d), n = SPARK
    full = lambda rise, fall: math.exp(-rise / fall * (n * fall / rise) ** (1 / n))
    front, back = (t / a) ** n, (t / c) ** n
    return kilovolts / 4 * (one / full(a, b) * front / (1 + front) * np.exp(-t / b) + two / full(c, d) * back / (1 + back) * np.exp(-t / d))


def numbers(amps):
    """The four by which the standard knows a spark."""
    top = int(amps.argmax())
    begin, end = np.interp([0.1 * amps[top], 0.9 * amps[top]], amps[:top + 1], T[:top + 1])
    return dict(zip(ASKED, (float(amps[top]), float(end - begin) * 1e9, *(float(np.interp(begin + late, T, amps)) for late in (30e-9, 60e-9)))))


def coats():
    """Farads from a pod to its pins, the least and the most, and from the pins' carrier to the housing."""
    least, most = radio.farads(NOW)
    feet = EPS * radio.FEET[0] / 1000 / (2 * radio.COAT[0] / radio.COAT[1] + radio.FEET[1])
    return (1 / (1 / least - 1 / feet), most), feet


def struck(hole, feet, henry, foil, holds=True, touches=False, amps=None):
    """The spark goes into one pod and leaves by the housing. Volts across the coat in its holes and under the carrier's feet, amperes along its cable, and volts
    that lines and shields don't have in common in the cable's two plugs. holds: the coat in the holes does. touches: the carrier has metal on metal."""
    w = 2 * np.pi * F
    metal = 1 / (SCREW[1] + 1j * w * SCREW[0])
    cable = 1 / (0.02 + SHIELDS * np.sqrt(F / 100e6) + 1j * w * (henry + 2 * PLUG) + foil * radio.foil(F, STRIPS[0]))
    pin, other, foot = 1j * w * hole if holds else metal, 1j * w * hole, metal if touches else 1j * w * feet
    y = np.zeros((len(F), 3, 3), complex)                                           # the pod that is struck, the carrier, the other pod
    y[:, 0, 0], y[:, 1, 1], y[:, 2, 2] = pin + cable, pin + other + foot, other + cable
    y[:, 0, 1] = y[:, 1, 0] = -pin
    y[:, 1, 2] = y[:, 2, 1] = -other
    drive = np.zeros((len(F), 3, 1), complex)
    drive[:, 0, 0] = np.fft.rfft(spark(T) if amps is None else amps)
    v = np.linalg.solve(y, drive)[:, :, 0]
    back = lambda x: np.fft.irfft(x, COUNT)
    return back(v[:, 0] - v[:, 1]), back(v[:, 1]), back(v[:, 0] * cable), back(v[:, 0] * cable * 1j * w * 2 * PLUG)


def jumps(mm):
    """Volts that go through such a gap in air or dry nitrogen of one atmosphere, between faces: Paschen's law by this formula,
    which lies a tenth below what was measured at 0.1 mm: https://pe2bz.philpem.me.uk/Power/-%20HV/Site-101-Information-HV/paschen.htm"""
    return 1000 * (2.422 * mm + 6.08 * math.sqrt(mm / 10))


def lids():
    """mm from each lid to the nearest electronics behind it."""
    parts = [(unit, name, solid) for unit, name, solid in radio.helmet.read_glb(radio.ROOT / "docs/viewer/goggle.glb", boards=True)[1] if not solid.is_empty()]
    out = {}
    for lid in LIDS:
        gaps = [(one.min_gap(other, FAR), name) for unit, n, one in parts if n == lid
                for where, name, other in parts if BEHIND.match(name) and (where == unit or "pod" not in unit + where)]
        gap, name = min(gaps)
        out[lid] = {"mm": round(gap, 2), "to": name, "V that jump there": round(jumps(gap), -1)} if gap < FAR else {"mm": f"over {FAR:.0f}"}
    return out


def main():
    if "--test" in sys.argv:
        return test()
    kept = json.loads(radio.RECORD.read_text())[NOW]
    holes, feet = coats()
    ways = list(itertools.product(holes, [(kept["ring_nH"][0] + more) * 1e-9 for more in kept["spare_nH"]], (False, True)))
    breaks = [round(v * radio.COAT[0] / BREAKS[2]) for v in BREAKS[:2]]
    out = {"the spark": {k: round(v, 1) for k, v in numbers(spark(T)).items()} | {"charge, uC": round(float(spark(T).sum() * STEP * 1e6), 2)},
           "pF in the holes and under the feet": [round(c * 1e12) for c in (*holes, feet)], "V that break the coat in a hole, and the two under a foot": breaks + [2 * v for v in breaks]}
    for name, foil, holds in (("with the foil of D-139", 1, True), ("without it", 0, True), ("with it, once the coat in a hole is pierced", 1, False)):
        found = [struck(hole, feet, henry, foil, holds, touches) for hole, henry, touches in ways]
        span = lambda k: [float(f"{x:.2g}") for x in sorted(float(np.abs(one[k]).max()) for one in found)[::len(found) - 1]]
        bears = radio.BEARS[1]
        out[name] = {"V across the coat in the holes": span(0), "V across the coats under the feet": span(1), "A along the cable's shields": span(2), "V in common in its plugs": span(3),
                     "ns with more than the screens understand": [round(float((np.abs(one[3]) > bears).sum() * STEP * 1e9)) for one in sorted(found, key=lambda one: (np.abs(one[3]) > bears).sum())[::len(found) - 1]],
                     "mA into a line of the screen": [round(1000 * v / LINE) for v in span(3)]}
    out["behind the lids"] = lids()
    RECORD.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    draw(out["behind the lids"], breaks)


def draw(found, breaks):
    """At how many volts a spark jumps from each lid to what stands nearest behind it, beside those at which the coat under the lid's screws gives way."""
    INK, SOFTER, HAIR, BLUE, ORANGE = "#191919", "#666666", "#dddddd", "#257de0", "#f47230"
    left, top, across, row, most = 300, 82, 470, 29, 14000
    plain = {"Socket chamber cap": "Cap behind the battery socket", "Thermal window, germanium 25 x 3": "Thermal window", "Field lens retaining ring": "Ring of an eyepiece's last lens",
             "Lens cell": "Lens cell of an eyepiece", "Camera window cap": "Cap of a camera's window"}
    x, out = (lambda volts: left + across * volts / most), []

    def text(at, to, words, ink=INK, more=""):
        out.append(f'<text x="{at:.0f}" y="{to:.0f}" fill="{ink}"{more}>{words}</text>')
    lids = sorted(((d["V that jump there"], d["mm"], lid, d["to"]) for lid, d in found.items() if "to" in d), key=lambda one: one[0])
    bottom = top + row * len(lids)
    text(16, 24, "At how many volts a spark jumps from a cover to what stands nearest behind it", more=' font-weight="bold"')
    out.append(f'<rect x="{x(breaks[0]):.1f}" y="{top - 10}" width="{x(breaks[1]) - x(breaks[0]):.1f}" height="{bottom - top + 10}" fill="{HAIR}"/>')
    text(x(breaks[0]) - 2, top - 20, f"at {breaks[0]:,} to {breaks[1]:,} V it gets out through the coat under one of the cover's screws", SOFTER)
    for n, (volts, mm, lid, behind) in enumerate(lids):
        y, near = top + row * n, volts < 2 * breaks[1]
        text(left - 12, y + 15, f'{plain.get(lid, lid)} <tspan fill="{SOFTER}">{mm:.2f} mm</tspan>', more=' text-anchor="end"')
        out.append(f'<path d="M{left} {y + 2}H{x(volts) - 4:.1f}a4 4 0 0 1 4 4v10a4 4 0 0 1 -4 4H{left}Z" fill="{ORANGE if near else BLUE}"/>')
        text(x(volts) + 8, y + 15, f"{volts:,.0f}" + (": tape goes between" if near else ""))
    out.append(f'<path d="M{left} {top - 10}V{bottom}" stroke="{SOFTER}"/>')
    PICTURE.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {left + across + 60} {bottom + 14}" font-family="sans-serif" font-size="14">\n'
                       '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def test():
    good = True
    for (what, (right, within)), ours in zip(ASKED.items(), numbers(spark(T)).values()):
        fits = abs(ours / right - 1) <= within
        good &= fits
        print(f"{what}: {ours:.3g}, where {right} is asked for, to {within:.0%}{'' if fits else ': WRONG'}")
    # Without foil and resistance, with the carrier on metal, one pod is a capacitor beside an inductor. A current that jumps to I swings its volts to I x sqrt(L / C)
    hole, henry, amps = 100e-12, 20e-9 - 2 * PLUG, np.where(T < 1e-6, 10.0, 0.0)
    volts = struck(hole, 1e-6, henry, 0, amps=amps)[0][:int(20e-9 / STEP)].max()
    right = 10 * math.sqrt(20e-9 / hole)
    fits = abs(volts / right - 1) < 0.05
    print(f"volts of 10 A that begin at once, on 20 nH and 100 pF: {volts:.0f}, where {right:.0f} is right{'' if fits else ': WRONG'}")
    near = abs(jumps(0.25) / 1500 - 1) < 0.1
    print(f"volts that jump over 0.25 mm: {jumps(0.25):.0f}, where TI reckons with about 1500 (https://www.ti.com/lit/pdf/slua368){'' if near else ': WRONG'}")
    return not (good and fits and near)


if __name__ == "__main__":
    sys.exit(main())
