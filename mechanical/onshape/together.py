#!/usr/bin/env python3
"""Can the goggle be put together? Takes it apart step by step and reports every part that is in the way.

    python3 mechanical/onshape/together.py             # head unit, pods, camera modules and battery pack
    python3 mechanical/onshape/together.py pod pack    # some of them

ORDER is the order of building. For each step the parts that go in together are moved back out along the given way, past the
parts that are already there at that point, and nothing may touch. A straight screwdriver must reach every screw. Cables,
flexes, seals and pads bend, so they are left out, and so are threads that turn into each other.
Needs Onshape access, manifold3d and numpy.
"""
import fnmatch
import sys
from concurrent.futures import ThreadPoolExecutor

import layout
import model

SOFT = ["Pod cable, micro-coax", "Pod cable grommet*", "Pod plug", "Camera flex", "Board C, thermal flex", "DF40C-80DS receptacle", "Flat cable*", "Light wires*",
        "Battery cable, *", "Battery gasket", "Cable strain relief*", "USB plug*", "O-ring*", "Eyecup", "Thermal pad*", "Button cap", "Screen tail", "Insulating*", "Drag pellet*"]
THREADS = [("Lens cell", "Pod body"), ("Low-light lens*", "Camera cell"), ("Set screw*", "*"), ("Screw*", "*"), ("Shoe screw*", "*")]
BACK, AHEAD, UP, DOWN, LEFT, RIGHT = (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)      # x to the wearer's left, ahead of the eyes, up
M16, M20 = 1.5, 1.75            # radius of a screwdriver's shaft for M1.6 and M2 screws


def go(way, mm):
    return tuple(c * mm for c in way)


