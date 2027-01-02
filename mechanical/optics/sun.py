"""What the sun does when it shines into an eyepiece onto its screen, and through a camera's lens onto the image sensor.

    python3 sun.py          # results/sun.json and docs/assets/img/optics-sun.png, half a minute
    python3 sun.py --test   # the same sum for a camera's viewfinder and a headset with one plain lens, which the sun is known to burn

An eyepiece is traced backwards here anyway, from the eye to the screen: that is the sun's way. The rays start all over the front lens, from every point
of the sun's disc, and what lands in each square of 0.01 mm is counted. Then the heat flows through the layers of the screen into its silicon.
Where the numbers come from: README.md.
"""
import json
import pathlib
import sys

import numpy as np

import designs
import lens
import trace as T

HERE = pathlib.Path(__file__).resolve().parent
SUN, DISC, HOUR = 1000.0, np.radians(0.533 / 2), 15.0   # W/m2 on a face that looks straight at it, on a clear day; half of its width; degrees that it wanders in an hour
VISIBLE, INFRARED = 0.43, 0.45                          # shares of that from 400 to 700 nm, and above
WAVES = (0.48, 0.55, 0.62)
# A folded lens lets an eighth of light that isn't polarised through at most: half is lost at the polariser, half at the half mirror, and half of the rest when it comes to the
# mirror again. The films take a fifth of that. They aren't made for infrared light, so how much of it gets through isn't known: at the worst as much
FOLDED = 0.125 * 0.8
PLAIN = 0.85                                            # what a lens without films lets through
DIOPTRE = 0.23                                          # mm that the lenses move for one
CELL, SIZE = 0.01, 1024                                 # mm, and squares along each side
# The layers of a screen on silicon, from the light's side: um and W/mK
GLASS, GLUE, FILTER, SEALED, ORGANIC, WIRING, SILICON = (500, 1.1), (10, 0.2), (2.0, 0.2), (1.0, 0.15), (0.3, 0.2), (6.0, 1.3), (500, 120)
BEHIND = 1e-4                                           # m2K/W behind the silicon


def resists(k, layers, end):
    """What layers hold against heat that varies over their face with k, 1/m: K for each W/m2. end: the same for what lies behind them."""
    for um, w in reversed(layers):
        own, x = 1 / (w * k), np.tanh(k * um * 1e-6)
        end = own * (end + own * x) / (own + end * x)
    return end


def warms(flux, above, below, deeper=0):
    """How much warmer than the silicon's back it gets where flux is taken up, W/m2 in squares of CELL, or so many layers deeper: K."""
    f = np.fft.fftfreq(len(flux), CELL * 1e-3) * 2 * np.pi
    k = np.maximum(np.hypot(f[:, None], f[None]), 10.0)
    t = np.fft.fft2(flux) / (1 / resists(k, above, 0.1) + 1 / resists(k, below, BEHIND))
    for i in range(deeper):
        (um, w), behind = below[i], resists(k, below[i + 1:], BEHIND)
        x = np.minimum(k * um * 1e-6, 50)
        t = t * behind / (behind * np.cosh(x) + np.sinh(x) / (w * k))
    return np.fft.ifft2(t).real


def screen(suns, through):
    """How much warmer a screen on silicon gets where the light falls, K. suns: times plain sunlight, in squares of CELL, of which the lens lets a share through."""
    flux, layers = suns * SUN * through, [FILTER, SEALED, ORGANIC, WIRING, SILICON]
    filters, organic = (warms(flux * VISIBLE, [GLASS, GLUE], layers, deeper) for deeper in (0, 2))
    infrared = warms(flux * INFRARED, [GLASS, GLUE] + layers[:3], layers[3:])           # that goes through the filters, and the metal below takes it up
    return {"colour filters, K": round(float(filters.max()), 1), "light-giving layers, K": round(float(organic.max()), 1),
            "colour filters if infrared light gets through as well, K": round(float((filters + infrared).max()), 1)}


def disc(mm, suns):
    """The sun's picture through a lens without faults."""
    r = (np.arange(SIZE) - SIZE / 2 + 0.5) * CELL
    return suns * np.clip((mm / 2 - np.hypot(r[:, None], r[None])) / CELL + 0.5, 0, 1)


