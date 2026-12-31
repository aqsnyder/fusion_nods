#!/usr/bin/env python3
"""Does an eyepiece slide on its two pins at every size that the drawings allow, and how far does its picture tilt on the way? (MEC-2)

    ~/fem/bin/python mechanical/strength/slide.py          # slide.json beside this file, and docs/assets/img/slide.svg; a minute
    ~/fem/bin/python mechanical/strength/slide.py --test   # the method against sums that can be done by hand, and against the rule of those who sell slides

Each pod hangs on two pins, 10.6 mm apart, and slides on them from 58 to 72 mm between the eyes. The pins are glued into the pod carrier. Every hole has some play, every distance some error. So the
pod can lie in many ways, or in none: then it doesn't go on, or it jams on its way. A drag screw presses on the rear pin through a pellet. It keeps the pod where the wearer has put it, and against one
side of its play.

The sizes are written as they stand on the shop drawings in mechanical/parts, and looked up there each time. Many pods are made up by chance, every size evenly spread between its limits, and once more
with every size at one of its limits. A pod counts as stiff. It comes to rest where weight and screw have pushed it as far as the holes let it, which is a linear programme with five unknowns: ahead,
up, and three ways to tip. What it leaves out stands in README.md.

Needs numpy, scipy and pdftotext (poppler-utils).
"""
import json
import math
import multiprocessing
import pathlib
import re
import sys
import types

import numpy as np
from scipy.optimize import linprog

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/onshape"))

import squeeze  # noqa: E402
from layout import BEFORE, NOW, evaluate  # noqa: E402

GOAL = 3                                    # arcminutes, MEC-2
WAY = -3.0, -1.25, 0.5, 2.25, 4.0           # mm from the middle between the carrier's lugs: where the pod stands at 58 to 72 mm between the eyes
PIN = 2.992, 2.998                          # mm, MISUMI's class g6
BOW = 0.05 / 100 * 36 / 2                   # mm to either side: MISUMI lets a shaft of 3 mm be 0.05 off a straight line for each 100 mm, and a pin is 36 long
LUGS = -16.9, 16.5                          # mm: the middles of the carrier's lugs beside a pod
RUB = 0.10, 0.15, 0.20                      # guess: hard coat on greased hard chrome, at the least, as usual and at the most
NYLON = 0.10, 0.17, 0.25                    # guess: nylon on it; dry on steel it is 0.17 to 0.43
POD = {BEFORE: (58.5, 33.9, -0.3), NOW: (59.7, 34.2, -0.3)}         # g, and how far its middle lies ahead of the eye and above it, mm: model.py mass
SIDE, EYECUP = (40, -3), (10, 0)            # mm ahead of the eye and above it: where a finger finds the pod's side, and the eyecup's rim
MINUTES = 60 * math.degrees(1)

# What the drawings say. "Rear": the pod's rear pin holes, slots along the line to the front pin, but round in the version before, whose drawings are no longer there to look it up on
SIZES = {
    BEFORE: {"front": "\u23003.010 +0.008 / 0, 2 x 4.5", "rear": "\u23003.06 \u00b10.02, 2 x 5.1", "apart": "9.50 \u00b10.02 back, 4.60 \u00b10.02 up",
             "parallel": "0.02 over 18", "lug": "8 x \u23003.010 +0.008 / 0", "lugs apart": "9.50 \u00b10.02 back, 4.60 \u00b10.02 up", "lugs parallel": "0.02 over 36"},
    NOW: {"front": "FN-101: \u23003.012 +0.015 / 0, 2 x 5.5", "rear": "FN-101: 3.025 \u00b10.010 wide, 3.30 \u00b10.05 long, 2 x 4.5", "apart": "FN-101: 9.50 \u00b10.02 back, 4.60 \u00b10.02 up",
          "parallel": "FN-101: 0.01 over 18", "lug": "FN-125: 8 x \u23003.010 +0.008 / 0", "lugs apart": "FN-125: 9.50 \u00b10.02 back, 4.60 \u00b10.02 up", "lugs parallel": "FN-125: 0.02 over 36"},
}
WIDE = {BEFORE: (18, 18), NOW: (20, 18)}                # mm: the pod's front and rear lug; each bears on its pin near both ends

