#!/usr/bin/env python3
"""What holds the first camera and its lens for the trial at night: the STL files in mechanical/camera-stand/stl/, to print.

    python3 mechanical/camera-stand/stand.py             # write the files, their numbers and docs/viewer/camera-stand.glb
    python3 mechanical/camera-stand/stand.py --check     # closed, printable, and does everything fit that goes in, on or round them?

A ring brings the lens's M16 thread into any camera with a CS mount, and clamps the camera to a stand on its way. The stand goes on a table or
a tripod and carries the Raspberry Pi. A cap makes it dark for the picture without light.
How it is used: docs/bench.md, "The lens on the camera". Slicing: mechanical/try-on/bambu.py camera-stand.

Needs numpy and manifold3d, as mechanical/helmet/helmet.py does.
"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/try-on")]
import tryon                                                # noqa: E402

STL, FACTS, SCENE, PAGE = HERE / "stl", HERE / "pieces.json", ROOT / "docs/viewer/camera-stand.glb", ROOT / "docs/bench.md"

# Axes: x to the camera's left, y up, z ahead. The lens's axis is z, and z = 0 is the front face of the camera's mount.
# ---------------------------------------------------------------- numbers, mm. [V] from a maker or a standard, [M] measured on a maker's drawing or photograph, [E] estimate
FLANGE = 12.526                             # from there back to the sensor [V, CS mount]
CS = 12.7, 25.4 / 32                        # radius and pitch of its thread, 1"-32 UN [V]
CS_HOLE = 24.74 / 2                         # the widest hole that a thread of class 2B may leave [V, ASME B1.1]
TRIPOD = 3.175, 25.4 / 20                   # 1/4"-20 UNC [V, ISO 1222]
M16 = 16.0 / 2                              # the lens's thread, 0.5 mm pitch [V]
# the lens, (radius, how far ahead of the sensor), both kinds alike: rear end, thread, cone, head [V: rear, front, 16 and 20; the rest M, 0.2 mm]
LENS = (7.5, 3.84), (7.5, 5.3), (8.0, 5.3), (8.0, 16.1), (10.0, 19.0), (10.0, 29.95)
VIEW = 72.0, 50.2                           # degrees that the wider of the two lenses shows
BOARD = 38.0                                # InnoMaker's board; Kurokesu's is 26 [V]
CASE = 67.0, 42.0, 101.0                    # the Raspberry Pi's case in the starter kit: across, high, long [V]
PI = 49.0, 58.0, 23.5                       # the bare board's holes: across, along, and from its USB end to the first pair [V]
STRAP = 20.0                                # a usual hook-and-loop strap

BORES = 15.70, 15.85, 16.00                 # the lens cuts its thread into one of these. Printed holes come out *0.1 to 0.2 mm* narrower [E]
PLAY = 0.15                                 # a printed thread is that much smaller, or larger where it takes a screw [E]
REACH = 3.6                                 # how far the ring goes into the camera's mount: a CS mount has room for 4 [E]
PLATE = 3.0                                 # what the ring clamps of the stand
RIM = 18.0, 5.0                             # the ring's rim: radius, thickness
ROOM = 10.9                                 # round the lens's head, which has 10
AXIS = 40.0                                 # above the stand's plate
FLOOR, SIDE, FRONT, BACK = 3.2, 42.0, 20.0, -146.0      # the plate: thickness, half its width, its two ends
SCREW = -22.0                               # where the tripod's screw goes in
CLEAR = -40.0                               # there the Raspberry Pi begins: what is before it is for the camera's cable
SLOTS = -65.0, -116.0                       # the straps' two places

m = None                                    # manifold3d, once it is needed


# ---------------------------------------------------------------- shapes
def turned(points, n=96):
    """A round body about the lens's axis from its outline, (radius, z), whichever way round that goes."""
    r, z = np.array(points, float).T
    inside_left = (r * np.roll(z, -1) - np.roll(r, -1) * z).sum() > 0
    return m.CrossSection([points if inside_left else points[::-1]]).revolve(n)


def rod(r, z0, z1, x=0.0, y=0.0, n=96):
    return m.Manifold.cylinder(z1 - z0, r, r, n).translate((x, y, z0))