class Eyepiece:
    def __init__(self, name="pancake-21"):
        self.d = designs.load(name)
        self.sys, self.media, self.mirrors = designs.arrays(self.d)
        self.clear = np.array([self.d["surfaces"][j]["semi"] for j, *_ in designs.steps(self.d)])

    def land(self, deg, dioptres, n, waves=WAVES):
        """Where the sun's rays meet the screen when it stands deg off the axis, mm, and how many mm2 of its light each one stands for."""
        rng, out = np.random.default_rng(1), []
        relief, front, lean = self.d["eye_relief"], self.clear[0], np.radians(deg)
        for wave in waves:
            (r, q), (a, b) = np.sqrt(rng.random((2, n))) * [[front], [DISC]], 2 * np.pi * rng.random((2, n))
            tx, ty = q * np.cos(b) / np.cos(lean), np.tan(lean) + q * np.sin(b) / np.cos(lean) ** 2
            m = 1 / np.sqrt(1 + tx ** 2 + ty ** 2)
            index = np.array([np.full(n, T.index(medium, wave)[0]) for medium in self.media])
            moved = dict(self.sys, t=self.sys["t"] + DIOPTRE * dioptres * (np.arange(self.sys["t"].shape[1]) == self.sys["t"].shape[1] - 1))
            with np.errstate(all="ignore"):
                x, y, _, bad, high = T.trace(moved, r * np.cos(a) - tx * relief, r * np.sin(a) - ty * relief, tx * m, ty * m, m, index, mirror=self.mirrors, keep=True)
                ok = (bad[0] < 1e-6) & np.all(np.array([h[0] for h in high]) <= self.clear[:, None], 0)
            out.append((x[0][ok], y[0][ok]))
        x, y = (np.concatenate(q) for q in zip(*out))
        return x, y, np.pi * front ** 2 * np.cos(lean) / n / len(waves)

    def hottest(self, deg, dioptres):
        x, y, area = self.land(deg, dioptres, 60000, WAVES[1:2])
        return float(np.histogram2d(x, y, bins=[np.arange(-13, 13.01, 0.04)] * 2)[0].max() * area / 0.04 ** 2)

    def spot(self, deg, dioptres):
        """Times plain sunlight in squares round the hottest place, how much of the sun's light lands in all, mm2, and how fast the spot wanders, mm/s."""
        x, y, area = self.land(deg, dioptres, 600000)
        rough, xe, ye = np.histogram2d(x, y, bins=[np.arange(-13, 13.01, 0.05)] * 2)
        i, j = np.unravel_index(rough.argmax(), rough.shape)
        edges = (np.arange(SIZE + 1) - SIZE / 2) * CELL
        suns = np.histogram2d(x - xe[i] - 0.025, y - ye[j] - 0.025, bins=[edges] * 2)[0] * area / CELL ** 2
        a, b = (np.median(self.land(deg + q, dioptres, 20000, WAVES[1:2])[1]) for q in (-1, 1))
        return suns, len(x) * area, float(b - a) / 2 * HOUR / 3600


def lasts(suns, through, speed):
    """While the spot wanders over a place: how long that takes, minutes, and how many hours of plain sunshine that place gets."""
    line = max(suns.sum(0).max(), suns.sum(1).max()) * CELL
    return {"it wanders on after, minutes": round(line / suns.max() / speed / 60, 1), "hours of sunshine in that time": round(line * through / speed / 3600)}


def eyepiece(e):
    by = {f"{d:+d}": [round(e.hottest(deg, d)) for deg in range(0, 41, 10)] for d in range(-4, 3)}
    _, deg, d = max((v, deg, int(d)) for d, row in by.items() for v, deg in zip(row, range(0, 41, 10)))
    suns, lands, speed = e.spot(deg, d)
    return suns, {"times plain sunlight before the films, by dioptres, 0 to 40 degrees off the axis": by,
                  "worst": {"dioptres": d, "degrees off the axis": deg, "sun on the front lens, W": round(np.pi * e.clear[0] ** 2 * SUN * 1e-6, 2), "of that on the screen, W": round(lands * SUN * FOLDED * 1e-6, 2),
                            "times plain sunlight": round(float(suns.max()) * FOLDED)} | screen(suns, FOLDED) | lasts(suns, FOLDED, speed)}


def camera(c, f_number=1.0, resin=(3, 0.2), thin=(4, 100), wiring=(10, 1.3)):
    """The sensor under our own lens. The light is taken up in a few um of silicon, which stand on the wiring of the chip and of a second one below."""
    mm = 2 * c.focal * np.tan(DISC)
    suns = disc(mm, (c.focal / f_number / mm) ** 2)
    return {"sun's picture, mm": round(mm, 3), "times plain sunlight": round(float(suns.max()) * PLAIN), "mW": round(suns.sum() * CELL ** 2 * SUN * PLAIN * 1e-3),
            "silicon, K": round(float(warms(suns * SUN * PLAIN, [resin], [thin, wiring, (400, 120)]).max()))}


