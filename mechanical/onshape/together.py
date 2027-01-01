#!/usr/bin/env python3
"""Can the goggle be put together, and opened again? Takes it apart step by step and reports every part that is in the way.

    python3 mechanical/onshape/together.py             # camera modules, pods, pods on their carrier, head unit and battery pack
    python3 mechanical/onshape/together.py pod pack    # some of them

The order of building is in docs/viewer/build-order.json, which the exploded views and the animations show too. For each step the
parts that go in together are moved back out along the given way, past the parts that are already there at that point, and
nothing may touch but two threads that turn into each other. A straight screwdriver must reach every screw. Cables, flexes, seals
and pads bend, so they are left out.
At the end the head unit is opened again, as for new bags of drying agent or for the thermal core. The boots of the pods' cables are
glued on at both ends (D-145), so the pods don't come off: with their carrier they fold down about the boots, like a book. That is
drawn too, as docs/assets/img/opened.svg.
Needs Onshape access, manifold3d and numpy.
"""
import fnmatch
import json
import math
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import calls
import layout
import model
import section

THREADS = {frozenset(pair): place[-2:] for pair, place in model.THREADS.items()}         # drawn overlapping: the smaller and the larger radius round the moving part's axis
WAYS = {"back": (0, -1, 0), "ahead": (0, 1, 0), "up": (0, 0, 1), "down": (0, 0, -1), "left": (1, 0, 0), "right": (-1, 0, 0)}      # x to the wearer's left, ahead of the eyes, up
CARRIER = ("Pod carrier", "Dowel pin 2", "Eye-spacing pin")            # with the two pods on it, one unit on top of the housing
STEPS = json.loads((pathlib.Path(__file__).resolve().parents[2] / "docs/viewer/build-order.json").read_text(encoding="utf-8"))["units"]
FRAMES = "Pod cable frame"                                             # the boots' frames, which go on with the boots, but are of metal
SOFT = sorted({p.partition(":")[0] for steps in STEPS.values() for s in steps for p in s.get("soft", []) if not p.startswith(FRAMES)})
# How the pods fold down: degrees, and how far the boots' ends on them go ahead and up. First straight up, until the carrier's dowels are out of their holes, and from
# 35 degrees on as the boots lead them, each bent to an arc of its own length. Then how a cover and its pod come apart, its lower end first, because the upper one is under
# the carrier's arms: degrees, ahead and up at its upper edge
FOLD = ((0, 0, 0), (0, 0, 3.1), (5, 0, 2.6), (10, 0, 2), (25, 0, 1), (35, 1, -5.5), (45, 1.6, -6.7), (55, 2.3, -7.6), (70, 3.7, -8.8), (90, 5.7, -9.9), (105, 7, -10.3))
COVER = ((0, 0, 0), (0, 1.25, 0), (-2, 1.25, 0), (-3, 1.25, -0.25), (-23, 6, -5.25))
TUBE, FLANGE, STIFF = (1.7, 2.8), 4.2, 2.1                             # mm: a boot's flat walls and its rim, from its middle, and how far its ends stay straight, under their frames
# what the picture of that names: text, the point it means, where the text goes: (ahead of the eyes, up)
NOTES = (("The pods folded down about their boots, by 105 degrees",
          (("housing with the cameras", (56, 13.5), (26, 18)), ("rear cover", (53.3, 3), (33, 4)), ("cable boot, glued at both ends", (55.2, -20), (20, -9)), ("pod cover, its screws look up", (30, -35.5), (14, -20)),
           ("pod carrier", (21, -30), (3, -48)), ("pod with its eyepiece", (64, -52), (82, -43)))),
         ("The carrier with both pods drawn off the covers",
          (("the cover stays on its boot", (42, -35), (20, -14)), ("drying bag", (33, -38.5), (9, -26)), ("40 mm of cable, just enough", (51.2, -39.7), (79, -37)), ("board D", (47, -51.5), (72, -49)))))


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


def steps_between(stops, most):
    """All places on the way from stop to stop, no two further apart than most in any number."""
    yield stops[0]
    for a, b in zip(stops, stops[1:]):
        n = max(1, *(round(abs(q - p) / m + 0.5) for p, q, m in zip(a, b, most)))
        yield from (tuple(p + (q - p) * k / n for p, q in zip(a, b)) for k in range(1, n + 1))


def turned(solid, about, degrees, move):
    """What looked ahead turns up by that many degrees, about a line across the goggle at about = (ahead, up), then moves = (ahead, up)."""
    return solid.translate((0, about[0], -about[1])).rotate((-degrees, 0, 0)).translate((0, -about[0] - move[0], about[1] + move[1]))


