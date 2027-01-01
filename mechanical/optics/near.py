"""How sharp do the low-light cameras show what is near, and what does a weak lens in the flap before one of them add?

    python3 near.py                 # prints the tables, draws docs/assets/img/optics-near.png
    python3 near.py --check         # prints the tables only

A camera is focused once, on the bench, at 12 m. Three things can stand before it: nothing, the flap with its 1.5 mm hole, or the flap with
the near lens, a +2.25 spectacle lens cut to 20 mm. Rays start in the camera's pupil, each bundle meets at 12 m, as the camera's focus asks for,
and the near lens bends it on its way. Where the bundle hits the thing one looks at, its width is the blur. For an even disc of light the width is four
times the root mean square, and that is how every blur is stated here, in pixels of the night picture.
"""
import functools
import os
import sys

import numpy as np
from scipy.optimize import brentq

import illuminator as I
import night as N

FOCUS = 12000.0                         # mm
PUPIL, INTO = N.LENS_F / I.F_NUMBER / 2, 6.5         # mm: radius of the camera's pupil, and how far behind the lens's front rim it lies [E, as in ../aiming/aim.py]
HOLE = 0.75                             # mm, radius of the hole in the other flap
PIXEL = np.degrees(I.PIXEL * 1e3 / N.LENS_F)        # degrees, 2 x 2 pixels in the middle of the picture

# the near lens and its frame, mm. A spectacle lens: hollow towards the camera, of Trivex (D-142)
POWER = 2.25                            # dioptres
FRONT = 530 / 6.0                       # radius of its front: the usual base curve of 6 for so weak a lens
THICK, ROUND = 3.0, 10.0                # in the middle [E, 2.0 to 3.2 is on sale], and its radius
LIP = 5.2                               # its front edge stands here against the flap's lip, ahead of the camera lens's front rim, when the flap is closed
STOPS = ((9.25, 1.3), (10.2, 2.0), (9.5, LIP), (10.3, 6.1))         # radius, and how far ahead of that rim: window cap and lip
INDEX = {486: 1.538, 588: 1.530, 656: 1.526, 850: 1.521}            # Trivex by colour, nm: 1.53 and Abbe's number 45, the rest by Cauchy's law

TUBE = N.TUBE_F / N.TUBE_N / 2          # mm, radius of the opening of an image tube's usual lens
THINGS = ((450, "map in\nthe hand"), (650, "a rifle's\nfront sight"), (1700, "ground at\nyour feet"))


def sag(r, radius):
    return radius - np.sqrt(radius ** 2 - r ** 2)


def rear_radius(power, n=INDEX[588], front=FRONT, thick=THICK):
    """Radius of the hollow rear face that gives a lens the wanted power."""
    f = (n - 1) * 1e3 / front
    return (n - 1) * 1e3 / -brentq(lambda b: f + b - thick / 1e3 / n * f * b - power, -30, 0)


def sphere(o, d, top, radius):
    """Where rays meet a face whose middle stands at top and whose centre lies behind it, towards the camera, and the way out of it there."""
    oc = o - [0, 0, top - radius]
    b = np.sum(oc * d, 1)
    p = o + (np.sqrt(b ** 2 - np.sum(oc ** 2, 1) + radius ** 2) - b)[:, None] * d
    return p, (p - [0, 0, top - radius]) / radius


def bend(d, out, n):
    """Snell's law, n: index before the face divided by that behind it."""
    c = np.sum(d * out, 1)
    return n * d + (np.sqrt(1 - n ** 2 * (1 - c ** 2)) - n * c)[:, None] * out


