"""How much light is there at night, and how clean a picture do the low-light cameras make of it?

    python3 night.py                # prints the table, draws docs/assets/img/optics-night.png
    python3 night.py --check        # prints the table only

Light: the brightness of a dark sky in six colours, as measured for the Rubin telescope (https://smtn-002.lsst.io/), taken to be the same all
over the sky. Moonlight as a glowing body of 4,100 K. Camera: peak response and noise of an astronomy camera with the same sensor
(https://us.zwoastro.com/products/asi585mc-mm), lens and exposure as in illuminator.py. What the noise reduction adds comes from the
simulation of the FPGA, gateware/docs/simulation.json. The camera's lens is the longer of the two in lens.py. What a warm sensor adds by itself:
the same maker's measurement (https://www.zwoastro.com/product/asi585mc-mm-pro/), at the temperatures that ../heat/heat.py works out.

For comparison an image tube, by the way its signal to noise ratio is measured: a spot of 0.2 mm, 0.108 mlx of light of 2,856 K, noise
within 10 Hz (https://wydawnictwo.pan.pl/index.php/mms/article/download/1035/848/4096). 33 is what the tubes of an AN/PVS-31A are said
to have at least (https://miltechguy.substack.com/p/first-blog-on-substack).
"""
import json
import os
import sys

import numpy as np

import illuminator as I
import lens

HERE = os.path.dirname(os.path.abspath(__file__))
H, C, K, E = 6.62607e-34, 2.99792e8, 1.380649e-23, 1.602177e-19
W = np.arange(380, 1101.0)              # nm

# ---------------------------------------------------------------- inputs. [E] marks an estimate
SKY = {366: 23.05, 482: 22.25, 622: 21.2, 754: 20.46, 869: 19.61, 971: 18.6}       # magnitudes per square arcsecond, straight up, no moon
MOON = 4100.0                           # K
SENSOR = {380: .45, 400: .60, 450: .78, 500: .87, 550: .91, 600: .90, 650: .85, 700: .77, 750: .66, 800: .53, 850: I.QE, 900: .29, 950: .18, 1000: .09, 1050: .04, 1100: .01}   # [E] but the peak
EXPOSURE = 0.984 * I.PICTURE            # s: all of a picture but a few rows
GRASS = {380: .04, 500: .05, 550: .10, 600: .07, 680: .05, 700: .10, 720: .25, 750: .42, 800: .47, 900: .48, 1100: .47}     # [E] share of the light it sends back
EARTH = {380: .08, 500: .14, 600: .22, 700: .28, 800: .33, 900: .37, 1000: .40, 1100: .42}                                  # [E] dry ground
FLYER = 31300 * 38700 / 3895 / 2.9e-6 ** 2      # Sony's sensitivity: digits per lux and second, electrons and digits at full well, one pixel

TUBE = {380: .02, 450: .10, 500: .20, 550: .28, 600: .36, 650: .40, 700: .42, 750: .42, 800: .40, 830: .36, 850: .30, 880: .13, 900: .05, 920: .01, 930: 0, 1100: 0}      # [E] gallium arsenide, only its shape counts
TUBE_SNR = 33.0
TUBE_F, TUBE_N, TUBE_T = 26.0, 1.2, 0.85        # mm, f-number, [E] transmission
LENS_F = lens.LONG.focal                # mm, of the camera
EYE = 0.1                               # s over which the eye itself averages [E]
DARK = {20: .1245, 30: .512}            # electrons per s that come up in one pixel without any light, by its temperature in °C

NIGHTS = (("full moon, high up", 100.0), ("quarter moon", 10.0), ("clear, no moon", 1.0), ("clouds, no moon", 0.2))      # mlx


def curve(points):
    return np.interp(W, list(points), list(points.values()))


def light(p):
    """Photons per s, m2 and nm for power p per nm, scaled to 1 mlx."""
    seen = 1.019 * np.exp(-285.4 * (W * 1e-3 - 0.559) ** 2)
    return p / (683 * np.sum(p * seen)) * 1e-3 * W * 1e-9 / (H * C)


def glow(kelvin):
    return 1 / W ** 5 / (np.exp(H * C / (W * 1e-9 * K * kelvin)) - 1)


def sky():
    """Power per nm that a dark sky lays on level ground, and how many mlx that is."""
    nm = np.array(list(SKY), float)
    photons = 3631 * 10 ** (-0.4 * np.array(list(SKY.values()))) * 1e-26 / H / (nm * 1e-9) * 1e-9 * (np.degrees(1) * 3600) ** 2 * np.pi
    p = np.exp(np.interp(W, nm, np.log(photons))) * H * C / (W * 1e-9)
    return p, 1e3 * 683 * np.sum(p * 1.019 * np.exp(-285.4 * (W * 1e-3 - 0.559) ** 2))