def drawn(still, pods, off, boot, wall, plug, x):
    """docs/assets/img/opened.svg: a pod and its boot cut through at x, folded down, and with its cover off. pods, off: [(name, solid)] as they lie then; wall: the boot's end on the
    housing; plug: where the cable ends on the pod that is off."""
    size, letters, (f0, f1), (z0, z1) = 8, 23, (-8, 98), (-82, 23)
    wide, high, svg = (f1 - f0) * size, (z1 - z0) * size + 40, []
    a, ahead, up = math.radians(FOLD[-1][0]), *FOLD[-1][1:]
    end = boot[0] + ahead + STIFF * math.cos(a), boot[1] + up + STIFF * math.sin(a)      # the tube leaves the pod there, and the housing at the other end
    far = wall[0] - STIFF, wall[1]
    tube, all_along = lambda aside, t: bent(end, far, a, aside, t), (-1, *(k / 24 for k in range(25)), 2)
    for n, (lying, (title, notes)) in enumerate(zip((pods, off), NOTES)):
        px = lambda f, z: (n * (wide + 20) + (f - f0) * size, 40 + (z1 - z) * size)
        line = lambda loop: "M" + "L".join("%.1f %.1f" % px(*p) for p in loop)
        svg.append(f'<text x="{px(f0, 0)[0] + 4:g}" y="28" font-size="{letters + 3}" font-weight="600">{title}</text>')
        for sign in (1, -1):                                                # the boot: two flat walls, each bent from one end to the other, and two rims
            outer, inner = ([tube(sign * q, t) for t in all_along] for q in TUBE)
            rims = [[tube(sign * q, t) for q, t in ((TUBE[0], out), (FLANGE, out), (FLANGE, under), (TUBE[0], under))] for out, under in ((-1, -0.7), (2, 1.7))]
            svg += [f'<path d="{line(loop)}Z" fill="{section.RUBBER}"/>' for loop in (outer + inner[::-1], *rims)]
        cable = [tube(0, t) for t in all_along]
        svg.append(f'<path d="{line([plug, *cable] if n else cable)}" fill="none" stroke="{section.FLEX}" stroke-width="5" stroke-linejoin="round"/>')
        for name, loops in section.cut([(p[1], p[2]) for p in still] + lying, x):
            d = "".join(line(loop) + "Z" for loop in loops)
            svg.append(f'<path d="{d}" fill="{section.colour(name)}" fill-rule="evenodd" stroke="#333" stroke-width="0.7"><title>{name}</title></path>')
        for text, at, to in notes:
            (x1, y1), (x2, y2), half = px(*at), px(*to), 0.23 * letters * len(text) + 7                # the line ends at the word's nearer end, or above or below it
            x3, y3 = (x2 + math.copysign(half, x1 - x2), y2 - 0.3 * letters) if abs(x1 - x2) > half else (x2, y2 + (7 if y1 > y2 else -letters))
            svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x3:.0f}" y2="{y3:.0f}" stroke="#222" stroke-width="1.2"/><circle cx="{x1:.0f}" cy="{y1:.0f}" r="3.2" fill="#222"/>'
                       f'<text x="{x2:.0f}" y="{y2:.0f}" text-anchor="middle">{text}</text>')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * wide + 20} {high}" font-family="sans-serif" font-size="{letters}">', f'<rect width="{2 * wide + 20}" height="{high}" fill="#fff"/>'] + svg
    (pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img/opened.svg").write_text("\n".join(svg + ["</svg>"]) + "\n", encoding="utf-8")


def bent(start, end, a, aside, t):
    """A tube that leaves start at a right angle to the pod's cover, turned up by a, and runs into the housing at end. Where is its wall, that far aside from its middle, at t from 0 to 1?
    Straight on beyond that, by STIFF up to -1 and 2."""
    beyond, t = min(t, 0) + max(t - 1, 0), min(max(t, 0), 1)
    out = math.hypot(end[0] - start[0], end[1] - start[1]) * 1.1
    way, h = ((math.cos(a), math.sin(a)), (1, 0)), (2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, 3 * t ** 2 - 2 * t ** 3, t ** 3 - t ** 2)
    g = (6 * t ** 2 - 6 * t, 3 * t ** 2 - 4 * t + 1, 6 * t - 6 * t ** 2, 3 * t ** 2 - 2 * t)
    (f, z), (df, dz) = ([k[0] * start[i] + k[1] * out * way[0][i] + k[2] * end[i] + k[3] * out * way[1][i] for i in (0, 1)] for k in (h, g))
    long = math.hypot(df, dz)
    return f + (STIFF * beyond * df - aside * dz) / long, z + (STIFF * beyond * dz + aside * df) / long


def opened(parts, v):
    """Folds the pods down, draws them off their covers, which stay on the boots, and takes rear cover and thermal core out behind them. What is in the way?"""
    import manifold3d
    add = lambda some: manifold3d.Manifold.batch_boolean([p[2] for p in some], manifold3d.OpType.Add)
    boot = (v["pod_front"], -18.6)                                          # the boots' ends on the pods: PODWAY in goggle.fs
    pods = [p for p in parts if p[0] in ("carrier", "left pod", "right pod")]
    gone = ("Screw M2.5 x 8", "Screw M3 x 8", "Battery plug")
    still = [p for p in parts if p not in pods and not p[1].startswith(gone)]
    cover = [p for p in pods if p[1].startswith(("Pod cover", FRAMES))]
    bodies = [p for p in pods if p not in cover and "pod cover" not in p[1] and not p[1].startswith("Drying bag")]
    found = []

    def look(what, moving, others, limit=0.1):
        for _, name, solid in others:
            if near(moving.bounding_box(), solid.bounding_box()) and (vol := (moving ^ solid).volume()) > limit:
                found.append((what, name, vol))
    whole, far = add(pods), 0
    other = [p for p in parts if p[1] == "Pod cable frame" and p not in pods]
    end = middle(other[0][2])[1] + 1.1, middle(other[0][2])[2]                # and on the housing
    for a, ahead, up in steps_between(FOLD, (2, 0.3, 0.3)):
        look(f"pods folded down by {a:.0f} degrees", turned(whole, boot, a, (ahead, up)), still)
        far = max(far, ((end[0] - boot[0] - ahead) ** 2 + (end[1] - boot[1] - up) ** 2) ** 0.5)
    down = lambda s: turned(s, boot, FOLD[-1][0], FOLD[-1][1:])
    for p in pods:
        if p[1].endswith("pod cover"):
            look("screwdriver for a pod cover", down(driver(p[2], WAYS["ahead"], 2.0)), still)
    edge = (v["pod_front"] - 1.2, 15.6)                                     # the cover's upper edge, where it lies on the pod
    off, rest = add(cover), add(bodies)
    for a, ahead, up in steps_between(COVER, (1, 0.25, 0.25)):
        look(f"pod cover turned by {-a:.0f} degrees", turned(off, edge, -a, (ahead, up)), [("", "Pod, or its carrier", rest)])
        look(f"pods drawn off their covers by {-a:.0f} degrees", down(turned(rest, (edge[0] + ahead, edge[1] + up), a, (-ahead, -up))), still)
    back = lambda s: down(turned(s, (edge[0] + COVER[-1][1], edge[1] + COVER[-1][2]), COVER[-1][0], (-COVER[-1][1], -COVER[-1][2])))
    lid = [p for p in pods if p in cover or p[1].startswith("Drying bag")]
    plug = next(middle(back(p[2]))[1:] for p in bodies if p[0] == "left pod" and p[1].startswith("Pod cable connector"))
    drawn(still, [(p[1], down(p[2])) for p in pods], [(p[1], down(p[2])) for p in lid] + [(p[1], back(p[2])) for p in bodies], boot, end, plug, v["ipd"] / 2 + 0.01)
    low = [("", "Pods, folded down", down(whole))]
    for p in still:
        if p[1].startswith("Pod cable frame screw"):
            look("screwdriver for a boot's frame on the housing", driver(p[2], WAYS["back"], 1.5), low)
    for name in ("Rear cover", "Thermal core Boson"):
        for p in still:
            if p[1].startswith(name):
                for d in range(0, 64, 3):
                    look(f"{name.lower()} drawn out", shift(p[2], (0, -d, 0)), low)
    worst = {}
    for what, name, vol in found:
        key = (what.partition(" by ")[0], name)
        worst[key] = max(worst.get(key, (0, "")), (vol, what))
    print(f"  {'ok ' if not worst else 'NO '} Opened again: pods folded down about their boots, covers off, thermal core out. The boots' ends get {far:.1f} mm apart at most, "
          f"{((end[0] - boot[0]) ** 2 + (end[1] - boot[1]) ** 2) ** 0.5:.1f} as they stand")
    for (_, name), (vol, what) in worst.items():
        print(f"        {what} / {name}: {vol:.2f} mm3")
    return len(worst)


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
    on_pod = lambda n, m: n.startswith(FRAMES) and middle(m)[1] < v["rear"]                # two of the four frames sit on the pods, and go where they go
    parts["head"] = [("carrier" if n.startswith(CARRIER) else ("left pod" if middle(m)[0] > 0 else "right pod") if on_pod(n, m) else u, n, m) for u, n, m in parts["head"]]
    parts["carrier"] = [p for p in parts["head"] if p[0] in ("carrier", "left pod", "right pod") and not p[1].startswith(FRAMES)]
    bad = 0
    for unit in units or STEPS:
        there, seen = [], set()
        print(unit)
        for step in STEPS[unit]:
            title, names = step["do"], step["parts"]
            moves = step.get("out", [])
            moving = pick(parts[unit], names)
            if names and not moving:
                sys.exit(f"{title}: no such part")
            later = step.get("later", False)
            still = [p for p in there if p not in moving and not (later and p[1].startswith(("Screw", "Shoe", "Sealing")))]
            found = [f"{a} / {b}: {vol:.2f} mm3, {way:.1f} mm from its place" for (a, b), (vol, way) in hits(moving, still, onward(moving, still, moves), 0.05).items()]
            moving += [p for p in pick(parts[unit], step.get("soft", [])) if p[0] == unit]                   # hard parts that go on with soft ones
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
        if unit == "head":
            bad += opened(parts["head"], v)
    print(f"{bad} things in the way")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
