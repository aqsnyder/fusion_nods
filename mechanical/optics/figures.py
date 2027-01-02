"""Draw the ray-trace figures from the stored designs. Every ray and dot is traced again in Optiland.

    python3 figures.py layout spots sharpness coverage

Writes PNG files to docs/assets/img/.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import check
import designs
from lens import LONG, SHORT, HIGH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "docs", "assets", "img")
INK, SOFT, HAIR, PAGE = "#191919", "#666666", "#dddddd", "#ffffff"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GLASS, PLASTIC, FLINT = "#b9cbe0", "#dfe8f2", "#c9d6d2"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK,
                     "axes.edgecolor": HAIR, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 13, "axes.titleweight": "bold", "figure.facecolor": PAGE, "savefig.facecolor": PAGE})
SHOW = [("eyepiece-50", "Tube eyepiece, 50° view", "straight path, 22 mm eye relief"),
        ("pancake-12", "Pancake like those on sale, 90°", "folded path, 12 mm eye relief (stand-in design)"),
        ("pancake-21", "Custom pancake lens, 72° view", "folded path, 20 mm to the lens, 19 mm to the glass before it")]


def lens(ax, d, z0):
    """Fill the lens elements of a design. z is the distance from the eye."""
    z, s = z0, d["surfaces"]
    for i, q in enumerate(s):
        if q["material"] == "PMMA" and q["thickness"] < 0.5:    # the second stack of films, on the rear face of the front pair
            ax.fill([z, z + 0.35, z + 0.35, z], [-17.45, -17.45, 17.45, 17.45], facecolor=ORANGE, lw=0, zorder=2)
        elif q["material"]:
            r = max(q["semi"], s[i + 1]["semi"])
            y = np.linspace(-r, r, 201)
            a, b = z + designs.face(q, y), z + q["thickness"] + designs.face(s[i + 1], y)
            colour = PLASTIC if q["material"] in ("COP", "PMMA") else FLINT if q["material"] == "PC" else GLASS
            ax.fill(np.r_[a, b[::-1]], np.r_[y, y[::-1]], facecolor=colour, edgecolor="#8393a6", lw=0.9, zorder=2)
        z += q["thickness"]
    return z


def rays(ax, t, fracs, n=7, lw=0.8):
    edge = t.d["edge_deg"]
    for frac, colour in fracs:
        for side in ((1, -1) if frac else (1,)):
            y0 = np.linspace(-2.5, 2.5, n)
            _, _, ok = t.launch(0 * y0, y0, np.tan(np.radians(edge * frac * side)), 0.533)
            ax.plot(np.vstack([0 * y0, t.path[2]])[:, ok], np.vstack([y0, t.path[1]])[:, ok], color=colour, lw=lw,
                    alpha=0.85, zorder=3, solid_joinstyle="round")


def layout():
    """The lenses at one scale, with rays traced from the eye's pupil to the screen."""
    data = [check.focused(designs.load(n)) for n, *_ in SHOW]
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.6), sharey=True)
    for ax, d, (_, title, sub) in zip(axes, data, SHOW):
        t = check.Tracer(d)
        edge, relief = d["edge_deg"], d["eye_relief"]
        steps = ((0, BLUE), (0.55, AQUA), (1.0, ORANGE))
        rays(ax, t, steps)
        for frac, _ in steps:                                   # name each bundle where it is clear of the others
            a = np.radians(edge * frac)
            x = relief * (0.62 if frac else 0.72)
            ax.text(x, x * np.tan(a) + (0 if frac == 0 else 1.5), "%.0f°" % (edge * frac), fontsize=10.5, ha="center",
                    va="center", zorder=6, bbox=dict(boxstyle="round,pad=0.12", fc=PAGE, ec="none"))
        z = lens(ax, d, relief)
        h = d["display"][0] / 2
        ax.plot([z + 0.5, z + 0.5], [-h, h], color=INK, lw=4.5, solid_capstyle="butt", zorder=5)
        ax.text(z + 2.0, 0, "screen", rotation=90, va="center", ha="left", fontsize=10.5, color=SOFT)
        for s in (1, -1):
            ax.plot([-0.6, -0.6], [2.5 * s, 6.5 * s], color=INK, lw=3.5, solid_capstyle="butt")
        ax.text(-0.6, -7.5, "eye\npupil", ha="center", va="top", fontsize=10.5, color=SOFT)
        base = -23
        for a, b, text in ((0, relief, "%.0f mm\neye relief" % relief), (relief, z, "%.0f mm\nlens" % (z - relief))):
            ax.annotate("", (a, base), (b, base), arrowprops=dict(arrowstyle="<->", color=SOFT, lw=0.9, shrinkA=0, shrinkB=0))
            ax.text((a + b) / 2, base - 0.9, text, ha="center", va="top", fontsize=10.5)
        ax.set(xlim=(-6, 56), ylim=(-28.5, 21.5), aspect="equal")
        ax.axis("off")
        ax.text(-4, 26.2, title, fontsize=13.5, fontweight="bold", va="bottom")
        ax.text(-4, 23.4, sub, fontsize=11, color=SOFT, va="bottom")
    fig.subplots_adjust(wspace=0.02)
    fig.savefig(os.path.join(OUT, "optics-layout.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


def spots():
    """Where the rays of one point land, in arcminutes at the eye, against the size of one pixel."""
    rows = [(n, title) for n, title, _ in SHOW]
    fracs = (0, 0.2, 0.4, 0.6, 0.8, 1.0)
    fig, axes = plt.subplots(len(rows), len(fracs), figsize=(12.6, 7.4))
    colours = dict(red="#ec4647", green="#008a17", blue="#257de0")
    p = check.pupil(8) * check.EYE / 2
    box = 9
    for r, (name, title) in enumerate(rows):
        d = check.focused(designs.load(name))
        t = check.Tracer(d)
        for c, frac in enumerate(fracs):
            ax, deg = axes[r, c], d["edge_deg"] * frac
            q = check.look(t, deg)
            tan, e = np.tan(np.radians(deg)), 0.05
            y1, y2 = (t.launch([0], [0], np.tan(np.radians(deg + k * e)), 0.533)[1][0] for k in (-1, 1))
            along = (y2 - y1) / (2 * e)
            across = t.launch([0], [0], tan, 0.533, tx=np.tan(np.radians(e)))[0][0] / (e * np.cos(np.radians(deg)))
            for colour, (waves, _) in check.PRIMARY.items():
                pts = [t.launch(p[:, 0], p[:, 1], tan, w) for w in waves]
                x = np.concatenate([a[ok] for a, _, ok in pts])
                y = np.concatenate([b[ok] for _, b, ok in pts])
                ax.scatter(60 * (x - x.mean()) / across, 60 * (y - y.mean()) / along, s=2.2, lw=0, color=colours[colour],
                           alpha=0.75, zorder=3)
            px, py = 60 * d["pixel"] / abs(across), 60 * d["pixel"] / abs(along)
            ax.add_patch(plt.Rectangle((box - 0.8 - px, box - 0.8 - py), px, py, fc="#9a9a9a", ec="none", zorder=4))
            ax.set(xlim=(-box, box), ylim=(-box, box), aspect="equal", xticks=[], yticks=[])
            for s in ax.spines.values():
                s.set(visible=True, color=HAIR)
            ax.set_title("%.0f°" % deg if frac else "straight ahead", fontsize=10.5, fontweight="normal", color=SOFT, pad=4,
                         loc="center")
            ax.text(0.04, 0.04, "%.1f px" % q["blur_pixels"], transform=ax.transAxes, fontsize=10.5, bbox=dict(fc="white", ec="none", pad=1.5, alpha=0.85))
        axes[r, 0].text(0, 1.2, title, transform=axes[r, 0].transAxes, fontsize=12.5, fontweight="bold")
    axes[-1, 0].plot([-5, 5], [-10.6, -10.6], color=INK, lw=1.5, clip_on=False)
    axes[-1, 0].text(0, -11.2, "10 arcminutes", ha="center", va="top", fontsize=10.5)
    axes[-1, 1].text(-9, -10.4, "Grey square, top right: one screen pixel. Dots: rays through a 5 mm eye pupil, in the screen's red, green and "
                     "blue, each colour centred.\nThe number is the root-mean-square blur radius in pixels.", va="top", fontsize=10.5,
                     color=SOFT)
    fig.subplots_adjust(hspace=0.42, wspace=0.06)
    fig.savefig(os.path.join(OUT, "optics-spots.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


def sharpness():
    """Blur against view angle, eye still and eye turned to look."""
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.6), sharey=True)
    for ax, key, title in ((axes[0], "straight", "Eye looking straight ahead"), (axes[1], "gaze", "Eye turned to look at the point")):
        for (name, label, _), colour in zip(SHOW, (BLUE, ORANGE, AQUA)):
            d = check.focused(designs.load(name))
            t = check.Tracer(d)
            top = d["edge_deg"] if key == "straight" else min(d["edge_deg"], 22)
            a = np.linspace(0, top, 13)
            q = [check.look(t, x, shift=(0, 0 if key == "straight" else check.TURN * np.sin(np.radians(x)))) for x in a]
            ax.plot(a, [v["blur_arcmin"] for v in q], color=colour, lw=2, solid_capstyle="round", label=label)
        ax.axhline(1.66, color=SOFT, lw=1.5, dashes=(4, 2.7))
        ax.text(ax.get_xlim()[1], 1.5, "one screen pixel, 1.7 arcminutes", ha="right", va="top", color=SOFT, fontsize=10.5)
        ax.set_title(title)
        ax.set(xlabel="degrees from the centre of the view", ylim=(0, 10))
        ax.set_xlim(left=0)
        ax.grid(axis="y", color=HAIR, lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("blur radius, arcminutes (lower is sharper)")
    axes[0].legend(frameon=False, loc="upper left", fontsize=10.5)
    fig.subplots_adjust(wspace=0.08)
    fig.savefig(os.path.join(OUT, "optics-sharpness.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


def coverage():
    """What each layout shows, drawn in degrees around straight ahead."""
    def box(f, half=(5.568, 3.132), circle=5.5):
        """Outline of the picture one IMX585 sees through a lens of focal length f that fills an 11 mm circle."""
        a = np.linspace(0, 2 * np.pi, 721)
        r = np.minimum(circle, np.minimum(half[0] / np.maximum(np.abs(np.cos(a)), 1e-9), half[1] / np.maximum(np.abs(np.sin(a)), 1e-9)))
        x, y = r * np.cos(a) / f, r * np.sin(a) / f
        return np.degrees(np.arctan(x)), np.degrees(np.arctan(y))
    def board_lens(c, half=(5.568, 3.132)):
        """The same for one of the two f/1.0 lenses, as their maker's data sheets draw them (lens.py), and as far as the eyepiece shows it."""
        a = np.linspace(0, 2 * np.pi, 721)
        r = np.minimum(half[0] / np.maximum(np.abs(np.cos(a)), 1e-9), half[1] / np.maximum(np.abs(np.sin(a)), 1e-9))
        r = np.minimum(np.minimum(c.angle(r), 36), HIGH / np.maximum(np.abs(np.sin(a)), 1e-9))
        return r * np.cos(a), r * np.sin(a)
    turn = np.linspace(0, 2 * np.pi, 361)
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 5.0), sharey=True)
    now = (np.array([-19.2, 19.2, 19.2, -19.2, -19.2]), np.array([-14.8, -14.8, 14.8, 14.8, -14.8]))
    axes[2].plot(*board_lens(SHORT), color=BLUE, lw=1.5, dashes=(1.2, 1.6), zorder=3)
    for ax, title, sub, view, lens_r in (
            (axes[0], "First tubes: 38° x 30°", "12 mm camera lens, 3/4 of the sensor's width", now, None),
            (axes[1], "Same tubes, whole sensor: 49° x 29°", "12 mm camera lens, wider eyepiece", box(12.0), 25),
            (axes[2], "Wide pancake goggle: 72° x 45°", f"{LONG.focal} mm f/1.0 camera lens. Dotted: {SHORT.focal} mm, 72° x 50°", board_lens(LONG), 36)):
        if lens_r:
            ax.fill(lens_r * np.cos(turn), lens_r * np.sin(turn), fc="#f4f4f4", ec="none", zorder=1)
        ax.plot(20 * np.cos(turn), 20 * np.sin(turn), color=SOFT, lw=1.5, dashes=(4, 2.7), zorder=4)
        ax.fill(*view, fc=BLUE, alpha=0.16, ec="none", zorder=2)
        ax.plot(*view, color=BLUE, lw=2, zorder=3)
        ax.plot([-25, 25, 25, -25, -25], [-20, -20, 20, 20, -20], color=ORANGE, lw=2, zorder=3)
        ax.set(xlim=(-38, 38), ylim=(-38, 38), aspect="equal", xticks=[-30, -15, 0, 15, 30], yticks=[-30, -15, 0, 15, 30])
        ax.grid(color=HAIR, lw=0.7)
        ax.set_axisbelow(True)
        ax.xaxis.set_major_formatter("{x:.0f}°"), ax.yaxis.set_major_formatter("{x:.0f}°")
        ax.set_title(title, pad=24)
        ax.text(0, 1.025, sub, transform=ax.transAxes, color=SOFT, fontsize=10.5)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(fc="#cfe1f8", ec=BLUE, lw=2, label="low-light picture"), Line2D([], [], color=ORANGE, lw=2, label="thermal picture (Boson+ 640, 50° lens)"),
                        Line2D([], [], color=SOFT, lw=1.5, dashes=(4, 2.7), label="40° circle of a normal night vision tube"),
                        Patch(fc="#f4f4f4", ec=HAIR, label="what the eyepiece can show")],
               loc="lower center", ncol=4, frameon=False, fontsize=10.5, bbox_to_anchor=(0.5, -0.05))
    fig.subplots_adjust(wspace=0.06)
    fig.savefig(os.path.join(OUT, "optics-coverage.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        globals()[name]()