# The pellet under the drag screw. Nylon: Zytel 101L, conditioned in ordinary air
NYLON_MPA, NYLON_LATE = 1400, 820                       # its modulus, and what of it is left after 1000 hours under load
NYLON_THICK, NYLON_WIDE = 1.04, 1.96                    # mm, as drawn
NYLON_WARM, NYLON_DAMP = 1.0e-4, 0.006                  # it grows by so much for each degree, and by so much from dry air to half humid
CORD, SLICE, TURN = 1.5, 1.5, 0.5625                    # mm: the cord of a fluorosilicone O-ring FN-315, the slice of it behind the nylon, one turn and a quarter of an M2.5 screw
CORD_WARM, CORD_LATE = 2.0e-4, 0.3                      # it shrinks by so much a degree; guess: the part of its squeeze that it no longer springs back from after some years
COLD = 60                                               # degrees from a room to -40 C
METAL_WARM, SCREW_WARM = 23.6e-6, 16e-6                 # aluminium, A4 steel


# ---------------------------------------------------------------- the sizes
def said(words):
    """The numbers in a drawing's words. Words with a drawing's number must stand on it."""
    number, _, text = words.rpartition(": ")
    if number and text not in squeeze.drawing(number):
        sys.exit(f"{number} no longer says {text!r}: correct it here")
    return text


def limits(words):
    """The smallest and the largest of the first size with a tolerance."""
    size, over, both = re.search(r"([\d.]+) (?:\+([\d.]+) / 0|\u00b1([\d.]+))", said(words)).groups()
    return (float(size), float(size) + float(over)) if over else (float(size) - float(both), float(size) + float(both))


def places():
    """Rear and front pin, ahead of the eye and up, mm; the unit vectors along the line from the one to the other and across it; their distance."""
    v = evaluate()
    rear, front = np.array([v["pin1_f"], v["pin1_z"]]), np.array([v["pin2_f"], v["pin2_z"]])
    far = float(np.linalg.norm(front - rear))
    along = (front - rear) / far
    return rear, front, along, np.array([-along[1], along[0]]), far


REAR, FRONT, ALONG, ACROSS, FAR = places()
RING = np.stack([np.cos(np.arange(24) * math.pi / 12), np.sin(np.arange(24) * math.pi / 12)], 1)       # a round hole, as 24 flat walls to begin with
FLATS = np.stack([ACROSS, -ACROSS, ALONG, -ALONG])                                                     # a slot


def lands(when, words, lug):
    """Where along a pin the pod's lug touches it: both ends of its two short bores."""
    long = float(re.search(r"2 x ([\d.]+)$", said(words))[1])
    half = WIDE[when][lug] / 2
    return np.array([-half, long - half, half - long, half])


def made(rng, when, worst=False):
    """One pod with its pins and the carrier's lugs, sizes by chance between their limits; worst: each of them at one of its limits."""
    s = SIZES[when]
    u = (lambda *n: rng.choice([-1.0, 1.0], n)) if worst else (lambda *n: rng.uniform(-1, 1, n))
    between = lambda pair, *n: pair[0] + (pair[1] - pair[0]) * (u(*n) + 1) / 2
    turned = lambda: (lambda a: np.array([math.cos(a), math.sin(a)]))(rng.uniform(0, 2 * math.pi))
    slope = lambda words: float(said(words).split()[0]) / float(said(words).split()[-1]) * (1 if worst else math.sqrt(rng.uniform())) * turned()
    off = lambda words: np.array([float(q) for q in re.findall(r"\u00b1([\d.]+)", said(words))]) * u(2)
    pin = between(PIN, 2)                                                                              # front, rear
    slot = re.search(r"([\d.]+) \u00b1([\d.]+) long", said(s["rear"]))
    return types.SimpleNamespace(
        lands=(lands(when, s["front"], 0), lands(when, s["rear"], 1)),
        play=(float(between(limits(s["front"]), 1)[0] - pin[0]) / 2, float(between(limits(s["rear"]), 1)[0] - pin[1]) / 2),
        end=float(float(slot[1]) + float(slot[2]) * u(1)[0] - pin[1]) / 2 if slot else None,
        hole=(off(s["apart"]), slope(s["parallel"])), lug=(off(s["lugs apart"]), slope(s["lugs parallel"])),       # the rear one's place from the front one, and how it leans
        glue=(between(limits(s["lug"]), 2, 2) - pin[:, None]) / 2, lies=np.zeros((2, 2, 2)),                       # [front, rear][lug]: a pin's play in the carrier, and where it lies
        bow=np.stack([turned(), turned()]) * BOW * (1 if worst else rng.uniform()))