STARS, STARS_MLX = sky()


def natural(mlx):
    """Photons per s, m2 and nm on the ground: up to 1 mlx from the stars and the glow of the air, what is above it from the moon."""
    return min(mlx, 1) * light(STARS) + max(mlx - 1, 0) * light(glow(MOON))


def electrons(mlx, ground):
    """In a pixel of 2 x 2 and one picture, in the middle of the picture."""
    return np.sum(natural(mlx) * curve(ground) * curve(SENSOR)) * I.LENS_T / (4 * I.F_NUMBER ** 2) * I.PIXEL ** 2 * EXPOSURE


def warmth(celsius):
    """Electrons that come up without any light, in a pixel of 2 x 2 and one picture. Above 30 °C nothing is published: it goes on rising as from 20 to 30 [E]."""
    (cool, few), (warm, more) = [(1 / (t + 273.15), n) for t, n in DARK.items()]
    return 4 * EXPOSURE * more * (more / few) ** ((warm - 1 / (celsius + 273.15)) / (cool - warm))


def through_tube(photons, snr=TUBE_SNR):
    """What the tube makes of light that the scene sends back, given per s, m2 and nm: electrons per s and steradian without any noise of their
    own that would give as clean a picture."""
    shape = curve(TUBE)
    good = snr ** 2 * 2 * 10 / (0.108 * np.pi * 0.1e-3 ** 2) / np.sum(light(glow(2856)) * shape)            # electrons that count, for one of the shape
    return np.sum(photons * shape * good) * TUBE_T / (4 * TUBE_N ** 2) * (TUBE_F * 1e-3) ** 2


def through_camera(s, read=I.READ, pixel=I.PIXEL, focal=LENS_F, time=I.PICTURE):
    """The same for a camera that collects s electrons in a pixel and picture."""
    return s ** 2 / (s + read ** 2) / time / pixel ** 2 * (focal * 1e-3) ** 2


def tube(mlx, ground):
    """How many times as much light the tube makes use of as our cameras, for the same piece of the scene and the same time."""
    return through_tube(natural(mlx) * curve(ground)) / through_camera(electrons(mlx, ground))


def simulated(head="walking", over=1):
    """What the noise reduction makes of a picture when every exposure lasts for so many pictures: electrons in a pixel and picture, error of the
    average, how many times as much light that is worth, and by how much it takes down the square of a single picture's error."""
    path = os.path.join(HERE, "..", "..", "gateware", "docs", "simulation.json")
    runs = [r for r in json.load(open(path))["noise_reduction"]["electrons_off"] if r["head"] == head and r["motion_sensor_off"] < 1]
    one = {r["electrons"]: r["one_picture"] for r in runs if r["exposed_for"] == 1}
    return np.array(sorted((r["electrons"], r["averaged"], r["as_if_light_times"], (one[r["electrons"]] / r["averaged"]) ** 2) for r in runs if r["exposed_for"] == over)).T


def steady(s, over=1):
    """How many times as much light noise reduction is worth as the eye's own averaging, for what holds still. No number where nothing was simulated."""
    e, _, _, times = simulated("walking" if over == 1 else "standing", over)
    return np.interp(np.log(s), np.log(e), times) / (EYE / I.PICTURE) if s < 1.1 * e[-1] else np.nan


def with_noise_reduction(s):
    e, off, *_ = simulated()
    return np.exp(np.interp(np.log(s), np.log(e), np.log(e / off)))


def as_if(clear):
    """Electrons that a single picture would need to be so clear."""
    return (clear ** 2 + np.sqrt(clear ** 4 + 4 * clear ** 2 * I.READ ** 2)) / 2


