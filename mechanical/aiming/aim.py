#!/usr/bin/env python3
"""A rifle with a red dot sight, as the goggle's right camera looks through it: docs/viewer/rifle.glb, and what that asks of rifle and shooter.

    python3 mechanical/aiming/aim.py             # write the file
    python3 mechanical/aiming/aim.py --check     # for each sight height: how the head is held, the room to the goggle, what the cameras see

The camera takes the eye's place behind the sight. It stands level with the eye and 84 mm ahead of it. So the check looks for the
way to hold the head that is nearest to upright, with the camera on the sight's axis, the cheek on the stock and the goggle clear of the
rifle; and for the bare eye behind the same rifle, to compare. Results and what to do with them: docs/aiming.md.

Needs numpy and manifold3d, as mechanical/helmet/helmet.py does. Not a drawing of any maker's rifle or sight: simple shapes in their outer sizes.
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/helmet"), str(ROOT / "mechanical/onshape")]
import helmet                                               # noqa: E402
import layout                                               # noqa: E402
import mount                                                # noqa: E402

OUT = ROOT / "docs/viewer/rifle.glb"
INCH = 25.4

# ---------------------------------------------------------------- numbers, mm. [V] maker or manual, [E] estimate
RAIL = 1.215 * INCH          # top of a flat-top AR-15's rail above the bore [V, ar15.build]
USUAL = 1.57                 # height of the sight's axis above the rail in a "lower third" mount, the usual one, inches [V]
MOUNTS = 2.91, 2.26, 1.93, USUAL       # heights that are sold, inches [V]
COMB, STOCK, TUBES = 18.5, 16.0, (12.0, 11.0, 7.5)     # the stock: its top above the bore, half its width, and the two round edges on top: across, above the bore, radius [E]
BUFFER, TOP = 14.6, 24.0     # radius of the buffer tube, and top of the receiver beside its rail, above the bore [E]
CHEEK = 8.0                  # the stock presses that far into the cheek [E]
BEHIND = 80.0                # the eye stands that far behind the receiver's rear end [E]
PLACE = 105.0                # rear end of the sight ahead of the receiver's rear end [E]: at the front of the receiver
PUPIL, INTO = 4.2, 6.5       # radius of the low-light lens's pupil, 8.45 mm f/1.0 (mechanical/optics/lens.py), and how far behind its front rim it lies [E, as in helmet.py]
HEAT = 4.6, 40.0             # the same for the thermal lens: 9.2 mm f/1.0, its front rim ahead of the core's rear face
# length, width and height of each sight, the clear opening (across, up; or its radius), where that begins and ends from the sight's rear end
SIGHTS = {
    "holographic": {"like": "EOTech EXPS3", "size": (97, 58, 74), "open": (30.5, 21.6), "from": 38, "to": 80},          # [V size and window, E where]
    "tube": {"like": "Aimpoint Micro T-2", "size": (68, 41, 36), "open": 9.0, "from": 4, "to": 64},                     # [V size and opening, E where]
}


def camera():
    """Middle of the right low-light lens's pupil, and of the thermal lens's, in the goggle's axes (x left, f ahead, z up from between the eyes)."""
    v = layout.evaluate()
    return np.array([-v["cam_x"], v["lens_front"] - INTO, v["cam_z"]]), np.array([0, v["boson_rear"] + HEAT[1], v["th_z"]])


