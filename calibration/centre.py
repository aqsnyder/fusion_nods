#!/usr/bin/env python3
"""Do the lenses of an eyepiece sit in the middle of the ring that turns them? If not, the picture runs on a circle when the wearer makes it sharp, in each eye on another one.
Photographs of the cross, the ring turned a little further for each, tell how far off they sit and which way to push them, before anything round them is glued.

    python3 calibration/centre.py PHOTOS            left-0.jpg, left-6.jpg, left-12.jpg ... and right-0.jpg ...
    python3 calibration/centre.py --trial [--check]

A photograph's number says how many of the 30 grooves of its grip the ring was turned from the first one, anticlockwise as the eye sees it, which is out of the goggle. The small camera
stands behind the eyepiece and must not move meanwhile. Show the cross by the setting HEAT ACROSS and cover the goggle's lenses. docs/calibration.md says when this is done.
"""
import argparse
import hashlib
import json
import pathlib
import sys

import numpy as np

import align

HERE = pathlib.Path(__file__).resolve().parent
RESULT = HERE / "centre.json"
GROOVES = 30                                    # round the grip of the lens cell FN-103
OFF = 0.284                                     # mm that the front pair of lenses sits off for each degree that the picture is off, and the picture goes the other way: mechanical/optics/turn.py
GOOD = 0.015                                    # mm that they may sit off
FITS = 0.004                                    # mm by which the photographs may miss one circle


def circle(places):
    """{grooves: where the cross stands, degrees to the right and up as a complex number}: how far the first one stands from the middle of its circle, and what doesn't fit, degrees.
    The ring also moves the picture nearer or further away. So for a small camera that doesn't stand quite behind the eyepiece's middle the circle's own middle drifts, by as much with each groove."""
    turns = np.array(list(places)) / GROOVES
    seen, ways = np.array(list(places.values())), np.stack([np.ones(len(turns)), turns, np.exp(2j * np.pi * turns)], 1)
    fit = np.linalg.lstsq(ways, seen, rcond=None)[0]
    return fit[2], float(np.sqrt(np.mean(abs(seen - ways @ fit) ** 2)))


def places(folder, eye):
    out = {}
    for f in folder.glob(f"{eye}-*"):
        if f.stem[len(eye) + 1:].isdigit():
            photo = align.photograph(folder, f.stem)
            x, y = np.degrees((align.cross(photo, f.stem) - np.array(photo.shape[1::-1]) / 2) / align.per_radian(photo.shape[1]))
            out[int(f.stem[len(eye) + 1:])] = complex(x, -y)
    return dict(sorted(out.items()))


def push(found):
    """From the places of the cross: mm to push the lenses, and where to by the hour hand of a clock, with the ring as in the last photograph. And what of the photographs doesn't fit, mm."""
    if len(found) < 4 or max(found) - min(found) < GROOVES / 2:
        raise align.Unclear("Four photographs at least, over more than half a turn")
    first, misfit = circle(found)
    way = first * np.exp(2j * np.pi * max(found) / GROOVES)
    return OFF * abs(way), round((3 - np.degrees(np.angle(way)) / 30) * 6) % 72 / 6, OFF * misfit


def said(eye, found):
    far, hour, misfit = push(found)
    if misfit > FITS:
        return f"{eye}: the photographs don't fit one circle, by {misfit:.3f} mm. Has the small camera moved, or was a groove miscounted?"
    if far < GOOD:
        return f"{eye}: good. The lenses sit {far:.3f} mm off, the picture moves {2 * far / OFF:.2f}° at most"
    return (f"{eye}: the lenses sit {far:.3f} mm off, and the picture moves by up to {2 * far / OFF:.2f}°. With the ring as it stands in {eye}-{max(found)}, push them that far to where "
            f"an hour hand stands at {int(hour) or 12}:{round(hour % 1 * 6)}0, as you look into the eyepiece")


# ---- the trial ----
def stamp():
    h = hashlib.sha256()
    for f in (HERE / "centre.py", HERE / "align.py", HERE / "sim.py"):
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