# ---------------------------------------------------------------- where a pod comes to rest
class Place:
    """What keeps a pod on its pins when its middle stands at x, mm from the middle of its way: rows @ (ahead, up, pitch, roll, yaw) <= room. Pitch turns about the front pin."""

    def __init__(self, pod, x):
        self.round, self.rows, self.room = [], [], []
        for k, at in enumerate((FRONT, REAR)):
            r = at - FRONT
            for here in pod.lands[k]:
                t = (x + here - LUGS[0]) / (LUGS[1] - LUGS[0])
                wall = k * (pod.hole[0] + pod.hole[1] * here)
                pin = k * (pod.lug[0] + pod.lug[1] * (x + here)) + pod.lies[k, 0] * (1 - t) + pod.lies[k, 1] * t + pod.bow[k] * (1 - ((x + here) / 18) ** 2)
                moves = np.array([[1, 0, -r[1], 0, here], [0, 1, r[0], here, 0]])
                if k and pod.end:
                    self.wall(FLATS, moves, wall - pin, np.array([pod.play[1]] * 2 + [pod.end] * 2))
                else:
                    self.round.append((moves, wall - pin, pod.play[k]))
                    self.wall(RING, moves, wall - pin, pod.play[k])

    def wall(self, ways, moves, off, free):
        self.rows.extend(ways @ moves)
        self.room.extend(free - ways @ off)

    def rest(self, load):
        """Where a load pushes the pod to, or None if there is no place for it. Where a pin has got behind a flat wall of a round hole, one more wall is put there, until it is within 0.001 um."""
        size = np.array([1, 1, 0.1, 0.1, 0.1])                                                         # so that all five unknowns are of one size
        while True:
            got = linprog(-np.asarray(load) * size, A_ub=np.array(self.rows) * size, b_ub=self.room, bounds=[(None, None)] * 5, method="highs")
            if got.status:
                return None
            place, beyond = got.x * size, False
            for moves, off, free in self.round:
                d = moves @ place + off
                far = float(np.hypot(*d))
                if far > free + 1e-6:
                    self.wall(d[None] / far, moves, off, free)
                    beyond = True
            if not beyond:
                return place


def push(at, force, sideways=0.0):
    """A force on the pod in that place, as a load on its five unknowns: ahead and up, N, and along the pins."""
    r = np.asarray(at) - FRONT
    return np.array([force[0], force[1], r[0] * force[1] - r[1] * force[0], -sideways * r[1], -sideways * r[0]], float)


def held(when, screw, down=(0, -1)):
    """Weight, down in that direction, and the drag screw, which pushes the pod backwards at the rear pin."""
    grams, *middle = POD[when]
    return push(middle, np.array(down) * grams * 9.81 / 1000) + push(REAR, (-screw, 0))


def rubbed(when):
    """What friction can add to that in the end, after a push from anywhere: at the pellet, at the rear pin's flat or wall, at the front pin."""
    n, rub, nylon = SCREW[when], RUB[1], NYLON[1]
    front, rear = n * abs(ALONG[0]), n * abs(ACROSS[0])
    yield from (push(REAR, np.array([0, a * nylon * n]) + b * rub * rear * ALONG) + push(FRONT, c * rub * front * ACROSS) for a in (1, -1) for b in (1, -1) for c in (1, -1))
    yield from (push(REAR, (0, 0), a * rub * front) for a in (1, -1))


def set_in_glue(rng, when, pod):
    """The pins lie in the carrier's lugs as their glue sets, with the pod on them in the middle of its way. The drag screw draws them together. In the version before: each against the wall of its hole,
    on whichever side chance leaves it, if only the pod goes on. False if it never does."""
    for _ in range(60):
        a = rng.uniform(0, 2 * math.pi, (2, 2))
        pod.lies = pod.glue[..., None] * (np.stack([np.cos(a), np.sin(a)], -1) if when == BEFORE else np.array([-ALONG, ALONG])[:, None])
        if Place(pod, WAY[2]).rest(held(when, SCREW[when])) is not None:
            return True
        if when != BEFORE:
            break
    return False