def table():
    print(f"a dark sky without a moon lays {STARS_MLX:.2f} mlx on the ground")
    print(f"the sensor turns 1 lux of lamp light into {np.sum(light(glow(2856)) * curve(SENSOR)) * 1e3:.1e} electrons per s and m2, by Sony's figure {FLYER:.1e}")
    for name, mlx in NIGHTS:
        s = np.array([electrons(mlx, GRASS), electrons(mlx, EARTH)])
        one = I.clarity(s)
        eye = one * np.sqrt(EYE / I.PICTURE)
        print(f"  {name:20} {mlx:6.1f} mlx: {s.min():5.2f} to {s.max():5.2f} electrons, signal {one.min():4.2f} to {one.max():4.2f} times the noise in one picture, "
              f"{eye.min():.1f} to {eye.max():.1f} as the eye averages them"
              + (f", {with_noise_reduction(s).min():.1f} to {with_noise_reduction(s).max():.1f} with noise reduction" if s.max() <= simulated()[0].max() else ""))
    s = electrons(1, GRASS)
    print(f"in clear starlight noise reduction is worth {as_if(with_noise_reduction(s)) / s:.1f} times the light, the eye's own averaging {as_if(I.clarity(s) * np.sqrt(EYE / I.PICTURE)) / s:.1f}")
    above = json.load(open(os.path.join(HERE, "..", "heat", "results.json")))["K above the air"]["night picture, still air"]["image sensors"]
    for air in (0, 20, 35):
        d = warmth(air + above)
        print(f"  on a night of {air:2} °C the sensor is at {air + above:.0f} °C and adds {d:.2f} electrons to those {s:.1f}, with {100 * (np.sqrt(1 + d / (s + I.READ ** 2)) - 1):.0f} % more noise")
    for name, mlx in NIGHTS[1:]:
        t = [tube(mlx, g) for g in (GRASS, EARTH)]
        still = steady(electrons(mlx, GRASS))
        print(f"  {name:20} an image tube makes use of {min(t):.1f} to {max(t):.1f} times the light, {min(t) / still:.1f} to {max(t) / still:.1f} times for things that hold still")
    for name, i in (("flood", I.flood(0)), ("spot", I.spot(0))):
        d = np.geomspace(20, 2000, 20000)
        print(f"our own light, {name}: clear to {I.reach(i, 5):.0f} m in one picture, to {d[with_noise_reduction(I.electrons(i, d)) >= 5].max():.0f} m with noise reduction")


def figure():
    import figures as F
    plt = F.plt
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    mlx = np.geomspace(0.1, 300, 200)
    s = np.array([electrons(m, GRASS) for m in mlx])
    ax.plot(mlx, I.clarity(s), color=F.BLUE, lw=2)
    ax.plot(mlx, I.clarity(s) * np.sqrt(EYE / I.PICTURE), color=F.AQUA, lw=2)
    e, off, *_ = simulated()
    at = np.interp(e, s, mlx)
    ax.plot(at, e / off, color=F.ORANGE, lw=2, marker="o", ms=8, mec=F.PAGE, mew=1.5)
    ax.text(at[-2] * 0.80, e[-2] / off[-2] * 1.08, "with noise reduction", color=F.INK, fontsize=11, ha="right")
    e, off, *_ = simulated("standing", 4)
    ax.plot(np.interp(e, s, mlx), e / off, color=F.ORANGE, lw=2, dashes=(2.5, 1.5), marker="o", ms=8, mfc=F.PAGE, mec=F.ORANGE, mew=2)
    ax.text(np.interp(e[-1], s, mlx) * 0.86, e[-1] / off[-1] * 1.30, "and longer exposures,\nwhile the head is still", color=F.INK, fontsize=11, ha="right", va="bottom",
            linespacing=1.15, bbox=dict(fc=F.PAGE, ec="none", pad=1))
    for y, name in ((I.clarity(s[-1]) * np.sqrt(EYE / I.PICTURE), "as the eye averages\nsix pictures by itself"), (I.clarity(s[-1]), "one picture")):
        ax.text(mlx[-1] * 1.07, y, name, color=F.INK, fontsize=11, ha="left", va="center")
    for y, name in ((5, "clear"), (2, "just visible")):
        ax.axhline(y, color=F.SOFT, lw=1, dashes=(4, 2.7)), ax.text(0.105, y * 1.05, name, color=F.SOFT, fontsize=10)
    for name, x in NIGHTS:
        ax.axvline(x, color=F.HAIR, lw=1, zorder=0), ax.text(x, 33, name.replace(", ", ",\n"), color=F.SOFT, fontsize=10, ha="center", va="bottom")
    ax.set(xscale="log", yscale="log", xlim=(0.1, 300), ylim=(0.1, 30), xlabel="light on the ground, millilux")
    ax.set_xticks((0.1, 1, 10, 100), ("0.1", "1", "10", "100")), ax.set_yticks((0.1, 0.3, 1, 3, 10, 30), ("0.1", "0.3", "1", "3", "10", "30"))
    ax.minorticks_off(), ax.grid(axis="y", color=F.HAIR, lw=0.7), ax.set_axisbelow(True)
    fig.suptitle("How clean the low-light picture is at night", x=0.125, y=1.06, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.125, 0.995, "signal divided by noise in one pixel of 2 x 2, grass, f/1.0 lens, 60 pictures a second, estimated", color=F.SOFT, fontsize=10.5)
    fig.savefig(os.path.join(F.OUT, "optics-night.png"), dpi=170, bbox_inches="tight", pad_inches=0.2)


if __name__ == "__main__":
    table()
    if "--check" not in sys.argv:
        figure()
