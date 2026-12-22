"""The Wilcox L4 G24 helmet mount as simple solids, for helmet.py: enough to see what it touches and what it hides.

Wilcox publishes no drawing. Its data sheet gives the outer size (101 x 66 x 61 mm), the ways it can be set and the weight; every
other number here is measured on sellers' photographs of the mount, seen from above and from the side, to about 1 mm. README.md has the links.

Two frames. The arm: x to the wearer's left, a ahead, h up, from the middle of the hinge, with the arm level. The helmet's side: x, n away
from the helmet at a right angle to the mount's plate, u up along the plate, also from the middle of the hinge.
"""
import json
import pathlib
import re

import numpy as np

LEAN = 26.0                                         # degrees that the plate leans back on the front of a FAST: photo, and the shell of helmet.py there
BACK = 21.0                                         # hinge to the rear face of the mount's plate
REACH = 28.0, 61.0                                  # hinge to the middle of the receiver, fully back and fully ahead: 33 mm of travel [data sheet]
HEIGHT = 11.5                                       # up and down along the plate from the middle: 23 mm of travel [data sheet]
FLIP = 130.0                                        # degrees that the arm turns up for stowing [operator manual]
FACE = -26.0                                        # underside of the receiver, on the shoe's base plate
LOOP = 79.0, -17.6                                  # front end of the rails' loop, and its underside
# the shoe that the receiver takes: its dovetail, the neck under it and its base plate, measured in one place, goggle.fs
TOP, NECK, BASE = (json.loads(re.search(rf"const SHOE_{k} = (\[.*?\]);", (pathlib.Path(__file__).resolve().parents[1] / "onshape/goggle.fs").read_text())[1])
                   for k in ("TOP", "NECK", "BASE"))


def solids():
    import manifold3d as m
    M = m.Manifold

    def C(points):                                  # an outline has to run counter-clockwise
        (x, y), (u, v) = np.transpose(points), np.transpose(np.roll(points, -1, 0))
        return m.CrossSection([points if (x * v - u * y).sum() > 0 else points[::-1]])

    box = lambda x0, x1, a0, a1, h0, h1: M.cube((x1 - x0, a1 - a0, h1 - h0)).translate((x0, a0, h0))
    side = lambda points, x0, x1: M.extrude(C(points), x1 - x0).transform(((0, 0, 1, x0), (1, 0, 0, 0), (0, 1, 0, 0)))      # an outline (a, h), from x0 to x1
    flat = lambda points, h0, h1: M.extrude(C(points), h1 - h0).translate((0, 0, h0))                                     # an outline (x, a), from h0 to h1
    round_ = lambda a, h, r, x0, x1: M.cylinder(x1 - x0, r, r, 64).transform(((0, 0, 1, x0), (1, 0, 0, a), (0, 1, 0, h)))
    return m, C, box, side, flat, round_


def dovetail(room, ahead):
    """The shoe's dovetail from its base plate up, its middle at 0, that much larger all round and drawn out to the front: the slot for it."""
    m, C, *_ = solids()
    middle = (TOP[0][1] + TOP[-1][1]) / 2

    def plate(half, h0, h1):
        half = [(half[0][0], ahead)] + [(x, a - middle) for x, a in half]
        return m.Manifold.extrude(C(half + [(-x, a) for x, a in half[::-1]]).offset(room, m.JoinType.Miter), h1 - h0).translate((0, 0, h0))
    return plate(NECK, -1, 1.3) + m.Manifold.batch_hull([plate(NECK, 1.2, 1.21), plate(TOP, 4.2, 4.21)]) + plate(TOP, 4.2, 5.7 + room)


