#!/usr/bin/env python3
"""Can the goggle be put together? Takes it apart step by step and reports every part that is in the way.

    python3 mechanical/onshape/together.py             # camera modules, pods, pods on their carrier, head unit and battery pack
    python3 mechanical/onshape/together.py pod pack    # some of them

The order of building is in docs/viewer/build-order.json, which the exploded views and the animations show too. For each step the
parts that go in together are moved back out along the given way, past the parts that are already there at that point, and
nothing may touch but two threads that turn into each other. A straight screwdriver must reach every screw. Cables, flexes, seals
and pads bend, so they are left out.
Needs Onshape access, manifold3d and numpy.
"""
import fnmatch
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import calls
import layout
import model

THREADS = {frozenset(("Lens cell", "Pod body")): (18.1, 18.45)}        # drawn overlapping: the smaller and the larger radius round the moving part's axis
OTHER_WAYS = {("head", "Cap of the socket's chamber"): [[0, 8.1, 0], [0, 0, -16]]}      # the film shows it going straight on, but the front edge of the bridge's plate is in that way until the model's next version (D-123)
WAYS = {"back": (0, -1, 0), "ahead": (0, 1, 0), "up": (0, 0, 1), "down": (0, 0, -1), "left": (1, 0, 0), "right": (-1, 0, 0)}      # x to the wearer's left, ahead of the eyes, up
CARRIER = ("Pod carrier", "Dowel pin 2", "Eye-spacing pin")            # with the two pods on it, one unit on top of the housing
STEPS = json.loads((pathlib.Path(__file__).resolve().parents[2] / "docs/viewer/build-order.json").read_text(encoding="utf-8"))["units"]
SOFT = sorted({p.partition(":")[0] for steps in STEPS.values() for s in steps for p in s.get("soft", [])})


def shift(solid, move):
    return solid.translate((move[0], -move[1], move[2]))


def box(solid):
    """From where to where it reaches: x, ahead, up."""
    b = solid.bounding_box()
    return (b[0], -b[4], b[2]), (b[3], -b[1], b[5])


def middle(solid):
    return tuple((a + b) / 2 for a, b in zip(*box(solid)))


def pick(parts, patterns):
    """Parts by name; ":left", ":right", ":low" and ":high" choose between twins, "left pod", "carrier" and the like take a whole unit."""
    got = []
    for p in patterns:
        name, _, where = p.partition(":")
        for part in parts:
            x, _, z = middle(part[2])
            here = {"": True, "left": x > 0, "right": x < 0, "low": z < -14, "high": z > -14}[where]
            if part not in got and here and (part[0] == name or fnmatch.fnmatch(part[1], name)):
                got.append(part)
    return got


def thread(part, move, small, large):
    """A sleeve round the axis of a part that is screwed in along that move: its thread may meet the other's there."""
    import manifold3d
    long_ = max(range(3), key=lambda i: abs(move[i]))
    tube = manifold3d.Manifold.cylinder(200, large + 0.02, large + 0.02, 360, True) - manifold3d.Manifold.cylinder(200, small - 0.05, small - 0.05, 360, True)
    x, f, z = middle(part)
    return tube.rotate(((0, 90, 0), (90, 0, 0), (0, 0, 0))[long_]).translate((x, -f, z))


def near(a, b):
    return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))


def onward(moving, still, moves):
    """The moves, and on along the last one until the part has left all others behind: the film stops sooner."""
    if not moves or not still:
        return moves
    k = max(range(3), key=lambda i: abs(moves[-1][i]))
    way, gone = (1 if moves[-1][k] > 0 else -1), sum(m[k] for m in moves)
    ahead = max(way * box(p[2])[way > 0][k] for p in still)                              # as far as the others reach that way
    behind = min(way * (box(p[2])[way < 0][k] + gone) for p in moving)                   # and what of the part comes last
    return moves + [[c * (ahead - behind) / abs(moves[-1][k]) for c in moves[-1]]] if ahead > behind else moves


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
                if near(box, b.bounding_box()):
                    both = here ^ b
                    if both.volume() > limit and frozenset((na, nb)) in THREADS:
                        both -= thread(here, moves[0], *THREADS[frozenset((na, nb))])
                    v = both.volume()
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
    call = calls.session()
    els, v = model.elements(call), layout.evaluate()
    with ThreadPoolExecutor(4) as pool:
        got = dict(zip(model.STUDIOS, pool.map(lambda k: model.solids(call, els, k), model.STUDIOS)))
    keep = lambda parts: [p for p in parts if not any(fnmatch.fnmatch(p[1], s) for s in SOFT)]
    parts = {k: keep([(k, n, s) for n, s in got[k]]) for k in got}
    for side, s in (("left", 1), ("right", -1)):
        front = lambda n: n.startswith(("Camera nut", "Camera window"))                      # these go on once the module is in the housing
        parts["head"] += [("front" if front(n) else f"{side} camera", n, m.translate((s * v["cam_x"], 0, v["cam_z"]))) for _, n, m in parts["camera"]]
        parts["head"] += [(f"{side} pod", n, m.translate((s * v["ipd"] / 2, 0, 0))) for _, n, m in parts["pod"]]
    parts["head"] = [("carrier" if n.startswith(CARRIER) else u, n, m) for u, n, m in parts["head"]]
    parts["carrier"] = [p for p in parts["head"] if p[0] in ("carrier", "left pod", "right pod")]
    bad = 0
    for unit in units or STEPS:
        there, seen = [], set()
        print(unit)
        for step in STEPS[unit]:
            title, names = step["do"], step["parts"]
            moves = OTHER_WAYS.get((unit, title), step.get("out", []))
            moving = pick(parts[unit], names)
            if names and not moving:
                sys.exit(f"{title}: no such part")
            later = step.get("later", False)
            still = [p for p in there if p not in moving and not (later and p[1].startswith(("Screw", "Shoe", "Sealing", "Pod cable frame")))]
            found = [f"{a} / {b}: {vol:.2f} mm3, {way:.1f} mm from its place" for (a, b), (vol, way) in hits(moving, still, onward(moving, still, moves), 0.05).items()]
            there += [p for p in moving if p not in there]
            seen |= {id(p) for p in moving}
            for name, way, radius in step.get("screws", []):
                for s in pick([p for p in parts[unit] if p[0] == unit], [name]):
                    bar = driver(s[2], WAYS[way], radius)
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