# ---------------------------------------------------------------- shapes: x to the shooter's left, a ahead of the receiver's rear end, h above the bore
def rifle():
    """[(name, look, solid)] of a flat-top carbine with a handguard of 9.5 inches and a barrel of 14.5 inches."""
    m, C, box, side, flat, round_ = mount.solids()
    ahead = lambda x, h, r, a0, a1, n=48: m.Manifold.cylinder(a1 - a0, r, r, n).transform(((1, 0, 0, x), (0, 0, 1, a0), (0, 1, 0, h)))
    along = lambda points, a0, a1: m.Manifold.extrude(C(points), a1 - a0).transform(((1, 0, 0, 0), (0, 0, 1, a0), (0, 1, 0, 0)))    # an outline (x, h), from a0 to a1
    both = lambda half: half + [(-x, h) for x, h in half[::-1]]
    soft = lambda points, r: C(points).offset(-r, m.JoinType.Miter).offset(r, m.JoinType.Round, 2, 24).to_polygons()[0]             # its outer corners rounded
    all_ = lambda parts: m.Manifold.batch_boolean(parts, m.OpType.Add)

    def rail(a0, a1):
        top = along(both([(7.8, RAIL - 9.5), (7.8, RAIL - 7), (10.6, RAIL - 4.3), (10.6, RAIL - 2.8), (7.8, RAIL)]), a0, a1)
        return top - all_([box(-12, 12, a, a + 5.2, RAIL - 3, RAIL + 1) for a in np.arange(a0 + 5, a1 - 6, 10.0)])

    upper = side(soft([(0, -12), (0, 21), (4, TOP), (197, TOP), (197, -12)], 2), -14.5, 14.5) + rail(3, 197) + ahead(0, 0, 17.5, 180, 197)
    upper = upper - side(soft([(92, -8), (92, 8), (152, 8), (152, -8)], 2), -20, -13.2) + side([(82, 2), (89, 9), (89, -6)], -21, -13)
    upper = upper + round_(14, 3, 6.5, -22, -13)
    handle = box(-6, 6, -12, 3, 13.5, 20.5) + flat(soft([(-32, -10), (-32, -16), (32, -16), (32, -10), (20, -4), (-20, -4)], 2), 13.5, 20.5)
    lower = side(soft([(-10, -11), (-10, -20), (6, -37), (100, -36), (106, -62), (176, -62), (178, -12)], 3), -11.5, 11.5) + side(soft([(103, -40), (106, -63), (176, -63), (177, -40)], 2), -14.5, 14.5)
    lower = lower + ahead(0, 0, 18, -9, 1)
    guard = side(soft([(34, -34), (104, -34), (101, -61), (46, -64)], 5), -5, 5) - side(soft([(40, -38), (100, -38), (97, -57), (50, -60)], 5), -9, 9)
    trigger = side([(66, -34), (73, -34), (72, -46), (76, -56), (72, -57), (67, -46)], -3, 3)
    grip = m.Manifold.batch_hull([side(soft([(6, -36), (36, -36), (20, -112), (-12, -104)], 6), -9, 9), side(soft([(10, -40), (32, -40), (16, -106), (-7, -100)], 6), -14, 14)])
    magazine = side(soft([(112, -58), (170, -58), (176, -146), (119, -152)], 3), -11, 11)
    tube = ahead(0, 0, BUFFER, -190, 0)
    stock = side(soft([(-74, COMB), (-228, COMB), (-238, 10), (-238, -96), (-222, -98), (-150, -34), (-118, -24), (-74, -22)], 4), -STOCK, STOCK) + all_([ahead(s * TUBES[0], *TUBES[1:], -234, -78) for s in (1, -1)])
    stock = stock - side(soft([(-222, -20), (-222, -78), (-164, -26)], 5), -20, 20)
    pad = side(soft([(-238, 14), (-238, -96), (-246, -92), (-249, -40), (-246, 10)], 3), -16, 16)
    hollow = along([(-9, -24), (9, -24), (19, -13), (19, 11), (11, 21), (-11, 21), (-19, 11), (-19, -13)], 199, 441) - ahead(0, 0, 15, 190, 450)
    slots = [box(s * 19 - 3, s * 19 + 3, a, a + 32, -4, 3.5) for s in (1, -1) for a in np.arange(214, 420, 40)] + [box(-3.7, 3.7, a, a + 32, -30, -18) for a in np.arange(214, 420, 40)]
    handguard = hollow - all_(slots) + rail(200, 441)
    barrel = ahead(0, 0, 9.4, 190, 548) + ahead(0, 0, 11, 546, 590) - ahead(0, 0, 5.5, 540, 600) - all_([box(-14, 14, a, a + 3, -3, 14) for a in (558, 565, 572, 579)])
    return [("Receiver", "metal", upper + lower), ("Charging handle", "steel", handle), ("Trigger guard", "metal", guard), ("Trigger", "steel", trigger), ("Grip", "plastic", grip), ("Magazine", "plastic", magazine),
            ("Buffer tube", "metal", tube - side([(-300, -60), (-300, 60), (-74, 60), (-74, -60)], -40, 40)), ("Stock", "plastic", stock), ("Butt pad", "pad", pad), ("Handguard", "metal", handguard), ("Barrel", "steel", barrel)]