@functools.lru_cache
def bundle(angle, power=None, opening=PUPIL, n=INDEX[588], focus=FOCUS):
    """Rays for one pixel, angle in degrees off the axis: where they start, their way, and which of them get past the window cap and the frame."""
    g = np.linspace(-1, 1, 61)
    x, y = np.meshgrid(g, g)
    k = x ** 2 + y ** 2 <= 1
    o = np.stack([x[k] * opening, y[k] * opening, 0 * x[k]], 1)
    a = np.radians(angle)
    d = focus * np.array([np.tan(a), 0, 1]) - o             # the camera is focused on a flat field
    d /= np.linalg.norm(d, axis=1)[:, None]
    free = np.ones(len(o), bool)
    for i, (r, at) in enumerate(STOPS):
        if i == 2:
            if power is None:
                break
            hollow = rear_radius(power)
            rear = INTO + LIP + sag(ROUND, FRONT) - THICK
            o, out = sphere(o, d, rear, hollow)
            d = bend(d, out, 1 / n)
            free &= np.hypot(o[:, 0], o[:, 1]) <= ROUND
            o, out = sphere(o, d, rear + THICK, FRONT)
            d = bend(d, out, n)
        p = o + ((INTO + at - o[:, 2]) / d[:, 2])[:, None] * d
        free &= np.hypot(p[:, 0], p[:, 1]) <= r
    return o, d, free


def blur(angle, distance, **k):
    """Width of the blur along the picture's radius and across it, in pixels, for a flat thing so many mm ahead of the camera's front rim, and the share
    of the light that is left."""
    o, d, free = bundle(angle, **k)
    p = o + ((INTO + distance - o[:, 2]) / d[:, 2])[:, None] * d
    p = p[free]
    if len(p) < 20:
        return np.nan, np.nan, 0.0
    mid = p.mean(0)
    far, a = np.hypot(mid[0], mid[2]), np.arctan2(mid[0], mid[2])
    return tuple(4 * np.degrees(w / far) / PIXEL for w in (p[:, 0].std() * np.cos(a), p[:, 1].std())) + (free.mean(),)


def middle(distance, **k):
    return max(blur(0, distance, **k)[:2])


def sharp(limit=1.0, **k):
    """From where to where the middle of the picture is blurred over no more than so many pixels, and where it is sharpest, mm."""
    d = np.geomspace(200, 1e6, 800)
    w = np.array([middle(x, **k) for x in d])
    best = w.argmin()
    far = 1 / np.interp(limit, w[best:], 1 / d[best:]) if w[-1] > limit else np.inf
    return 1 / np.interp(limit, w[best::-1], 1 / d[best::-1]), far, d[best]


def behind_hole(angle):
    """Share of the light of the hole that finds the pupil: the hole stands half way through its flap."""
    g = np.linspace(-1, 1, 201)
    x, y = np.meshgrid(g, g)
    k = x ** 2 + y ** 2 <= 1
    return np.mean(np.hypot(x[k] * HOLE + (INTO + 2.8) * np.tan(np.radians(angle)), y[k] * HOLE) <= PUPIL)


def table():
    print(f"a pixel of the night picture is {PIXEL:.3f} degrees wide; the near lens: front {FRONT:.1f} mm, rear {rear_radius(POWER):.1f} mm, {THICK} mm thick")
    print("  blur in the middle, in pixels       flap open     hole   near lens   a tube focused far")
    for d in (300, 400, 450, 500, 600, 650, 800, 1000, 1400, 1700, 2000, 3000, 4000, 6000, 12000, 1e6):
        print(f"  {d / 1e3:8.2f} m ahead {middle(d):24.1f} {middle(d, opening=HOLE):8.1f} {middle(d, power=POWER):11.1f} {middle(d, opening=TUBE, focus=1e9):20.1f}"
              .replace("nan", "  -"))
    for name, k in (("flap open", {}), ("hole", dict(opening=HOLE)), ("near lens", dict(power=POWER))):
        one, two = sharp(1.0, **k), sharp(2.0, **k)
        print(f"  {name:10} within one pixel from {one[0] / 1e3:.2f} to {one[1] / 1e3:.2f} m, within two from {two[0] / 1e3:.2f} to {two[1] / 1e3:.2f} m")
    print("  the near lens over the picture: blur along the radius and across it, and the light")
    for d in (380, 430, 450, 500):
        print(f"    a flat thing {d} mm ahead: " + "   ".join(f"{a}: {u:.1f} / {v:.1f}, {100 * s:.0f} %" for a in (0, 10, 20, 30, 36) for u, v, s in [blur(a, d, power=POWER)]))
    print("  other strengths, sharpest at and within one pixel, mm: " + ", ".join(f"+{p:.2f}: {b:.0f} ({a:.0f} to {c:.0f})" for p in (2.0, 2.25, 2.5) for a, c, b in [sharp(power=p)]))
    best = sharp(power=POWER)[2]
    print("  its colours, blur where 588 nm is sharpest: " + ", ".join(f"{w} nm {middle(best, power=POWER, n=n):.1f}" for w, n in INDEX.items()))
    print("  the hole's light over the picture: " + ", ".join(f"{a}: {100 * behind_hole(a):.0f} %" for a in (0, 10, 14, 16, 18, 20, 22)))