def burnt():
    """Two that the sun burns, by what their users write (README.md)."""
    out = {}
    for name, focal, wide, good in (("a camera's viewfinder, screen on silicon", 18.8, 16, 1), ("a headset with a plain lens, screen on glass", 40, 40, 0.2)):
        mm = 2 * focal * np.tan(DISC)
        suns = disc(mm, good * (wide / mm) ** 2)
        warm = screen(suns, PLAIN) if "silicon" in name else {"polariser, K": round(float(warms(suns * SUN * PLAIN * 0.6, [(60, 0.2)], [(100, 0.2), (500, 1.1), (500, 1.1)]).max()))}
        out[name] = {"times plain sunlight": round(float(suns.max()) * PLAIN)} | warm | lasts(suns, PLAIN, focal * np.radians(HOUR) / 3600)
    return out


def draw(e, suns, worst):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, LogNorm

    import check
    import figures as F
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.6, 5.4), gridspec_kw=dict(width_ratios=[1.45, 1], wspace=0.06))
    tan, relief, t = np.tan(np.radians(20)), e.d["eye_relief"], check.Tracer(e.d)
    y0 = np.linspace(-17.6, 17.6, 23) - tan * relief
    _, lands, ok = t.launch(0 * y0, y0, tan, 0.55)
    ok = ok & (np.abs(lands) < 9.2)
    z, y = np.vstack([0 * y0, t.path[2]])[:, ok], np.vstack([y0, t.path[1]])[:, ok]
    a.plot(z, y, color=F.ORANGE, lw=0.9, alpha=0.9, zorder=3, solid_joinstyle="round")
    end = F.lens(a, e.d, relief)
    a.plot([end + 0.5] * 2, [-9.2, 9.2], color=F.INK, lw=4.5, solid_capstyle="butt", zorder=5)
    a.text(end + 2.2, 0, "screen", rotation=90, va="center", fontsize=11, color=F.SOFT)
    a.text(1.5, -27.5, "the sun, from the eye's side", fontsize=11, color=F.SOFT)
    a.set(xlim=(-1, 46), ylim=(-29, 20), aspect="equal")
    a.axis("off")
    half = 40
    part = suns[SIZE // 2 - half:SIZE // 2 + half, SIZE // 2 - half:SIZE // 2 + half] * FOLDED
    shown = b.imshow(np.maximum(part, 1), norm=LogNorm(1, 2000), extent=[-half * CELL, half * CELL] * 2, origin="lower",
                     cmap=LinearSegmentedColormap.from_list("sun", ["#ffffff", "#fbd9c4", F.ORANGE, "#7a2b08", "#2b0f03"]))
    b.plot([0.12, 0.32], [-0.35, -0.35], color=F.INK, lw=2.5, solid_capstyle="butt")
    b.text(0.22, -0.335, "0.2 mm", ha="center", va="bottom", fontsize=11)
    b.set(xticks=[], yticks=[])
    for side in b.spines.values():
        side.set(visible=True, color=F.HAIR)
    fig.canvas.draw()
    top = b.get_position().y1
    for ax, title, below in ((a, "The sun looks into an eyepiece", "It takes the way of the screen's light backwards, folded twice"),
                             (b, f"What lands on the screen, {worst['degrees off the axis']}° off the axis", "Times plain sunlight, behind the films")):
        x = ax.get_position().x0
        fig.text(x, top + 0.075, title, fontsize=13.5, fontweight="bold", va="bottom")
        fig.text(x, top + 0.022, below, fontsize=11, color=F.SOFT, va="bottom")
    bar = fig.colorbar(shown, ax=b, fraction=0.046, pad=0.03, ticks=[1, 10, 100, 1000])
    bar.ax.set_yticklabels(["1", "10", "100", "1000"])
    bar.outline.set_visible(False)
    fig.savefig(HERE.parents[1] / "docs/assets/img/optics-sun.png", dpi=170, bbox_inches="tight", pad_inches=0.2)


def main():
    if "--test" in sys.argv:
        print(json.dumps(burnt(), indent=1))
        return
    e = Eyepiece()
    suns, found = eyepiece(e)
    out = {"eyepiece": found, "a pancake like those on sale": eyepiece(Eyepiece("pancake-12"))[1], "cameras": {c.name: camera(c) for c in lens.LENSES}, "known to burn": burnt()}
    (HERE / "results/sun.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    draw(e, suns, found["worst"])


if __name__ == "__main__":
    main()