def sight(kind, height):
    """[(name, look, solid)] of a sight whose axis is that many mm above the rail, its rear end at a = PLACE."""
    m, C, box, side, flat, round_ = mount.solids()
    ahead = lambda x, h, r, a0, a1, n=64: m.Manifold.cylinder(a1 - a0, r, r, n).transform(((1, 0, 0, x), (0, 0, 1, a0), (0, 1, 0, h)))
    plate = lambda x, h, r, a0, a1: m.Manifold.extrude(m.CrossSection.square((2 * (x - r), 2 * (h - r)), True).offset(r, m.JoinType.Round, 2, 32), a1 - a0).transform(((1, 0, 0, 0), (0, 0, 1, a0), (0, 1, 0, RAIL + height)))
    axis, s = RAIL + height, SIGHTS[kind]
    claw = lambda a0, a1: side([(a0, RAIL - 7), (a0, RAIL + 5), (a1, RAIL + 5), (a1, RAIL - 7)], -14, 14) - side([(a0 - 1, RAIL - 8), (a0 - 1, RAIL), (a1 + 1, RAIL), (a1 + 1, RAIL - 8)], -10.9, 10.9)
    if kind == "holographic":
        across, up = s["open"]
        foot = axis - 1.74 * INCH                           # the sight's own height: 1.74 inches [V]
        body = flat([(-15, PLACE), (15, PLACE), (16, PLACE + 12), (16, PLACE + 97), (-16, PLACE + 97), (-16, PLACE + 12)], foot + 6, axis - up / 2 - 2.6)
        body = body + round_(PLACE + 87, foot + 15, 10, -24, 22) + side([(PLACE, foot + 6), (PLACE, axis - up / 2 - 3), (PLACE + 9, axis - up / 2 + 1), (PLACE + 34, axis - up / 2 + 1), (PLACE + 40, axis - up / 2 - 4), (PLACE + 40, foot + 6)], -14, 14)
        hood = plate(across / 2 + 4.6, up / 2 + 4.6, 4, PLACE + s["from"], PLACE + s["to"]) - plate(across / 2, up / 2, 3, PLACE, PLACE + 99)
        clamp = claw(PLACE + 14, PLACE + 84).translate((0, 0, foot - RAIL)) + side([(PLACE + 26, foot - 4), (PLACE + 26, foot + 3), (PLACE + 66, foot + 3), (PLACE + 74, foot - 4)], 13.5, 27)
        parts = [("Holographic sight", "sight", body + hood + clamp), *[("Sight window", "glass", plate(across / 2, up / 2, 3, a, a + 1.6)) for a in (PLACE + s["from"] + 2, PLACE + s["to"] - 4)]]
    else:
        foot, (length, width, high) = axis - 14.5, s["size"]
        tube = ahead(0, axis, 15.5, PLACE, PLACE + length) - ahead(0, axis, s["open"], PLACE - 1, PLACE + length + 1) + box(-11, 11, PLACE + 16, PLACE + 52, foot - 1, axis - 10)
        cap = round_(PLACE + 34, axis, 11.5, -(width - 15.5), -12) + m.Manifold.cylinder(6, 7.5, 7.5, 40).translate((0, PLACE + 34, axis + high - 14.5 - 7))
        parts = [("Red dot sight", "sight", tube + (cap - ahead(0, axis, s["open"], PLACE - 1, PLACE + length + 1))), *[("Sight lens", "glass", ahead(0, axis, s["open"], a, a + 1.6)) for a in (PLACE + s["from"], PLACE + s["to"] - 1.6)]]
    if foot - RAIL > 6:                                     # a riser under it, up to the height wanted
        n = 16 if kind == "holographic" else 11
        a0, a1 = (PLACE + 16, PLACE + 82) if kind == "holographic" else (PLACE + 12, PLACE + 56)
        riser = side([(a0, RAIL), (a0, foot), (a1, foot), (a1, RAIL)], -n * 0.8, n * 0.8) - side([(a0 + 10, RAIL + 5), (a0 + 14, foot - 6), (a1 - 14, foot - 6), (a1 - 10, RAIL + 5)], -30, 30)
        if kind == "holographic":                           # a piece of rail for the sight's clamp
            riser = riser + box(-10.6, 10.6, a0, a1, foot - 5, foot) - claw(a0, a1).translate((0, 0, foot - RAIL))
        parts.append(("Riser", "metal", riser + claw(a0 + 4, a1 - 4)))
    return parts