def some(job):
    """Some pods, made up by chance: how many don't go on, how many jam on the way, and for the others pitch, roll and yaw in arcminutes: by how much they change along the way, how far friction keeps them
    off their place, and how far the pod tips when the screw no longer presses."""
    when, worst, seed, many = job
    rng, out = np.random.default_rng(seed), {"off": 0, "jams": 0, "along": [], "pushed": [], "loose": []}
    for _ in range(many):
        pod = made(rng, when, worst)
        if not set_in_glue(rng, when, pod):
            out["off"] += 1
            continue
        places = [Place(pod, x) for x in WAY]
        found = [place.rest(held(when, SCREW[when])) for place in places]
        if any(q is None for q in found):
            out["jams"] += 1
            continue
        here, tips = places[2], np.array(found)[:, 2:] * MINUTES
        out["along"].append(np.ptp(tips, axis=0).tolist())
        out["pushed"].append(np.abs([here.rest(held(when, SCREW[when]) + q)[2:] * MINUTES - tips[2] for q in rubbed(when)]).max(0).tolist())
        out["loose"].append([float(here.rest((0, 0, 1, 0, 0))[2] - here.rest((0, 0, -1, 0, 0))[2]) * MINUTES])
    return when, worst, many, out


# ---------------------------------------------------------------- the drag screw
def nylon(force):
    """How far that force squeezes the nylon pellet between screw and pin, mm: as a layer under a cylinder that lies across it, *Johnson's formula*, and as a short column."""
    stiff, line = NYLON_MPA / (1 - 0.4 ** 2), NYLON_WIDE * math.pi / 4
    half = math.sqrt(4 * force * PIN[1] / 2 / (math.pi * line * stiff))
    return force / (math.pi * line * stiff) * (2 * math.log(2 * NYLON_THICK / half) - 0.4 / 0.6) + force * NYLON_THICK / (NYLON_MPA * math.pi / 4 * NYLON_WIDE ** 2)


def cord(squeezed):
    """What the slice of rubber cord pushes with when it is squeezed by so many mm between two flat ends, N: *Gent's formula* for a stout piece of 70 Shore A."""
    left, stout = 1 - squeezed / SLICE, CORD / 4 / SLICE
    return squeeze.SOFT * (1 + 2 * stout ** 2) / 3 * (1 / left ** 2 - left) * math.pi / 4 * CORD ** 2


SCREW = {BEFORE: 8.0, NOW: round(cord(TURN), 1)}        # N. A guess for the version before, where nothing said how tight


def screw(when):
    """N: what presses on the rear pin when the screw is new, after a long time, then in the cold, and in dry air too. Nylon springs back only from what it hasn't crept."""
    new = SCREW[when]
    cold = COLD * (NYLON_WARM * NYLON_THICK + SCREW_WARM * 1.5 - METAL_WARM * (NYLON_THICK + 1.5))      # mm: how much more the pellet shrinks than what holds it
    dry = NYLON_DAMP * NYLON_THICK
    if when == BEFORE:
        give, late = nylon(new), NYLON_LATE / NYLON_MPA
    else:
        give, late = TURN, 1 - CORD_LATE
        cold += COLD * (CORD_WARM - METAL_WARM) * (SLICE - TURN)
    left = lambda loss: new * late * max(0.0, 1 - loss / (give * late))
    return {"squeezed_mm": round(give, 4), "cold_mm": round(cold, 4), "dry_mm": round(dry, 4), "N": [round(q, 1) for q in (new, new * late, left(cold), left(cold + dry))]}


def bears(when, force):
    """g: the knock in the worst direction ahead, back, up or down that lifts a pod off the side it lies on, when the wearer looks straight ahead."""
    grams, *middle = POD[when]
    lever = np.array(middle) - FRONT
    return float(held(when, force)[2] / (np.linalg.norm(lever) * grams * 9.81 / 1000))


def lifts(when, force):
    """N: a push from below at the eyecup's rim that lifts the pod off that side. A push from behind only presses it on."""
    return float(held(when, force)[2] / (FRONT[0] - EYECUP[0]))