def figure():
    import figures as F
    plt = F.plt
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    by_hand = dict(opening=TUBE, focus=450 + INTO)
    rows = (("Flap open", "all the light", {}, F.BLUE, "from {:.0f} m on"), ("Near lens", "all the light", dict(power=POWER), F.BLUE, "{:.0f} to {:.0f} cm"),
            ("Small hole", f"1/{(PUPIL / HOLE) ** 2:.0f} of the light", dict(opening=HOLE), F.BLUE, "from {:.1f} m on"),
            ("AN/PVS-31A, focused far", "all the light", dict(opening=TUBE, focus=1e9), F.SOFT, "from {:.0f} m on"),
            ("The same, turned to 45 cm", "all the light", by_hand, F.SOFT, "{:.0f} to {:.0f} cm"))
    left, right = 0.25, 100.0
    for i, (name, light, k, colour, say) in enumerate(rows):
        y = -i - (0.35 if i > 2 else 0)
        for limit, alpha in ((2, 0.35), (1, 1)):
            near, far, _ = (x / 1e3 for x in sharp(limit, **k))
            ax.barh(y, min(far, right) - near, left=near, height=0.42, color=colour, alpha=alpha, lw=0, zorder=3)
        ax.text(near * 1.12 if far > right else far * 1.16, y, say.format(*((near, far) if far > right else (near * 100, far * 100))), color=F.PAGE if far > right else F.INK,
                fontsize=11, va="center", zorder=4)
        ax.text(left * 0.95, y + 0.03, name, color=F.INK, fontsize=11, ha="right", va="bottom"), ax.text(left * 0.95, y - 0.05, light, color=F.SOFT, fontsize=9.5, ha="right", va="top")
    for (x, name), side in zip(THINGS, ("right", "left", "center")):
        ax.axvline(x / 1e3, color=F.HAIR, lw=1, zorder=0), ax.text(x / 1e3 * {"right": 1.06, "left": 0.94, "center": 1}[side], 0.62, name, color=F.SOFT, fontsize=10, ha=side, va="bottom", linespacing=1.1)
    ax.set(xscale="log", xlim=(left, right), ylim=(-4.85, 0.5), xlabel="metres ahead of the goggle")
    ax.set_xticks((0.3, 0.5, 1, 2, 5, 10, 30, 100), ("0.3", "0.5", "1", "2", "5", "10", "30", "100")), ax.set_yticks(()), ax.minorticks_off()
    ax.spines["left"].set_visible(False)
    fig.suptitle("Where things are sharp", x=-0.13, y=1.13, ha="left", fontsize=13, fontweight="bold")
    fig.text(-0.13, 1.045, f"dark: blurred over no more than one pixel of the night picture ({PIXEL:.3f}°) in its middle, light: over no more than two", color=F.SOFT, fontsize=10.5)
    fig.savefig(os.path.join(F.OUT, "optics-near.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


if __name__ == "__main__":
    table()
    if "--check" not in sys.argv:
        figure()