def box(x0, x1, y0, y1, z0, z1):
    return m.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def upright(body):
    """What was made along z, set upright: its z becomes y."""
    return body.transform(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0)))


def thread(r, pitch, z0, z1, n=48, steps=16):
    """A right-hand screw of 60 degrees with that outer radius: a skin of n lines along it and steps rings to a turn, so that the edges of its ridge
    lie on corners of the skin. (An extrusion that is twisted would do it in one line, but it is waisted between its layers, here by 0.3 mm.)"""
    z = np.arange(np.floor(z0 / pitch * steps), np.ceil(z1 / pitch * steps) + 1) * pitch / steps
    at = np.arange(n) / n
    out = np.interp((at - z[:, None] / pitch) % 1, np.array([0, 1, 6, 10, 15, 16]) / 16, r - 0.54127 * pitch * np.array([0, 0, 1, 1, 0, 0]))
    skin = np.stack([out * np.cos(2 * np.pi * at), out * np.sin(2 * np.pi * at), np.broadcast_to(z[:, None], out.shape)], -1).reshape(-1, 3)
    k, i = np.meshgrid(np.arange(len(z) - 1), np.arange(n), indexing="ij")
    a, b, c, d = (((k + up) * n + (i + on) % n).ravel() for up, on in ((0, 0), (0, 1), (1, 0), (1, 1)))
    low, high, one, two = len(skin), len(skin) + 1, np.arange(n), (np.arange(n) + 1) % n
    faces = np.concatenate([np.c_[a, b, d], np.c_[a, d, c], np.c_[np.full(n, low), two, one], np.c_[np.full(n, high), one + low - n, two + low - n]])
    points = np.r_[skin, [(0, 0, z[0]), (0, 0, z[-1])]]
    return m.Manifold(m.Mesh(vert_properties=points.astype(np.float32), tri_verts=faces.astype(np.uint32))) ^ rod(r + 1, z0, z1)


def lens(deeper=0.0, bite=M16):
    """The lens as it stands when far things are sharp. bite: the radius that counts for its thread."""
    points = [(min(r, bite) if r == M16 else r, z - FLANGE - deeper) for r, z in LENS]
    return turned([(0, points[0][1]), *points, (0, points[-1][1])])


# ---------------------------------------------------------------- the pieces
def ring(bore, dots):
    top, r = PLATE + RIM[1], bore / 2
    body = turned([(0, -REACH), (CS[0] - 0.75, -REACH), (CS[0], 0.75 - REACH), (CS[0], PLATE), (RIM[0], PLATE), (RIM[0], top - 0.6), (RIM[0] - 0.6, top), (0, top)])
    body ^= thread(CS[0] - PLAY, CS[1], -REACH, 1.0) + rod(CS[0] - 0.25, 1.0, PLATE) + rod(RIM[0], PLATE, top)
    cone = 2.0                              # from there on the hole gets wider by as much as it goes forward, so that it prints without supports
    body -= turned([(0, -REACH - 1), (r + 0.4, -REACH - 1), (r + 0.4, -REACH), (r, 0.4 - REACH), (r, cone), (ROOM, cone + ROOM - r), (ROOM, top + 1), (0, top + 1)])
    grip = [rod(0.9, PLATE - 1, top + 1, *(RIM[0] + 0.35) * np.array([np.cos(a), np.sin(a)]), n=20) for a in np.arange(30) * 2 * np.pi / 30]
    mark = [rod(0.9, top - 0.6, top + 1, *14.4 * np.array([np.sin(a), np.cos(a)]), n=20) for a in np.radians(16) * (np.arange(dots) - (dots - 1) / 2)]
    return body - tryon.fuse(grip + mark)