def finger(when, at, rub, on_nylon, force):
    """N: what a finger needs to move the pod when it pushes there. It also tips the pod, whose front lug then presses on its pin the harder. None: it jams, however hard one pushes."""
    share = 1 - 2 * rub * float(np.linalg.norm(np.asarray(at) - FRONT)) / WIDE[when][0]
    return float(force * (on_nylon + rub * (abs(ALONG[0]) + abs(ACROSS[0]))) / share) if share > 0 else None


# ---------------------------------------------------------------- the picture
def draw(found):
    """Above: the pod cut through one bearing of each lug, in the version before and today. Below: how many eyepieces keep their picture within so many arcminutes."""
    INK, SOFTER, LINE, METAL, BEHIND, STEEL, GREY, BLUE, WHITE, RUBBER = "#191919", "#666666", "#dddddd", "#c7ccd3", "#eeeeee", "#8b929c", "#9a9a9a", "#257de0", "#ffffff", "#f47230"
    px, out = 19.0, []
    # FN-101 there, ahead of the eye and above it, mm; a third number is the radius of the curve that leads to the point
    body = [(29.5, 16.65), (29.5, 18.3), (31.4, 18.3), (31.4, 24.4), (32.9, 25.9, 1.5), (36.1, 25.9), (37.6, 24.4, 1.5), (37.6, 17.4), (39.1, 17.4), (39.1, 15.6), (41.1, 15.6), (41.1, 19.1), (42.3, 20.3, 1.2),
            (45.7, 20.3), (46.9, 19.1, 1.2), (46.9, 15.6), (49.5, 15.6), (49.5, 14.4), (39.9, 14.4), (39.9, 14.2), (38.2, 14.2), (38.2, 16.2), (33.3, 16.2), (33.3, 16.65)]

    def text(x, y, words, ink=INK, anchor="start", weight="normal"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')

    def shape(at, points, fill):
        path = ""
        for f, z, *r in points:
            x, y = at(f, z)
            path += (f"A{r[0] * px:.1f} {r[0] * px:.1f} 0 0 1 " if r else "L" if path else "M") + f"{x:.1f} {y:.1f}"
        out.append(f'<path d="{path}Z" fill="{fill}" stroke="{INK}"/>')

    def box(at, f0, f1, half, fill):
        shape(at, [(f0, REAR[1] - half), (f0, REAR[1] + half), (f1, REAR[1] + half), (f1, REAR[1] - half)], fill)

    def ring(at, pin, r, fill, longer=0.0):
        """A round hole or a pin, or a slot that is so much longer to both sides along the line between the pins."""
        w, e = r * ACROSS, longer * ALONG
        shape(at, [pin + w - e, pin + w + e, [*(pin - w + e), r], pin - w - e, [*(pin + w - e), r]], fill)

    for k, when in enumerate((BEFORE, NOW)):
        left = 20 + k * 430
        at = lambda f, z: (left + (f - 27.4) * px, 70 + (26.4 - z) * px)
        text(left, 24, (f"{BEFORE}: two round holes", f"{NOW}: a round hole in front, a slot behind")[k], weight="bold")
        front, rear = (sum(limits(SIZES[when][q])) / 2 - sum(PIN) / 2 for q in ("front", "rear"))                     # the play, drawn twice as large
        end = float(re.search(r"([\d.]+) \u00b1[\d.]+ long", SIZES[when]["rear"])[1]) - sum(PIN) / 2 - rear if k else 0
        box(at, 28.9, 31.4, 2.5, BEHIND)
        shape(at, body, METAL)
        ring(at, FRONT, 1.5 + front, WHITE)
        ring(at, REAR, 1.5 + rear, WHITE, end)
        nylon_end = REAR[0] - 1.5 - NYLON_THICK
        screw_end = nylon_end - (SLICE - TURN) * k
        box(at, screw_end - 3, screw_end, 1.25, STEEL)
        if k:
            box(at, screw_end, nylon_end, CORD / 2 / math.sqrt(1 - TURN / SLICE), RUBBER)
        box(at, nylon_end, nylon_end + NYLON_THICK + 0.12, NYLON_WIDE / 2, WHITE)
        ring(at, FRONT, 1.5, STEEL)
        ring(at, REAR, 1.5, STEEL)
        (x0, y0), (x1, y1) = at(*(REAR - 2.4 * ALONG)), at(*(FRONT + 2.4 * ALONG))
        out.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{INK}" stroke-dasharray="7 3 2 3" fill="none"/>')
        text(left, 58, ("screw on nylon", "screw, rubber, nylon")[k], SOFTER)
        x, y = at(38.1, 25.0)
        for n, line in enumerate((("rear pin:", "0.06 mm of play in every direction"), ("rear pin:", "held above and below,", "free towards the front pin"))[k]):
            text(x, y + 18 * n, line, SOFTER)
        text(*at(41.6, 20.9), "front pin", SOFTER)
    text(20, 322, "The play is drawn twice as large.", SOFTER)

    zero, foot, high, wide = 70, 590, 190, 92                   # px: the chart's corner, its height, one arcminute
    for y in range(0, 101, 25):
        out.append(f'<path d="M{zero} {foot - y / 100 * high:.0f}H{zero + 8 * wide}" stroke="{LINE if y else SOFTER}"/>')
        text(zero - 8, foot - y / 100 * high + 5, f"{y} %", SOFTER, "end")
    for x in range(0, 9):
        text(zero + x * wide, foot + 20, x, SOFTER, "middle")
    text(zero + 4 * wide, foot + 42, "arcminutes by which an eyepiece's picture tilts up or down between 58 and 72 mm", SOFTER, "middle")
    text(zero, foot - high - 16, "Of all eyepieces that the drawings allow, so many stay within", SOFTER)
    out.append(f'<path d="M{zero + GOAL * wide} {foot - high - 6}V{foot}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    text(zero + GOAL * wide + 8, foot - 12, "the goal, MEC-2", SOFTER)
    for when, ink in ((BEFORE, GREY), (NOW, BLUE)):
        steps = found[when]["by chance"]["steps"]
        out.append(f'<path d="M{"L".join(f"{zero + x * wide:.1f} {foot - y / 100 * high:.1f}" for x, y in steps)}" fill="none" stroke="{ink}" stroke-width="2"/>')
    bad = found[BEFORE]["by chance"]
    end = foot - bad["steps"][-1][1] / 100 * high
    text(zero + 8 * wide, end + 22, f"{BEFORE}: {bad['off_percent'] + bad['jams_percent']:.0f} of 100 jam or don't go on", INK, "end")
    text(zero + 8 * wide, foot - high - 8, f"{NOW}: every one goes on", INK, "end")
    (ROOT / "docs/assets/img/slide.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {foot + 56}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------- the whole
def sums(parts):
    """What many pods come to, half of them, nine of ten and the worst: pitch, roll, yaw in arcminutes."""
    many, out = sum(n for n, _ in parts), {}
    for k in ("off", "jams"):
        out[f"{k}_percent"] = round(100 * sum(q[k] for _, q in parts) / many, 1)
    for k in ("along", "pushed", "loose"):
        v = np.array([r for _, q in parts for r in q[k]])
        out[k] = [[round(float(e), 1) for e in row] for row in (np.median(v, 0), np.percentile(v, 90, 0), v.max(0))]
    pitch = np.sort([r[0] for _, q in parts for r in q["along"]])
    both = np.array([a[0] + b[0] for _, q in parts for a, b in zip(q["along"], q["pushed"])])
    out["within_the_goal_percent"] = round(100 * float((pitch <= GOAL).sum()) / many, 1)
    out["with_friction_percent"] = round(100 * float((both <= GOAL).sum()) / many, 1)
    out["steps"] = [[round(float(x), 2), round(100 * float((pitch <= x).sum()) / many, 1)] for x in np.arange(0, 8.01, 0.1)]
    return out | {"pods": many}


def main():
    found = {when: {"screw": screw(when)} for when in SIZES}
    jobs = [(when, worst, 100 * k + s, many) for k, (when, worst, many) in enumerate(((BEFORE, False, 50), (NOW, False, 50), (BEFORE, True, 50), (NOW, True, 50))) for s in range(8)]
    got = {}
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for when, worst, many, out in pool.imap(some, jobs):
            got.setdefault((when, worst), []).append((many, out))
    for when in SIZES:
        found[when] |= {"by chance": sums(got[when, False]), "at the limits": sums(got[when, True])}
        new, late = found[when]["screw"]["N"][0], found[when]["screw"]["N"][-1]
        found[when]["bears_g"] = [round(bears(when, q), 1) for q in (new, late)]
        found[when]["lifts_N"] = [round(lifts(when, q), 1) for q in (new, late)]
        found[when]["finger_N"] = [round(finger(when, SIDE, r, n, new), 1) for r, n in zip(RUB, NYLON)]
        found[when]["jams_from"] = [round(WIDE[when][0] / 2 / float(np.linalg.norm(np.array(q) - FRONT)), 2) for q in (SIDE, EYECUP)]
        print(when)
        for how in ("by chance", "at the limits"):
            q = found[when][how]
            print(f"  {q['pods']} pods, sizes {how}: {q['off_percent']} % don't go on, {q['jams_percent']} % jam on the way, {q['within_the_goal_percent']} % stay within {GOAL}', "
                  f"{q['with_friction_percent']} % when what friction holds them off is added")
            for k, what in (("along", "change along the way"), ("pushed", "kept off by friction"), ("loose", "tips without the screw")):
                print(f"    {what:23} half {q[k][0]}, nine of ten {q[k][1]}, most {q[k][2]}")
        print(f"  screw {found[when]['screw']}, bears {found[when]['bears_g']} g and {found[when]['lifts_N']} N from below at the eyecup; a finger "
              f"needs {found[when]['finger_N']} N; jams by itself from a friction of {found[when]['jams_from']} on")
    lever = np.array(POD[NOW][1:]) - FRONT
    print(f"  without the screw a pod tips when the wearer looks up by {math.degrees(math.atan2(lever[0], lever[1])) % 180:.0f} degrees")
    (HERE / "slide.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    draw(found)


# ---------------------------------------------------------------- the test
def test():
    """What the programme says of simple pods, beside a sum by hand."""
    rng, ok = np.random.default_rng(1), True

    def held_against(what, got, want, off=0.01):
        nonlocal ok
        good = abs(got - want) <= off * abs(want)
        ok &= good
        print(f"{'ok ' if good else 'NO '} {what}: {got:.4g}, by hand {want:.4g}")

    for when in SIZES:
        pod = made(rng, when)
        pod.hole, pod.lug, pod.bow, pod.glue = ((np.zeros(2), np.zeros(2)),) * 2 + (np.zeros((2, 2)), np.zeros((2, 2)))
        place = Place(pod, 0.0)
        whole = (place.rest((0, 0, 1, 0, 0)) - place.rest((0, 0, -1, 0, 0)))[2]
        held_against(f"{when}: a perfect pod tips up and down by twice the play of both holes over the pins' distance, mrad", 1000 * whole, 2000 * sum(pod.play) / FAR)
        roll = (place.rest((0, 0, 0, 1, 0)) - place.rest((0, 0, 0, -1, 0)))[3]
        least = min(2 * p / q[-1] for p, q in zip(pod.play, pod.lands))
        held_against(f"{when}: and to the side by twice the play over half a lug, mrad", 1000 * roll, 1000 * least)
        if pod.end:
            held_against(f"{when}: the screw lays it against the slot's side, mrad", 1000 * abs(place.rest(push(REAR, (-7, 0)))[2]), 1000 * pod.play[1] / FAR)
        most = pod.play[0] + (pod.end or pod.play[1])
        for part, goes in ((0.98, True), (1.02, False)):
            pod.hole = (part * most * ALONG, np.zeros(2))
            fits = Place(pod, 0.0).rest((0, 0, 1, 0, 0)) is not None
            ok &= fits == goes
            print(f"{'ok ' if fits == goes else 'NO '} {when}: holes too far apart by {part:.2f} of what the play allows: {'goes on' if fits else 'does not go on'}")
    # who sells slides says: an arm of more than twice the bearing's length jams, at a friction of 0.25
    arm = next(q for q in np.arange(1, 4, 0.01) if finger(BEFORE, FRONT + (0, -q * WIDE[BEFORE][0]), 0.25, 0, 1) is None)
    held_against("a push from the side jams from an arm of so many lengths of the lug on, at a friction of 0.25", arm, 2, 0.02)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    test() if "--test" in sys.argv else main()