MOVES = 0.93                                    # so far, as a share of it, the picture moves on the screen when the front pair of lenses does: mechanical/optics/turn.py
TURNS = 0, 6, 12, 18, 24
STOP, TURN = -4.6, 3.2                          # dioptres: where the ring stops when it is screwed in, and what a whole turn adds: mechanical/optics/ring.py


def photographs(n, folder):
    """A made-up eyepiece whose front lenses sit off by up to 0.15 mm, photographed at five turns of its ring. How far off, as the eye sees it with the ring as it stood first: mm to the right and up."""
    import sim
    from scipy import ndimage
    rng = np.random.default_rng(100 + n)
    data, off = sim.in_it(sim.unmeasured(folder, "long"))
    built, eye, aside = sim.Built(20 + n, size=sim.HALF), n % 2, rng.uniform(0.02, 0.15) * np.exp(2j * np.pi * rng.random())
    stands, cross = built.eyepieces[eye].shift, built.screen(eye, data, off, "cross", sim.path.places(data, eye), rng)
    built.screen = lambda *_: cross                                                      # it stays the same while the ring is turned
    for k in TURNS:
        now = -MOVES * sim.PER_MM * aside * np.exp(2j * np.pi * k / GROOVES)            # the picture goes the other way
        built.eyepieces[eye].shift = stands + np.array([now.real, -now.imag])
        built.eyepieces[eye].focus = STOP + k / GROOVES * TURN                          # and the small camera stands beside the eyepiece's middle
        photo = built.photograph(eye, "cross", data, off).astype(np.float32)
        out = abs(k - 12) / GROOVES * TURN                                              # dioptres from where the small camera is sharp, whose pupil is 1.25 mm wide
        blur = 1.25e-3 * out * align.per_radian(photo.shape[1]) / 4
        photo = ndimage.gaussian_filter(photo, (blur, blur, 0)) + rng.normal(0, 1.5, photo.shape)
        sim.save(np.clip(np.rint(photo), 0, 255).astype(np.uint8), folder, f"{align.EYES[eye]}-{k}")
    return align.EYES[eye], aside


def one(n):
    """What the program finds, and how far beside the truth that is, mm."""
    folder = HERE / "work" / f"centre-{n}"
    eye, aside = photographs(n, folder)
    found = places(folder, eye)
    far, hour, misfit = push(found)
    to = far * np.exp(1j * np.radians(90 - 30 * hour))
    wrong = {k + 2 if k == 12 else k: v for k, v in found.items()}                       # two grooves miscounted
    return {"off, mm": round(abs(aside), 3), "found, mm": round(far, 3), "left when pushed, mm": round(abs(aside * np.exp(2j * np.pi * max(found) / GROOVES) + to), 4), "misses one circle by, mm": round(misfit, 4),
            "says": said(eye, found), "two grooves miscounted": said(eye, wrong)}


def trial():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as pool:
        return list(pool.map(one, range(6)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("photos", type=pathlib.Path, nargs="?")
    p.add_argument("--trial", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.trial:
        if a.check:
            sys.exit(0 if json.loads(RESULT.read_text())["design"] == stamp() else "calibration/centre.json is older than the programs: run calibration/centre.py --trial")
        rows = trial()
        RESULT.write_text(json.dumps({"about": "Results of calibration/centre.py --trial", "design": stamp(), "eyepieces": rows}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        sys.exit(bool(max(q["left when pushed, mm"] for q in rows) > GOOD))
    if not a.photos:
        p.error("where are the photographs?")
    try:
        found = {eye: places(a.photos, eye) for eye in align.EYES}
        for eye in (e for e in found if found[e]):
            print(said(eye, found[eye]))
    except align.Unclear as e:
        sys.exit(str(e))
    if not any(found.values()):
        sys.exit(f"{a.photos} holds no photograph named left-0, left-6 ... or right-0, right-6 ...")


if __name__ == "__main__":
    main()