def stand():
    under, r = -AXIS, CS[0] + 0.15
    post = m.CrossSection.square((40, AXIS + FLOOR)).translate((-20, under - FLOOR)) + m.CrossSection.circle(20, 96)
    # where the ring turns it is thin, below that thick
    body = post.extrude(PLATE) + (post ^ m.CrossSection.square((60, 60)).translate((-30, -60 - 12))).extrude(9) - rod(RIM[0] + 3.0, PLATE, 20)        # with room for fingers and the cap
    hole = m.CrossSection.circle(r, 96) + (m.CrossSection([[(0, r * 2 ** 0.5), (-r / 2 ** 0.5, r / 2 ** 0.5), (r / 2 ** 0.5, r / 2 ** 0.5)]]) ^ m.CrossSection.square((40, 40)).translate((-20, -24.4)))
    body -= hole.extrude(20).translate((0, 0, -5))          # its top is a roof of 45 degrees, for printing
    # the plate, with round corners, a window in its middle and the straps' slots
    plan = m.CrossSection.square((2 * SIDE - 12, FRONT - BACK - 12)).translate((6 - SIDE, 6 - FRONT)).offset(6, m.JoinType.Round, 2, 48)       # its second axis goes back
    window = m.CrossSection.square((24, 52)).translate((-12, 66)).offset(6, m.JoinType.Round, 2, 48)
    slot = m.CrossSection.square((4, STRAP + 4)).translate((-2, -STRAP / 2 - 2))
    plan -= m.CrossSection.batch_boolean([window] + [slot.translate((s * (CASE[0] / 2 + 3.2), -z)) for s in (1, -1) for z in SLOTS]
                                         + [m.CrossSection.circle(1.4, 24).translate((s * PI[0] / 2, a - CLEAR + PI[2])) for s in (1, -1) for a in (0, PI[1])], m.OpType.Add)
    body += plan.extrude(FLOOR).transform(((1, 0, 0, 0), (0, 0, 1, under - FLOOR), (0, -1, 0, 0)))
    for s in (1, -1):                                       # ribs before and behind the post
        for z, long in ((8.5, 11.0), (0.5, -16.0)):
            body += m.Manifold.hull_points([(s * x, y, q) for x in (13.0, 17.0) for y, q in ((under - 1, z), (under - 1, z + long), (-23.0, z), (-23.0, z + np.sign(long)))])
    boss = m.Manifold.cylinder(5.8 + FLOOR, 9.0, 8.0, 64) - thread(TRIPOD[0] + PLAY, TRIPOD[1], -1, 12) - m.Manifold.cylinder(0.6, TRIPOD[0] + 0.7, TRIPOD[0] + 0.1, 48)
    core = rod(TRIPOD[0] + 0.1, -1, FLOOR + 1)
    place = lambda b: upright(b).translate((0, under - FLOOR, SCREW))                # noqa: E731
    return body - place(core) + place(boss)


def cap():
    top, r = PLATE + RIM[1], RIM[0]
    front = LENS[-1][1] - FLANGE + 3.2                      # room for a lens that is focused 3 mm nearer
    out = turned([(0, front + 1.6), (13.3, front + 1.6), (13.3, top + 8.6), (r + 2, top + 1.9), (r + 2, PLATE + 0.6), (0, PLATE + 0.6)])
    inside = turned([(0, front), (11.7, front), (11.7, top + 5.0), (r - 2.2, top), (r + 0.2, top), (r + 0.2, PLATE + 0.8), (r + 0.5, PLATE), (0, PLATE)])
    nibs = [rod(0.45, PLATE + 1.4, top, *(r + 0.38) * np.array([np.cos(a), np.sin(a)]), n=16) for a in np.radians((90, 210, 330))]       # they hold it on the rim
    return out - inside + tryon.fuse(nibs)


# how a piece lies on the bed: (rows: where the printer's x, y and z point)
FACE_DOWN, AS_IT_STANDS = ((1, 0, 0), (0, -1, 0), (0, 0, -1)), ((1, 0, 0), (0, 0, -1), (0, 1, 0))


def pieces():
    """{file name: (what it is, solid in its place, how it lies)}"""
    out = {f"ring-{k}": (f"Ring for the lens, bore {b:.2f} mm, {k} dot{'s' * (k > 1)}", ring(b, k), FACE_DOWN) for k, b in enumerate(BORES, 1)}
    return out | {"stand": ("Stand with the Raspberry Pi's place", stand(), AS_IT_STANDS), "cap": ("Cap, for the picture without light", cap(), FACE_DOWN)}


def printed(solid, lie):
    out = solid.transform(np.c_[np.array(lie, float), np.zeros(3)])
    x0, y0, z0, x1, y1, _ = out.bounding_box()
    return out.translate((-(x0 + x1) / 2, -(y0 + y1) / 2, -z0))


