"""The eyepiece that can be bought ready-made, by its maker's data sheet, beside our own lens and an image tube: how much contrast is left in fine stripes.

    python3 readymade.py            # writes results/readymade.json, draws docs/assets/img/optics-readymade.png
    python3 readymade.py --check    # whether both still belong to the designs and to this program

The sheet gives the contrast of 30 line pairs per millimetre on the screen, in the middle and in two rings around it. How fine that is for the eye, `pancake-12` tells: it was
drawn to the makers' figures, and its picture is as large as theirs within 2 %. Our lens is traced at the same fineness, with one setting of the ring for the whole picture and a
pupil of 4 mm. A tube's contrast comes from a tube maker's sheet and is turned into the same measure by the lens before it.

The letter chart needs the contrast at every fineness. For our lens that is traced and for the tube two points and its limit are known. The ready-made one is taken to blur
like a bell curve that agrees with its sheet in the middle. That is an estimate: if a part of what it loses is a veil over the whole picture, its letters are sharper, but greyer.
"""
import hashlib
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

import check
import designs
from figures import AQUA, BLUE, HAIR, INK, ORANGE, OUT, SOFT

HERE = os.path.dirname(os.path.abspath(__file__))
RECORD, PICTURE = os.path.join(HERE, "results/readymade.json"), os.path.join(OUT, "optics-readymade.png")
OURS, THEIRS, PUPIL = "pancake-21", "pancake-12", 4.0

# DisplayModule DMGXX0103QDNA (SeeYA SY103WAG01), https://cdn.shopify.com/s/files/1/0264/7629/files/DMGXX0103QDNA_Datasheet.pdf, section 2, ring at -1 dioptre:
# degrees from the middle: contrast on average over the spots of that ring, and in the worst of them
SHEET, LINES = {0.0: (0.29, 0.26), 22.5: (0.20, 0.15), 27.0: (0.18, 0.15)}, 30
# A tube of the AN/PVS-31A's kind, MX-11769: https://www.agmglobalvision.com/image/catalog/product-pdf-doc/1770124973_AGM-Gen3-Inverted-11769-IIT-L1-FOM1800_Datasheet_250925.pdf
# line pairs per mm: contrast at the least. At its limit, 64, an eye still makes out about 3 %. Before it sits a lens of 26 mm, and it shows 40 degrees
TUBE, BEHIND, WIDE = {15: 0.61, 25: 0.38, 64: 0.03}, 26.0, 20.0
CHART, LETTERS, SHARP = (200, 100, 60, 40, 30), ("KN", "HZRS", "DVRSN", "CZHOKR", "SNRDVCH"), 240     # rows by how well an eye has to see (20/…), and pixels of the drawing for a degree


def scale(t, deg):
    """mm on the screen for a degree at the eye: away from the middle, and around it."""
    e = 0.05
    y = [t.launch([0.0], [0.0], np.tan(np.radians(deg + q)), 0.533)[1][0] for q in (-e, e)]
    x = t.launch([0.0], [0.0], np.tan(np.radians(deg)), 0.533, tx=np.tan(np.radians(e)))[0][0]
    return (y[1] - y[0]) / (2 * e), x / (e * np.cos(np.radians(deg)))


def kept(t, deg, fine):
    """Contrast that a lens leaves in stripes of `fine` line pairs per degree that run around the middle, and in those that run away from it."""
    return [float(v) for v in next(iter(check.look(t, deg, eye=PUPIL, freqs=(fine,))["contrast"].values()))]


