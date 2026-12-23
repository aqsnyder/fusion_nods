"""The infrared light: does it cover the picture, how far does it reach, and is it safe to look at?

    python3 illuminator.py                 # prints the table, draws docs/assets/img/optics-illuminator.png
    python3 illuminator.py --check         # prints the table only

Everything is worked out from the numbers in the block below. The LED's come from the ams OSRAM SFH 4715B datasheet, the
spot lens from the seller's table for a Carclo 10412 on an Oslon LED, the camera's are estimates marked [E].
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- inputs
CURRENT = 0.90             # A per channel, set by board F
LED_INTENSITY = 0.580      # W/sr on axis at 1 A
LED_POWER = 1.05           # W of light at 1 A
LED_HALF = 40.0            # degrees off axis where the intensity has halved
LED_VOLTS = 1.55           # at 1 A
FLOOD_LEDS = 2             # in series, no lens
SPOT_GAIN = 8.6            # W/sr per W of light: 8.6 cd/lm for this lens on an 80 degree Oslon
SPOT_FWHM = 18.5           # degrees
SPOT_LENS = 10.0           # mm, diameter
WINDOW = 0.92              # through an uncoated window

VIEW = (36.0, 24.7)        # half the picture, across and down, degrees: 72 degree circle cut by the sensor's height
THERMAL = (25.0, 20.0)

F_NUMBER = 1.0
LENS_T = 0.80              # [E]
PIXEL = 5.8e-6             # m, 2 x 2 pixels of the IMX585 added together
QE = 0.40                  # [E] at 850 nm
PICTURE = 1 / 60           # s from one to the next
EXPOSURE = 16e-3           # s
READ = 1.4                 # electrons, after adding four pixels of 0.7 each: ZWO's figure for a camera with this sensor
TARGET = 0.30              # reflectance [E]

EXEMPT_IR, RG1_IR = 100.0, 570.0     # W/m2 at the eye, IEC 62471, for 1000 s and 100 s
RETINA = 6000.0                      # W/m2/sr times the source's size in radians, burn weighted
NEAR = 0.2                           # m, the distance the standard measures at


def flood(angle):
    n = np.log(0.5) / np.log(np.cos(np.radians(LED_HALF)))
    return FLOOD_LEDS * CURRENT * LED_INTENSITY * WINDOW * np.cos(np.radians(angle)) ** n


def spot(angle):
    return CURRENT * LED_POWER * SPOT_GAIN * WINDOW * 0.5 ** ((2 * np.asarray(angle) / SPOT_FWHM) ** 2)


def electrons(intensity, distance):
    """Signal per binned pixel and frame from a grey target facing the goggle."""
    scene = intensity / distance ** 2 * TARGET / np.pi
    sensor = scene * np.pi * LENS_T / (4 * F_NUMBER ** 2)
    return sensor * PIXEL ** 2 * EXPOSURE * QE / 2.34e-19


def clarity(signal):
    return signal / np.sqrt(signal + READ ** 2)


def reach(intensity, wanted):
    d = np.geomspace(1, 2000, 20000)
    return d[clarity(electrons(intensity, d)) >= wanted].max()


def table():
    print(f"flood: {float(flood(0)):.2f} W/sr ahead; sides and corners {float(flood(VIEW[0]) / flood(0)):.0%}, "
          f"top and bottom {float(flood(VIEW[1]) / flood(0)):.0%}")
    print(f"spot:  {float(spot(0)):.2f} W/sr ahead, half at {SPOT_FWHM / 2:.1f} degrees off axis")
    for name, i in (("flood, ahead", flood(0)), ("flood, picture's edge", flood(VIEW[0])), ("flood at 1/10 power", flood(0) / 10), ("spot, ahead", spot(0)), ("both, ahead", flood(0) + spot(0))):
        print(f"  {name:22} clear (signal 5x noise) to {reach(i, 5):4.0f} m, just visible (2x) to {reach(i, 2):4.0f} m")
    power = CURRENT * LED_VOLTS
    print(f"power into the LEDs: flood {FLOOD_LEDS * power:.1f} W, spot {power:.1f} W, before the drivers' loss")
    burn = 10 ** ((700 - 858) / 500)
    for name, i, size in (("flood", flood(0), 1.5), ("spot", spot(0), SPOT_LENS)):
        eye = i / NEAR ** 2
        radiance = burn * i / (np.pi / 4 * (size * 1e-3) ** 2) / (FLOOD_LEDS if name == "flood" else 1)
        limit = RETINA / np.clip(size * 1e-3 / NEAR, 0.011, 0.1)
        group = "exempt" if eye <= EXEMPT_IR else "risk group 1" if eye <= RG1_IR else "above risk group 1"
        print(f"{name}: {eye:.0f} W/m2 at 0.2 m, {group}; exempt beyond {np.sqrt(i / EXEMPT_IR):.2f} m; retina {radiance / limit:.0%} of its limit")
    both = (flood(0) + spot(0)) / NEAR ** 2
    print(f"both: {both:.0f} W/m2 at 0.2 m, {'risk group 1' if EXEMPT_IR < both <= RG1_IR else 'check'}; exempt beyond {np.sqrt((flood(0) + spot(0)) / EXEMPT_IR):.2f} m")


def figure():
    import figures as F
    plt = F.plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Polygon
    from matplotlib.patheffects import withStroke
    ramp = LinearSegmentedColormap.from_list("light", ["#0c1a2c", "#123f73", F.BLUE, "#9cc4f3", "#eef5fd"])    # unlit is dark
    x, y = np.meshgrid(np.linspace(-38, 38, 381), np.linspace(-30, 30, 301))
    off = np.hypot(x, y)
    turn = np.linspace(0, 2 * np.pi, 721)
    edge = np.minimum(VIEW[0], VIEW[1] / np.maximum(np.abs(np.sin(turn)), 1e-9))
    halo = [withStroke(linewidth=2.4, foreground=F.PAGE)]
    fig = plt.figure(figsize=(15.2, 4.9))
    grid = fig.add_gridspec(1, 3, width_ratios=(1, 1, 1.05), wspace=0.16)
    old = 0.5 ** ((2 * off / 37.0) ** 2)
    for k, (title, sub, i, levels) in enumerate((("Before: one LED behind a 37° lens", "the sides of the wide picture stay dark", old, (0.1, 0.25, 0.5, 0.75)),
                                         ("Now: two bare LEDs", f"{float(flood(VIEW[0]) / flood(0)):.0%} at the sides and corners, {float(flood(VIEW[1]) / flood(0)):.0%} at top and bottom", flood(off) / flood(0), (0.6, 0.75, 0.9)))):
        ax = fig.add_subplot(grid[k])
        picture = Polygon(np.c_[edge * np.cos(turn), edge * np.sin(turn)], fc="none", ec="none", transform=ax.transData)
        ax.add_patch(picture)
        ax.imshow(i, extent=(-38, 38, -30, 30), origin="lower", cmap=ramp, vmin=0, vmax=1).set_clip_path(picture)
        c = ax.contour(x, y, i, levels=levels, colors=F.INK, linewidths=0.9)
        c.set_clip_path(picture), c.set_path_effects(halo)
        for v in levels:                            # how bright each line is, on the horizontal axis
            ax.text(np.interp(-v, -i[150, 190:], x[150, 190:]), 0, f"{v:.0%}", fontsize=9.5, ha="center", va="center", path_effects=halo)
        ax.plot([-25, 25, 25, -25, -25], [-20, -20, 20, 20, -20], color=F.ORANGE, lw=1.8)
        ax.text(-24.0, 18.6, "thermal picture", fontsize=9.5, va="top", path_effects=halo)
        ax.set(xticks=(-30, -15, 0, 15, 30), yticks=(-20, 0, 20), xlim=(-38, 38), ylim=(-28, 28))
        ax.xaxis.set_major_formatter("{x:.0f}°"), ax.yaxis.set_major_formatter("{x:.0f}°")
        ax.set_title(title, pad=22)
        ax.text(0, 1.03, sub, transform=ax.transAxes, color=F.SOFT, fontsize=10.5)
    ax = fig.add_subplot(grid[2])
    d = np.geomspace(5, 300, 300)
    for name, i, colour, at in (("spot", spot(0), F.ORANGE, 210), ("flood", flood(0), F.BLUE, 90), ("flood at 1/10", flood(0) / 10, F.AQUA, 30)):
        ax.plot(d, clarity(electrons(i, d)), color=colour, lw=2)
        ax.text(at, float(clarity(electrons(i, at))) * 1.16, name, color=F.INK, fontsize=10.5, ha="left", va="bottom")
    ax.axhline(5, color=F.SOFT, lw=1, dashes=(4, 2.7)), ax.text(5.2, 5.25, "clear", color=F.SOFT, fontsize=10)
    ax.axhline(2, color=F.SOFT, lw=1, dashes=(4, 2.7)), ax.text(5.2, 2.1, "just visible", color=F.SOFT, fontsize=10)
    ax.set(xscale="log", yscale="log", xlim=(5, 300), ylim=(1, 60), xlabel="distance to a grey target, straight ahead")
    ax.set_xticks((5, 10, 30, 100, 300), ("5 m", "10 m", "30 m", "100 m", "300 m")), ax.set_yticks((1, 2, 5, 10, 20, 50), ("1", "2", "5", "10", "20", "50"))
    ax.minorticks_off(), ax.grid(color=F.HAIR, lw=0.7), ax.set_axisbelow(True)
    ax.set_title("How far it reaches with no other light", pad=22)
    ax.text(0, 1.03, "signal divided by noise, one frame, estimated", transform=ax.transAxes, color=F.SOFT, fontsize=10.5)
    fig.savefig(os.path.join(F.OUT, "optics-illuminator.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


if __name__ == "__main__":
    table()
    if "--check" not in sys.argv:
        figure()