# ---------------------------------------------------------------- what goes with them: simple shapes in their makers' sizes
def camera():
    """[(name, look, solid)]: a camera board with a CS mount."""
    tube = turned([(CS[0] + 0.05, -10.2), (15.9, -10.2), (15.9, -4.8), (16.6, -4.8), (16.6, 0), (CS[0] + 0.05, 0)])
    legs = (m.CrossSection.square((22, BOARD - 4), True) + m.CrossSection.square((BOARD - 4, 22), True) + m.CrossSection.square((BOARD - 2, 5), True).rotate(45).scale((1.32, 1.32)) + m.CrossSection.square((BOARD - 2, 5), True).rotate(-45).scale((1.32, 1.32))) ^ m.CrossSection.square((BOARD, BOARD), True)
    foot = legs.extrude(4.4).translate((0, 0, -14.6)) - rod(13.4, -20, 0)
    return [("Camera's CS mount", "dark", tube + foot), ("Camera's board", "board", box(-BOARD / 2, BOARD / 2, -BOARD / 2, BOARD / 2, -16.2, -14.6)), ("Plug of the camera's cable", "dark", box(-8, 8, -17, -11.5, -18.2, -16.2)),
            ("Sensor", "glass", box(-10, 10, -8.4, 8.4, -14.6, 1 - FLANGE))]


def computer():
    across, high, long = CASE
    case = m.CrossSection.square((across - 8, high - 8), True).offset(4, m.JoinType.Round, 2, 32).extrude(long).translate((0, high / 2 - AXIS + 0.2, CLEAR - long))
    return case - box(-9, 9, high - AXIS - 9.5, high - AXIS - 7, CLEAR - 8, CLEAR + 1)        # the camera cable's slot, above the network socket


def strap(z):
    across, high = CASE[0] / 2 + 3.2, CASE[1]
    outer = m.CrossSection.square((2 * across - 6, high - 1), True).offset(4.2, m.JoinType.Round, 2, 32)
    loop = (outer - outer.offset(-1.6, m.JoinType.Round, 2, 32)).extrude(STRAP).translate((0, high / 2 - AXIS - 1.6, z - STRAP / 2))
    return loop


def cable():
    """The camera's ribbon: from its plug down, back, and up to the case's slot."""
    way = np.array([(-17.2, -14.5), (-20.5, -14.5), (-24.5, -11), (-30, -4), (-36, -2.5), (-44, -5.8)])             # z, y
    fine = np.c_[[np.interp(np.linspace(0, len(way) - 1, 60), np.arange(len(way)), way[:, k]) for k in (0, 1)]].T
    fine = np.array([fine[max(0, i - 3):i + 4].mean(0) for i in range(len(fine))])
    return tryon.fuse([m.Manifold.hull_points([(x, p[1] + d, p[0]) for p in two for x in (-5.8, 5.8) for d in (0, 0.35)]) for two in zip(fine, fine[1:])])


def around():
    """[(unit, name, look, solid)] of all that isn't printed."""
    return [("lens", "Lens", "lens", lens()), *(("camera", *c) for c in camera()), ("cable", "Camera's cable", "white", cable()), ("computer", "Raspberry Pi 5 in its case", "case", computer()),
            *(("straps", "Strap", "strap", strap(z)) for z in SLOTS)]


# ---------------------------------------------------------------- the files
def deeper(solid):
    """How far the lens can go in beyond the place where far things are sharp, mm: until its cone meets the ring."""
    bite = BORES[0] / 2 - 0.01              # its thread is meant to cut in, so only the rest counts
    steps = np.arange(0, 3, 0.05)
    return float(next((d for d in steps if (lens(d, bite) ^ solid).volume() > 0.05), steps[-1]))


def facts(all_):
    rows = []
    for name, (what, solid, lie) in all_.items():
        size = np.ptp(np.reshape(printed(solid, lie).bounding_box(), (2, 3)), 0)
        rows.append({"file": f"{name}.stl", "name": what, "copies": 1, "of": "PLA", "size": [round(float(v)) for v in size], "g": round(solid.volume() * tryon.PLASTIC, 1), "supports": False})
    return {"pieces": rows, "deeper": round(min(deeper(all_[n][1]) for n in all_ if n.startswith("ring")), 1)}