LOOK = {"metal": ((0.56, 0.57, 0.59, 1), 0.2, 0.55), "steel": ((0.44, 0.45, 0.47, 1), 0.3, 0.5), "plastic": ((0.50, 0.50, 0.48, 1), 0.0, 0.75), "pad": ((0.33, 0.33, 0.33, 1), 0.0, 0.9),
        "sight": ((0.36, 0.38, 0.41, 1), 0.2, 0.5), "glass": ((0.55, 0.72, 0.78, 0.25), 0.0, 0.1)}


# ---------------------------------------------------------------- how the head is held behind the rifle
def held(nod, roll, yaw):
    """From the goggle's axes to the rifle's, for a head tipped forward by nod degrees, leaned to the right by roll and turned to the right by yaw."""
    (n, r, y) = np.radians((nod, roll, yaw))
    (cn, cr, cy), (sn, sr, sy) = np.cos((n, r, y)), np.sin((n, r, y))
    return np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ [[cr, 0, -sr], [0, 1, 0], [sr, 0, cr]] @ [[1, 0, 0], [0, cn, sn], [0, -sn, cn]]


def placed(looks, height, way):
    """The turn and the shift that bring the rifle's axes (x, a, h) to the goggle's (x, f, z), when what looks through the sight stands at looks there.
    height: of the sight's axis above the rail, mm. way: nod, roll and yaw."""
    turn = held(*way)
    eye = turn @ (np.array([looks[0], 0, 0]) - looks)               # the eye on that side, from what looks through the sight, in the rifle's axes
    return turn.T, looks - turn.T @ [0, -BEHIND - eye[1], RAIL + height]


def pressed(points, turn, shift):
    """How deep the rifle's rear half stands in the head, mm."""
    p = (points - shift) @ turn
    x, a, h = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    body = np.where(h > -22, np.minimum(COMB - h, STOCK - x), -1)
    stock = np.maximum(body, TUBES[2] - np.hypot(x - TUBES[0], h - TUBES[1]))
    return max(0.0, np.where((a > -235) & (a < -74), stock, 0).max(), np.where((a >= -74) & (a < 0), BUFFER - np.hypot(x, h), 0).max(), np.where((a >= 0) & (a < 197), np.minimum(TOP - h, 14.5 - x), 0).max())


def easiest(looks, height, head, fits=lambda turn, shift: True):
    """The way to hold the head that is nearest to upright: (nod, roll, yaw), 5 degrees apart; None if there is none."""
    ways = [(n, r, y) for n in range(0, 26, 5) for r in range(0, 21, 5) for y in range(0, 26, 5)]
    for way in sorted(ways, key=lambda w: (np.hypot(np.hypot(*w[:2]), w[2]), w[0])):
        turn, shift = placed(looks, height, way)
        if pressed(head, turn, shift) <= CHEEK and fits(turn, shift):
            return way