def main():
    ours, theirs = (check.Tracer(check.focused(designs.load(n))) for n in (OURS, THEIRS))
    fine = {a: [round(float(LINES * s), 2) for s in scale(theirs, a)] for a in SHEET}                # line pairs per degree that the sheet means
    middle = fine[0.0][0]
    out = {"made_with": stamp(), "line_pairs_per_degree": {"%g" % a: v for a, v in fine.items()},
           "ready_made_by_its_sheet": {"%g" % a: list(v) for a, v in SHEET.items()},
           "ours_at_the_same_fineness": {"%g" % a: [kept(ours, a, fine[a][0])[0], kept(ours, a, fine[a][1])[1]] for a in SHEET},
           "pancake_12_at_the_same_fineness": {"%g" % a: [kept(theirs, a, fine[a][0])[0], kept(theirs, a, fine[a][1])[1]] for a in SHEET},
           "ours_by_angle": {str(a): kept(ours, a, middle) for a in range(0, 37, 2)},
           "ours_by_fineness_in_the_middle": {str(f): round(float(np.mean(kept(ours, 0, f))), 2) for f in range(2, 21, 2)},
           "tube": {"%g" % round(n * BEHIND * np.tan(np.radians(1)), 1): v for n, v in TUBE.items()}}
    bell = -np.log(SHEET[0.0][0]) / middle ** 2
    out["ready_made_as_a_bell_curve"] = {"blur_arcmin_each_way": round(60 * float(np.sqrt(bell / 2)) / np.pi, 2), "5_percent_left_at_line_pairs_per_degree": round(float(np.sqrt(np.log(20) / bell)), 1)}
    return out, bell


def chart():
    """Dark letters on a light ground, 1 is white."""
    font = font_manager.findfont(font_manager.FontProperties(family="Liberation Sans", weight="bold"))
    wide, high, gap = round(1.9 * SHARP), round(2.56 * SHARP), 0.14 * SHARP
    im = Image.new("L", (wide, high), 255)
    d, y = ImageDraw.Draw(im), gap
    for row, text in zip(CHART, LETTERS):
        tall = 5 * row / 20 / 60 * SHARP                                    # a letter for 20/20 is five arcminutes high
        f = ImageFont.truetype(font, round(tall / 0.729))                   # of this typeface's size a capital takes 0.729
        step = wide / len(text)
        for i, c in enumerate(text):
            d.text(((i + 0.5) * step, y + tall), c, font=f, fill=0, anchor="ms")
        y += tall + gap
    return np.asarray(im, float) / 255


def through(picture, curve, per_degree=None):
    """What is left of a picture: first the screen's pixels, if there are any, then the contrast at each fineness."""
    if per_degree:
        n = [round(s / SHARP * per_degree) for s in picture.shape]
        small = Image.fromarray(np.uint8(picture * 255)).resize(n[::-1], Image.BOX)
        picture = np.asarray(small.resize(picture.shape[::-1], Image.NEAREST), float) / 255
    edge = SHARP // 4
    picture = np.pad(picture, edge, constant_values=1)                      # or the lower row would show through at the top
    fine = np.hypot(*np.meshgrid(*(np.fft.fftfreq(s, 1 / SHARP) for s in picture.shape), indexing="ij"))
    return np.clip(np.fft.ifft2(np.fft.fft2(picture) * curve(fine)).real, 0, 1)[edge:-edge, edge:-edge]