def arm(slide=0.0):
    """What turns up with the goggle: hinge barrel, rails, and the receiver set that many mm ahead of its rear stop."""
    m, C, box, side, flat, round_ = solids()
    barrel = round_(0, 0, 9.5, -20.4, 20.4) - round_(0, 0, 10, 2, 8) ^ round_(0, 0, 9.5, -20.4, 20.4)
    barrel = barrel + round_(0, 0, 8.4, 1.9, 8.1) + round_(0, 0, 3.9, 20.3, 27.0) + round_(0, 0, 5.8, 26.8, 29.3)       # the release button, on the wearer's left
    root = side([(-3, -9), (-3, -18.8), (9, -18.8), (9, -14.3), (7, -6)], -16.2, 16.2) - box(-11.4, 11.4, 4, 10, -20, 0)
    outside, inside = [(-16.2, 0), (16.2, 0), (16.2, 68), (10.8, 79), (-10.8, 79), (-16.2, 68)], [(-11.4, 4), (11.4, 4), (11.4, 66.4), (7.8, 74.2), (-7.8, 74.2), (-11.4, 66.4)]
    rails = flat(outside, LOOP[1], LOOP[1] + 4.5) - flat(inside, -30, 0)
    teeth = m.Manifold.batch_boolean([box(s * 11.4 - 0.9, s * 11.4 + 0.9, a, a + 1.5, LOOP[1] - 1, LOOP[1] + 6) for s in (1, -1) for a in np.arange(14, 62, 3.3)], m.OpType.Add)
    c = REACH[0] + slide
    body = side([(c - 17, FACE + 7.5), (c - 17, -12), (c - 14, -10), (c + 8, -10), (c + 17, -16), (c + 17, FACE + 7.5)], -21.4, 21.4)
    foot = box(-26.4, 26.4, c - 17, c + 17, FACE, FACE + 7.6)
    slot = dovetail(0.3, 40).translate((0, c, FACE))                # the shoe comes in from the front
    receiver = body + foot - slot - box(-16.5, -11.1, c - 30, c + 30, LOOP[1] - 0.3, LOOP[1] + 4.8) - box(11.1, 16.5, c - 30, c + 30, LOOP[1] - 0.3, LOOP[1] + 4.8)
    grips = [box(s * 23 - 1.6, s * 23 + 1.6, c - 11 + k * 2.4, c - 11 + k * 2.4 + 1.5, -19.5, -12.5) + box(s * 22.4 - 1, s * 22.4 + 1, c - 11, c + 2.5, -19.1, -12.9)
             for s in (1, -1) for k in range(6)]                    # these two let go of the shoe
    front = [box(-9.6, 9.6, c + 9 + 2 * k, c + 10.4 + 2 * k, -20, -10.5 - 1.6 * k) + box(-9.2, 9.2, c + 9, c + 18.4, -19.8, -17.6) for k in range(5)]       # this one lets the receiver slide
    return [("Mount arm", barrel + root + (rails - teeth)), ("Mount receiver", receiver), ("Mount buttons", m.Manifold.batch_boolean(grips + front, m.OpType.Add))]


def holder(height=0.0):
    """What stays on the helmet, in the plate's frame (x, n, u): the plate, and the slide with the hinge's two cheeks, set that far up from the middle."""
    m, C, box, side, flat, round_ = solids()
    cheek = lambda x0, x1: m.Manifold.batch_hull([round_(0, 0, 10.4, x0, x1), side([(-3.5, 18.3), (-9.5, 18.3), (-9.5, -3)], x0, x1)])
    slide = box(-19, 19, -13.4, -8.6, -9, 40.5) + side([(-8.7, 14), (-5.6, 17), (-5.6, 26), (-8.7, 36)], -15.4, 15.4) + cheek(20.8, 23.8) + cheek(-24.2, -20.8)
    slide = slide + box(-24, 24, -13.4, -9, -3, 18) - round_(0, 0, 10, -20.8, 20.8)
    knob = round_(-1.5, 14.5, 8.1, -28, -24.1) + round_(-1.5, 14.5, 6.2, -36.6, -27.9)                                    # sets the tilt, on the wearer's right
    turn = m.Manifold.cylinder(4.5, 9.3, 9.3, 48).transform(((1, 0, 0, 0), (0, 0, 1, -5.7), (0, 1, 0, 18)))                # locks the height
    lever = m.Manifold.extrude(C([(-2, 24), (8, 16), (21, 27), (17, 33)]), 3.2).transform(((1, 0, 0, 0), (0, 0, 1, -5.2), (0, 1, 0, 0)))
    plate = (box(-22, 22, -BACK, -13.5, -5.5, 45.5) + box(-12, 12, -BACK, -17, 45, 48)).translate((0, 0, -height))
    return [("Mount plate", plate), ("Mount slide", slide), ("Mount height lever", turn + lever), ("Mount tilt knob", knob)]


def on_helmet(points):
    """(x, n, u) to (x, ahead, up), still from the hinge."""
    s, c = np.sin(np.radians(LEAN)), np.cos(np.radians(LEAN))
    return np.c_[points[:, 0], points[:, 1] * c - points[:, 2] * s, points[:, 1] * s + points[:, 2] * c]


def flipped(points, degrees):
    """(x, ahead, up) from the hinge, turned up about it."""
    s, c = np.sin(np.radians(degrees)), np.cos(np.radians(degrees))
    return np.c_[points[:, 0], points[:, 1] * c - points[:, 2] * s, points[:, 1] * s + points[:, 2] * c]