def moved(body, turn, shift):
    return body.transform(np.c_[turn, shift])


def worn():
    """The goggle's parts, the helmet's with its mount, and the head's corners, in the goggle's axes."""
    _, hers = helmet.read_glb(helmet.OUT)
    _, goggle = helmet.read_glb(helmet.GOGGLE)
    head = np.asarray(next(b for _, n, b in hers if n == "Head").to_mesh().vert_properties, float)[:, :3]
    return [(n, b) for _, n, b in goggle if not n.startswith("Battery cable")], [(n, b) for u, n, b in hers if u in ("mount", "arm", "helmet")], head


def least(some, others, reach=80.0):
    """The smallest distance between two groups: (mm, part, part)."""
    best = (reach, "", "")
    for a, p in some:
        for b, q in others:
            d = p.min_gap(q, best[0])
            if d < best[0]:
                best = (d, a, b)
    return best


def through(inches, goggle, head, gun):
    """How the head is held behind a sight of that height with the goggle on."""
    low = [q for q in goggle if q[0].startswith(("Pod", "Eyecup", "Lens cell", "Bottom", "USB", "Battery"))]
    return easiest(camera()[0], inches * INCH, head, lambda turn, shift: least(low, [(n, moved(b, turn, shift)) for n, _, b in gun], 6)[0] > 5)


def write():
    import export
    glb, height, gun = export.Glb(), MOUNTS[0] * INCH, rifle()
    goggle, _, head = worn()
    turn, shift = placed(camera()[0], height, (0, 0, 0))
    glb.doc["scenes"][0]["extras"] = {"camera": camera()[0].round(2).tolist(), "held": through(MOUNTS[0], goggle, head, gun), "sight": (turn @ [0, PLACE, RAIL + height] + shift).round(2).tolist(),
                                      **{k: SIGHTS["holographic"][k] for k in ("open", "from", "to")}, "pupil": PUPIL, "height": MOUNTS[0]}
    for unit, title, parts in (("rifle", "Rifle", gun), ("sight", "Sight", sight("holographic", height))):
        root = glb.node(title, extras={"unit": unit, "name": title})
        for name, look, body in parts:
            p, t = helmet.solid(moved(body, turn, shift))
            q, n, k = helmet.normals(np.c_[p[:, 0], -p[:, 1], p[:, 2]], t[:, ::-1])
            glb.node(name, root, glb.mesh(name, [(q, n, k, glb.material(*LOOK[look]), None)]), {"name": name, "from": "A simple shape in the usual outer sizes, not a maker's drawing"})
    glb.save(OUT)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1e3:.0f} kB; the head is held {glb.doc['scenes'][0]['extras']['held']}")


# ---------------------------------------------------------------- checks
def light(kind, at, radius, ways):
    """The share of a lens's light that comes through the sight's opening, for directions (across, up) as tangents. at: the lens from the opening's
    axis: (across, behind the sight's rear end, up)."""
    s = SIGHTS[kind]
    r, a = np.sqrt((np.arange(400) + 0.5) / 400) * radius, np.arange(400) * 2.399963
    spot = np.stack([at[0] + r * np.cos(a), at[2] + r * np.sin(a)], 1)
    good = np.ones((len(ways), 400), bool)
    for far in (s["from"], s["to"]):
        p = spot[None] + np.asarray(ways)[:, None] * (at[1] + far)
        good &= (np.hypot(*np.moveaxis(p, -1, 0)) < s["open"]) if np.isscalar(s["open"]) else (np.abs(p[..., 0]) < s["open"][0] / 2) & (np.abs(p[..., 1]) < s["open"][1] / 2)
    return good.mean(1)