def table(found):
    """The page's table of what to print."""
    return "\n".join(["| File | What it is | On the bed, mm | Solid, g |", "|---|---|---|---|"]
                     + [f"| `{r['file']}` | {r['name']} | {' x '.join(map(str, r['size']))} | {r['g']:.0f} |" for r in found["pieces"]])


LOOK = {"plastic": ((0.72, 0.75, 0.78, 1), 0.0, 0.7), "dark": ((0.27, 0.28, 0.30, 1), 0.0, 0.7), "board": ((0.10, 0.36, 0.22, 1), 0.0, 0.6), "glass": ((0.20, 0.24, 0.32, 1), 0.2, 0.2), "lens": ((0.24, 0.25, 0.27, 1), 0.6, 0.4),
        "white": ((0.93, 0.94, 0.95, 1), 0.0, 0.6), "case": ((0.33, 0.35, 0.38, 1), 0.0, 0.7), "strap": ((0.55, 0.38, 0.16, 1), 0.0, 0.9)}


def write():
    sys.path.insert(0, str(ROOT / "mechanical/onshape"))
    import export
    all_ = pieces()
    STL.mkdir(exist_ok=True)
    for name, (_, solid, lie) in all_.items():
        tryon.write_stl(STL / f"{name}.stl", printed(solid, lie), "camera stand")
    found = facts(all_)
    FACTS.write_text(json.dumps(found, indent=1) + "\n")
    glb, units = export.Glb(), {}
    for unit, name, look, body in [(n, what, "plastic", solid) for n, (what, solid, _) in all_.items() if n not in ("ring-1", "ring-3")] + around():
        if unit not in units:
            units[unit] = glb.node(unit, extras={"unit": unit, "name": unit})
        p, t = tryon.helmet.solid(body.simplify(0.005))
        q, n, k = tryon.helmet.normals(np.c_[p[:, 0], -p[:, 2], p[:, 1]], t)
        glb.node(name, units[unit], glb.mesh(name, [(q, n, k, glb.material(*LOOK[look]), None)]), {"name": name})
    glb.save(SCENE)
    print(table(found))
    print(f"{len(all_)} files, {sum(f.stat().st_size for f in STL.iterdir()) / 1e6:.1f} MB; the lens can go {found['deeper']} mm further in; {SCENE.relative_to(ROOT)}: {SCENE.stat().st_size / 1e6:.2f} MB")