def draw(r, bell):
    wide, high = 12.6, 4.5
    fig = plt.figure(figsize=(wide, high))
    ax = fig.add_axes((0.052, 0.135, 0.385, 0.735))
    a = np.array([int(k) for k in r["ours_by_angle"]])
    both = 100 * np.array(list(r["ours_by_angle"].values()))
    ax.fill_between(a, both.min(1), both.max(1), color=BLUE, alpha=0.2, lw=0)
    ax.plot(a, both.mean(1), color=BLUE, lw=2)
    ax.plot([0, WIDE], [100 * TUBE[15]] * 2, color=AQUA, lw=2)
    for deg, (mean, least) in SHEET.items():
        ax.plot([deg, deg], [100 * least, 100 * mean], color=ORANGE, lw=6, solid_capstyle="butt", clip_on=False)
        ax.plot(deg, 100 * mean, "o", color=ORANGE, ms=8, mec="white", mew=1.5, clip_on=False, zorder=4)
    ax.set(xlim=(0, 36), ylim=(0, 100), xticks=range(0, 37, 6), yticks=range(0, 101, 20))
    ax.set_xticklabels([f"{v}°" for v in range(0, 37, 6)]), ax.set_yticklabels([f"{v} %" for v in range(0, 101, 20)])
    ax.grid(axis="y", color=HAIR, lw=0.8), ax.set_axisbelow(True), ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("From the middle of the picture")
    ax.text(18.9, 89, "Our custom lens, calculated:\non average, and the stripes' best\nand worst direction", color=INK, va="center")
    ax.text(0.9, 55.5, "An AN/PVS-31A's tube, at least", color=INK, va="center")
    ax.text(1.2, 29, "The ready-made eyepiece, by its\ndata sheet: on average, and in\nthe worst spot", color=INK, va="center")
    fig.text(0.012, 0.955, f"Contrast left in stripes of {r['line_pairs_per_degree']['0'][0]:.1f} line pairs per degree", fontsize=13, weight="bold", va="center")
    fig.text(0.476, 0.955, "Small letters in the middle of the picture", fontsize=13, weight="bold", va="center")
    picture = chart()
    mine = np.array([[0, 1], *((int(k), v) for k, v in r["ours_by_fineness_in_the_middle"].items())], float)
    tube = np.array([[0, 1], *((float(k), v) for k, v in r["tube"].items())])
    last = mine[-1]
    curves = [("An image tube", lambda f: np.where(f <= tube[-1, 0], np.exp(np.interp(f, tube[:, 0], np.log(tube[:, 1]))), 0.0), None),
              ("Our custom lens", lambda f: np.interp(f, mine[:, 0], mine[:, 1]) * np.exp(-np.maximum(f - last[0], 0) / 20), 37),
              ("Ready-made, estimate", lambda f: np.exp(-bell * f ** 2), 31)]
    w = 0.1535
    h = w * wide / high * picture.shape[0] / picture.shape[1]
    low = 0.845 - h
    for i, (name, curve, pixels) in enumerate(curves):
        b = fig.add_axes((0.518 + i * (w + 0.0065), low, w, h))
        b.imshow(through(picture, curve, pixels), cmap="gray", vmin=0, vmax=1, interpolation="nearest", aspect="auto"), b.axis("off")
        b.set_title(name, fontsize=11, weight="normal", color=INK, pad=5)
    y = gap = 0.14 * SHARP
    for row in CHART:
        tall = 5 * row / 20 / 60 * SHARP
        fig.text(0.513, low + h * (1 - (y + tall / 2) / picture.shape[0]), f"20/{row}", ha="right", va="center", color=SOFT, fontsize=10)
        y += tall + gap
    fig.text(0.476, 0.118, f"Each chart is as wide as {100 * 10 * np.tan(np.radians(picture.shape[1] / SHARP)):.0f} cm are at 10 m. Normal sight reads 20/20, letters half as\nhigh as those for 20/40. Only tube, screen and eyepiece count here, not\nthe lens before them, the camera or the grain of the night.",
             color=SOFT, fontsize=10, va="center", linespacing=1.5)
    fig.savefig(PICTURE, dpi=170, metadata={"Software": None})


def stamp():
    h = hashlib.sha256()
    for f in ("readymade.py", "check.py", "designs.py", f"designs/{OURS}.json", f"designs/{THEIRS}.json"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    return h.hexdigest()[:16]


if __name__ == "__main__":
    if "--check" in sys.argv:
        good = json.load(open(RECORD))["made_with"] == stamp() and os.path.exists(PICTURE)
        print("results/readymade.json", "is up to date" if good else "is OLDER than the designs or the program: run readymade.py again")
        sys.exit(not good)
    result, bell = main()
    json.dump(result, open(RECORD, "w"), indent=1)
    draw(result, bell)
    for k, v in result.items():
        print(k, v)