# what goes in, the way out again as a list of moves, and the screws of this step with the side their driver comes from
ORDER = {
    "camera": [
        ("Camera cell", ["Camera cell"], [], []),
        ("Board B with the sensor, from behind", ["Board B*", "Image sensor*", "Sensor regulator", "Camera flex connector*"], [go(BACK, 20)], [("Screw M1.6 x 4, pan head", BACK, M16)]),
        ("Lens, screwed in from the front", ["Low-light lens*"], [go(AHEAD, 30)], []),
    ],
    "pod": [
        ("Pod body", ["Pod body"], [], []),
        ("Carrier with the screen, from the front", ["Display carrier", "Screen, *"], [go(AHEAD, 20)], []),
        ("Board D, after folding the screen's tail", ["Board D*", "Screen connector*", "Pod cable connector*", "Screen supply*", "Supply inductor"], [go(AHEAD, 20)], []),
        ("Pod cover, after plugging tail and cable", ["Pod cover"], [go(AHEAD, 20)], [("Screw M1.6 x 12*", AHEAD, M16)]),
        ("Lens cell with its lenses, screwed in from the eye's side", ["Lens cell", "Lens *", "Field lens*"], [go(BACK, 30)], []),
        ("Drag screw on its pellet", [], [], [("Set screw M2.5*", BACK, 0.75)]),
    ],
    "head": [
        ("Sensor housing", ["Sensor housing"], [], []),
        ("Flood light windows, bonded from the front", ["Flood light window*"], [go(AHEAD, 10)], []),
        ("Flood light boards, from below", ["Flood light board*", "Infrared LED*:low"], [go(BACK, 3), go(DOWN, 25)], []),
        ("Spot light, from the front", ["Spot *", "Infrared LED*:high"], [go(AHEAD, 20)], []),
        ("Mount shoe", ["Dovetail*"], [go(UP, 20)], [("Shoe screw*", UP, M20)]),
        ("Thermal core, from behind", ["Thermal core*", "Thermal lens*", "Core connector*"], [go(BACK, 60)], []),
        ("Left camera module, from behind", ["left camera"], [go(BACK, 60)], [("Screw M2 x 5, countersunk:left", AHEAD, M20)]),
        ("Right camera module, from behind", ["right camera"], [go(BACK, 60)], [("Screw M2 x 5, countersunk:right", AHEAD, M20)]),
        ("Focus rings, from the front", ["Focus ring"], [go(AHEAD, 15)], []),
        ("Board A, from below, with the battery cable and the flat cable plugged in", ["Board A, main", "Battery cable connector", "Board F connector*", "Camera flex connector*:low", "Thermal flex connector*", "Configuration flash",
                                  "Converter", "LPDDR4*", "Microcontroller", "Motion sensor", "Ti180*", "USB-C socket*", "Pod cable connector*:low"], [go(DOWN, 25)], [("Screw M2 x 5, pan head", DOWN, M20)]),
        ("Board F, from the side, on the flat cable", ["Board F, *", "Board A connector*", "Light connector*", "Light driver", "Driver inductor", "Tactile switch"], [go(LEFT, 20)], []),
        ("Button cover", ["Button cover"], [go(LEFT, 20)], [("Screw M1.6 x 6, pan head", LEFT, M16)]),
        ("Rear cover", ["Rear cover"], [go(BACK, 30)], [("Screw M1.6 x 4, countersunk", BACK, M16)]),
        ("Left pod, from below, at 64 mm", ["left pod"], [go(DOWN, 40)], []),
        ("Right pod, from below, at 64 mm", ["right pod"], [go(DOWN, 40)], []),
        ("Left eye-spacing pins, from the side", ["Eye-spacing pin*:left"], [go(LEFT, 45)], []),
        ("Right eye-spacing pins, from the side", ["Eye-spacing pin*:right"], [go(RIGHT, 45)], []),
        ("Bottom cover, after plugging flexes and pod cables", ["Bottom cover"], [go(DOWN, 20)], [("Screw M1.6 x 6, countersunk", DOWN, M16), ("Screw M2 x 8, pan head", DOWN, M20)]),
        ("Later: bottom cover off, pods in place", ["Bottom cover"], [go(DOWN, 20)], []),
        ("Later: rear cover off, pods in place", ["Rear cover"], [go(BACK, 2.1), go(UP, 6.6), go(BACK, 40)], []),
        ("Later: button cover off", ["Button cover"], [go(LEFT, 20)], []),
    ],
    "pack": [
        ("Tray", ["Battery tray"], [], []),
        ("Board E, its USB socket into the wall last", ["Board E*", "Charger*", "Protection*", "USB-C connector"], [go(UP, 1.1), go(AHEAD, 25)], [("Screw M2 x 5, pan head", AHEAD, M20)]),
        ("Cells, welded together", ["Cell *", "Nickel tab"], [go(AHEAD, 30)], []),
        ("Lid", ["Battery lid"], [go(AHEAD, 20)], [("Screw M2 x 12, pan head", AHEAD, M20)]),
    ],
}


def shift(solid, move):
    return solid.translate((move[0], -move[1], move[2]))


def middle(solid):
    b = solid.bounding_box()
    return (b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, (b[2] + b[5]) / 2


def pick(parts, patterns):
    """Parts by name; ":left", ":right", ":low" and ":high" choose between twins, "left pod" and the like take a whole unit."""
    got = []
    for p in patterns:
        name, _, where = p.partition(":")
        for part in parts:
            x, _, z = middle(part[2])
            here = {"": True, "left": x > 0, "right": x < 0, "low": z < 25, "high": z > 35}[where]
            if part not in got and here and (part[0] == name or fnmatch.fnmatch(part[1], name)):
                got.append(part)
    return got


def threaded(a, b):
    return any(fnmatch.fnmatch(p, x) and fnmatch.fnmatch(q, y) for x, y in THREADS for p, q in ((a, b), (b, a)))


def near(a, b):
    return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))