# ---------------------------------------------------------------- does it fit?
def check():
    bad = []

    def say(good, what):
        print(f"{'ok ' if good else 'NO '} {what}")
        if not good:
            bad.append(what)

    all_ = pieces()
    found = facts(all_)
    for name, (_, solid, lie) in all_.items():
        path, flat = STL / f"{name}.stl", printed(solid, lie)
        if not path.exists():
            say(False, f"{path.name} is missing")
            continue
        s = tryon.read_stl(path)
        far, z = tryon.reach(s)
        size = np.ptp(np.reshape(s.bounding_box(), (2, 3)), 0)
        closed, same = s.status() == m.Error.NoError and len(s.decompose()) == 1, abs(s.volume() / flat.volume() - 1) < 1e-3 and np.abs(np.subtract(s.bounding_box(), flat.bounding_box())).max() < 0.05
        say(closed and same and size.max() < tryon.BED and far <= tryon.REACH, f"{path.name}: {'closed' if closed else 'NOT CLOSED'}, {'as in this script' if same else 'NOT AS IN THIS SCRIPT'}, {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm; "
            f"without supports no layer goes more than {far:.1f} mm beyond the one below, at {z:.1f} mm height")
    say(FACTS.exists() and json.loads(FACTS.read_text()) == json.loads(json.dumps(found)), f"{FACTS.name} has the numbers of this script")
    say(PAGE.exists() and table(found) in PAGE.read_text(), f"docs/{PAGE.name} has the table of these files")

    # threads: the makers' and the standards' screws and holes in their real sizes
    middle, foot, lid = all_["ring-2"][1], all_["stand"][1], all_["cap"][1]
    nut = rod(20, -REACH, 0) - thread(*CS, -REACH - 1, 1)
    hold = CS[0] - PLAY - CS_HOLE
    say((nut ^ middle).volume() < 0.01 and hold > 0.15, f"the ring turns into a CS mount and holds in it by {hold:.2f} mm all round, over {(REACH - 0.75) / CS[1]:.1f} turns")
    ridge = [max(np.hypot(*np.asarray(p).T).max() for p in middle.slice(z).to_polygons()) for z in np.linspace(0.8 - REACH, 0.9, 41)]
    say(max(abs(np.array(ridge) - CS[0] + PLAY)) < 0.02, f"that thread stands {min(ridge):.2f} to {max(ridge):.2f} mm from the axis, wherever it is cut")
    bolt = upright(thread(*TRIPOD, 0, 6.35)).translate((0, -AXIS - FLOOR, SCREW))
    grip = (upright(rod(TRIPOD[0], 1, 1 + 4 * TRIPOD[1])).translate((0, -AXIS - FLOOR, SCREW)) ^ foot).volume() / (4 * TRIPOD[1] * np.pi * (TRIPOD[0] ** 2 - (TRIPOD[0] - 0.54127 * TRIPOD[1]) ** 2))
    say((bolt ^ foot).volume() < 0.01 and grip > 0.25, f"a tripod's screw turns into the stand, whose thread fills {100 * grip:.0f} % of the room between the screw's own ridges and its core")
    bites = [M16 - b / 2 for b in BORES]
    say(bites[0] <= 0.2 and bites[-1] >= 0, "the lens cuts {:.2f}, {:.2f} or {:.2f} mm deep into the three rings, if they are printed as drawn".format(*bites))
    say(found["deeper"] >= 1.0, f"the lens can go {found['deeper']} mm further in than its maker's drawing asks for, and {BORES[0] - 15.4:.1f} mm of its thread's {16 - 15.4:.1f} are not needed for that")

    # room
    beside = [(n, b) for _, n, _, b in around() if n != "Lens"]
    mine = {"stand": foot, "ring": middle, "cap": lid}
    hits = [f"{a} and {n} share {v:.1f} mm3" for a, p in mine.items() for n, b in beside if (v := (p ^ b).volume()) > 0.5]
    hits += [f"{a} and {b} share {v:.1f} mm3" for a, b in (("stand", "ring"), ("stand", "cap")) if (v := (mine[a] ^ mine[b]).volume()) > 0.01]
    say(not hits, "; ".join(hits) or "stand, ring, cap, camera, cable, straps and the Raspberry Pi's case: no two in one place")
    say((lid ^ lens(-3.0)).volume() < 0.01 and 0 < (lid ^ middle).volume() < 5, "the cap goes over a lens that is focused up to 3 mm nearer, and its three nibs grip the ring's rim")
    front, wide = LENS[-1][1] - FLANGE, [np.tan(np.radians(v / 2 + 2)) for v in VIEW]
    sees = m.Manifold.hull_points([(sx * (9 + d * wide[0]), sy * (9 + d * wide[1]), front + d) for sx in (1, -1) for sy in (1, -1) for d in (0, 300)])
    say((sees ^ foot).volume() + (sees ^ middle).volume() == 0, f"nothing stands in a picture of {VIEW[0]:.0f} x {VIEW[1]:.0f} degrees, 2 degrees more on each side")
    say(AXIS - BOARD / 2 >= 20, f"{AXIS - BOARD / 2:.0f} mm between the camera's board and the stand's plate, for its cable")

    # does it stand by itself? The camera and its mount 25 g, the Raspberry Pi with cooler and case 160 g [E]
    things = [(p.volume() * tryon.PLASTIC, tryon.middle(p)) for p in (foot, middle)] + [(13.0, tryon.middle(lens())), (25.0, (0, 0, -9))]
    z = [sum(g * at[2] for g, at in t) / sum(g for g, _ in t) for t in (things, things + [(160.0, tryon.middle(computer()))])]
    say(all(BACK + 15 < v < FRONT - 15 for v in z), f"it stands by itself: it balances {FRONT - z[0]:.0f} mm behind its front edge without the Raspberry Pi, {FRONT - z[1]:.0f} mm with it")
    print(f"{len(bad)} things are not right")
    return bad


if __name__ == "__main__":
    import manifold3d as m
    tryon.m = m
    if sys.argv[1:] == ["--check"]:
        sys.exit(1 if check() else 0)
    if sys.argv[1:]:
        sys.exit(__doc__)
    write()