def check():
    (cam, core), gun, bad = camera(), rifle(), 0
    goggle, hat, head = worn()
    say = lambda way: "tipped forward {}, leaned to the rifle {}, turned to it {} degrees".format(*way) if way else "no way to hold it"
    print(f"the low-light camera's pupil: {cam[2]:.0f} mm above the eye and {cam[1]:.0f} mm ahead of it")
    bare = np.array([-32.0, 0, 0])
    print(f"the bare eye behind a sight {USUAL} in above the rail: head {say(easiest(bare, USUAL * INCH, head))}")
    for inches in MOUNTS:
        way = through(inches, goggle, head, gun)
        print(f"with the goggle, a sight {inches} in above the rail: head {say(way)}")
        if not way:
            continue
        turn, shift = placed(cam, inches * INCH, way)
        ahead = turn @ [0, 1, 0]
        up, left = np.degrees(np.arctan2(ahead[2], ahead[1])), np.degrees(np.arctan2(ahead[0], ahead[1]))
        eye = turn.T @ (np.array([cam[0], 0, 0]) - shift)
        print(f"      the dot stands {up:.0f} degrees above and {left:.0f} left of the picture's middle (its edges: 22.7 and 36); the eye is {eye[2] - RAIL:.0f} mm above the rail; the stock presses {pressed(head, turn, shift):.0f} mm into the cheek")
        rest = [(n, moved(b, turn, shift)) for n, _, b in gun]
        for kind, s in SIGHTS.items():
            seen = [(n, moved(b, turn, shift)) for n, _, b in sight(kind, inches * INCH)]
            a, b = least(goggle + hat, seen), least(goggle + hat, rest)
            good = a[0] > 30 and b[0] > 5
            bad += not good
            print(f"  {'ok ' if good else 'NO '} {kind} sight, {s['like']}: {a[0]:.0f} mm to the goggle ({a[1]}); rifle to goggle {b[0]:.0f} mm ({b[1]} to {b[2]})")
    back = np.array([0, PLACE + BEHIND - cam[1], 0])
    print(f"what comes through the sight, its rear end {back[1]:.0f} mm ahead of the pupil")
    for kind, s in SIGHTS.items():
        fan = np.radians(np.arange(-12, 12.01, 0.1))
        got = [light(kind, back, PUPIL, np.stack([np.tan(fan), 0 * fan], 1)), light(kind, back, PUPIL, np.stack([0 * fan, np.tan(fan)], 1))]
        wide = [np.degrees((fan[g > k]).max() - (fan[g > k]).min()) if (g > k).any() else 0 for g in got for k in (0.98, 0.5)]
        rim, half = (3.0, 15.5) if kind == "tube" else (4.6, 20.0)
        print(f"      {kind}: {wide[0]:.1f} x {wide[2]:.1f} degrees in full light, {wide[1]:.1f} x {wide[3]:.1f} to half light, {np.tan(np.radians(wide[1])) * 100:.0f} m across at 100 m")
        print(f"        its rim of {rim:.0f} mm is {np.degrees(rim / (back[1] + s['from'])):.1f} degrees wide and blurred over {np.degrees(2 * PUPIL / (back[1] + s['from'])):.1f}: at most {100 * min(1, rim / (2 * PUPIL)):.0f} % dark")
        # the thermal core stands beside the camera and looks past the sight: how much of its lens the sight hides from what lies behind the dot
        room = abs(cam[0] - core[0]) - half
        t = np.clip(room / HEAT[0], -1, 1)
        hidden = (np.arccos(t) - t * np.sqrt(1 - t * t)) / np.pi
        print(f"        the thermal lens looks past it, {room:.0f} mm beside its body: {100 * hidden:.0f} % of its light is lost on what lies behind the dot")
        bad += hidden > 0.2
    print(f"heat and low light stand {abs(cam[0] - core[0]):.0f} mm apart: " + ", ".join(f"{abs(cam[0] - core[0]) / d:.1f} mrad at {d} m" for d in (10, 25, 50, 100)) + "; a thermal pixel is 1.3 mrad")
    print(f"{bad} things don't fit")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(1 if check() else 0)
    if sys.argv[1:]:
        sys.exit(__doc__)
    write()