def hits(moving, still, moves, limit):
    """{(moving part, part in the way): (mm3, mm from the final place)}, the worst of each pair along the way."""
    at, done, worst = (0, 0, 0), 0.0, {}
    places = [(at, 0.0)]
    for m in moves:
        length = max(abs(c) for c in m)
        n = max(1, round(length / (0.3 if length <= 5 else 1.0)))
        places += [(tuple(a + c * k / n for a, c in zip(at, m)), done + length * k / n) for k in range(1, n + 1)]
        at, done = tuple(a + c for a, c in zip(at, m)), done + length
    for place, way in places:
        for _, na, a in moving:
            here = shift(a, place)
            box = here.bounding_box()
            for _, nb, b in still:
                if near(box, b.bounding_box()) and not threaded(na, nb):
                    v = (here ^ b).volume()
                    if v > limit and v > worst.get((na, nb), (0, 0))[0]:
                        worst[na, nb] = (v, way)
    return worst


def driver(screw, way, radius, length=70):
    """A straight screwdriver on the screw's axis, standing on its head."""
    import manifold3d
    b = screw.bounding_box()
    x, f, z = middle(screw)
    axis = next(i for i in range(3) if way[i])
    end = {0: b[3] if way[0] > 0 else b[0], 1: -b[1] if way[1] > 0 else -b[4], 2: b[5] if way[2] > 0 else b[2]}[axis]
    bar = manifold3d.Manifold.cylinder(length, radius, radius, 32)
    if axis == 0:
        bar = bar.rotate((0, 90 * way[0], 0))
        return bar.translate((end + 0.05 * way[0], -f, z))
    if axis == 1:
        bar = bar.rotate((90 * way[1], 0, 0))                    # ahead is -y in Onshape
        return bar.translate((x, -(end + 0.05 * way[1]), z))
    bar = bar.rotate((0 if way[2] > 0 else 180, 0, 0))
    return bar.translate((x, -f, end + 0.05 * way[2]))


def main(*units):
    call = layout.session()
    els, v = model.elements(call), layout.evaluate()
    with ThreadPoolExecutor(4) as pool:
        got = dict(zip(model.STUDIOS, pool.map(lambda k: model.solids(call, els, k), model.STUDIOS)))
    keep = lambda parts: [p for p in parts if not any(fnmatch.fnmatch(p[1], s) for s in SOFT)]
    parts = {k: keep([(k, n, s) for n, s in got[k]]) for k in got}
    for side, s in (("left", 1), ("right", -1)):
        ring = lambda n: n.startswith("Focus ring")
        parts["head"] += [("ring" if ring(n) else f"{side} camera", n, m.translate((s * v["cam_x"], 0, v["cam_z"]))) for _, n, m in parts["camera"] if not n.startswith("Set screw")]
        parts["head"] += [(f"{side} pod", n, m.translate((s * v["ipd"] / 2, 0, 0))) for _, n, m in parts["pod"]]
    bad = 0
    for unit in units or ORDER:
        there, seen = [], set()
        print(unit)
        for title, names, moves, screws in ORDER[unit]:
            moving = pick(parts[unit], names)
            if names and not moving:
                sys.exit(f"{title}: no such part")
            later = title.startswith("Later")
            still = [p for p in there if p not in moving and not (later and p[1].startswith(("Screw", "Shoe")))]
            found = [f"{a} / {b}: {vol:.2f} mm3, {way:.1f} mm from its place" for (a, b), (vol, way) in hits(moving, still, moves, 0.05).items()]
            there += [p for p in moving if p not in there]
            seen |= {id(p) for p in moving}
            for name, way, radius in screws:
                for s in pick([p for p in parts[unit] if p[0] == unit], [name]):
                    bar = driver(s[2], way, radius)
                    for _, n, m in there:
                        if near(bar.bounding_box(), m.bounding_box()) and (vol := (bar ^ m).volume()) > 0.05:
                            found.append(f"screwdriver for {s[1]} at {[round(c, 1) for c in middle(s[2])]} / {n}: {vol:.2f} mm3")
                    there.append(s)
                    seen.add(id(s))
            print(f"  {'ok ' if not found else 'NO '} {title}")
            for f in found:
                print(f"        {f}")
            bad += len(found)
        left = [p[1] for p in parts[unit] if id(p) not in seen]
        if left:
            print(f"  not in the list: {', '.join(sorted(set(left)))}")
    print(f"{bad} things in the way")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
