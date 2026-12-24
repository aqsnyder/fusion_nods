"""Which low-light camera comes closest to the image tubes of an AN/PVS-31A?

    python3 sensors.py              # prints the tables

The night, the ground and the tube are those of night.py. A camera counts by the electrons it makes use of, for the same piece of the scene and
the same time: so many, without any noise of their own, would give as clean a picture. That holds the opening of the lens, the sensor's
response and its noise against each other, whatever the size of the pixels. What the FPGA's noise reduction adds for things that hold still
comes from the simulation, gateware/docs/simulation.json.

Whether such a sum says anything about eyes was tried on real goggles: people of the US Air Force looked at rings with a gap through an F4949C,
in the light of a lamp of 2,856 K (Pinkus and Task 1998, table in https://apps.dtic.mil/sti/pdfs/ADA416335.pdf).
"""
from typing import NamedTuple

import numpy as np

import illuminator as I
import lens
import night as N

# Share of the light that becomes electrons. Fairchild's is read off the curve on its sheet. SiOnyx shows none: it has to lie between the two others [E]
HWK1411 = {380: .30, 400: .45, 450: .65, 500: .75, 550: .80, 600: .80, 650: .79, 700: .76, 750: .71, 800: .65, 850: .57, 900: .48, 940: .39, 1000: .20, 1060: .06, 1100: .01}


class Camera(NamedTuple):
    name: str
    pixel: float                # um
    noise: float                # electrons in each pixel and picture
    response: tuple             # one or two curves: from .. to
    focal: float                # mm
    stop: float
    fine: float                 # pixels per degree
    over: int = 1               # pictures that one exposure lasts, while the head is still


XRB_FOCAL = 1280 * 9.5e-3 / 2 / np.tan(np.radians(65 / 2))          # [E] for a straight-drawing lens, if the 65 degrees are its width
OURS, SHORTER = (Camera(f"IMX585 behind the lens of {c.focal} mm", 5.8, I.READ, (N.SENSOR,), c.focal, I.F_NUMBER, c.fine() / 2) for c in lens.LENSES)
CAMERAS = (
    *(c._replace(name=name or c.name, over=over) for c in (OURS, SHORTER) for name, over in (("", 1), ("  still head, exposed for two pictures", 2), ("  still head, exposed for four", 4))),
    Camera("SiOnyx XRB-1350-S65, its own lens", 9.5, 1.2, (HWK1411, N.SENSOR), XRB_FOCAL, 1.28, 1280 / 65),
    Camera("  if the 65 degrees are its diagonal", 9.5, 1.2, (HWK1411, N.SENSOR), XRB_FOCAL * np.hypot(1280, 1024) / 1280, 1.28, 1280 / 53),
    Camera("Fairchild HWK1411 behind the longer one", 8.0, 0.5, (HWK1411,), N.LENS_F, I.F_NUMBER, lens.LONG.fine() * 2.9 / 8.0))

# Read through an F4949C: light on the chart in mlx, and the smallest gap that three in four answers got right, as 20 / x
READ = ((0.861, 37.5), (1.72, 28.8), (3.44, 27.4), (6.89, 26.2), (13.8, 24.3))
READ_SNR = 21.0                 # [E] signal to noise ratio of that goggle's tubes
WHITE, CONTRAST = 0.85, 0.70    # [E] of the chart, and its contrast by their figures


def electrons(c, response, photons, over=None):
    """In a pixel of a camera and one of its exposures, for light that the scene sends back, given per s, m2 and nm."""
    return np.sum(photons * N.curve(response)) * I.LENS_T / (4 * c.stop ** 2) * (c.pixel * 1e-6) ** 2 * (N.EXPOSURE + ((over or c.over) - 1) * I.PICTURE)


def moving(c, response, photons):
    """How many times as much light the tube makes use of, for whatever moves."""
    s = electrons(c, response, photons)
    return N.through_tube(photons) / N.through_camera(s, c.noise, c.pixel * 1e-6, c.focal, c.over * I.PICTURE)


def still(c, response, photons):
    """The same for what holds still, where noise reduction averages for longer than the eye."""
    one = electrons(c, response, photons, 1)
    return moving(c._replace(over=1), response, photons) / N.steady(one, c.over)


def table():
    print(f"{'how many times as much light an AN/PVS-31A makes use of':58} {'quarter moon':>22} {'clear, no moon':>22} {'clouds, no moon':>22}")
    for c in CAMERAS:
        row = []
        for _, mlx in N.NIGHTS[1:]:
            seen = [N.natural(mlx) * N.curve(g) for g in (N.GRASS, N.EARTH)]
            row.append([f(c, r, p) for f in (moving, still) for p in seen for r in c.response])
        cells = [f"{min(m[:len(m) // 2]):.1f}-{max(m[:len(m) // 2]):.1f} still {min(m[len(m) // 2:]):.1f}-{max(m[len(m) // 2:]):.1f}" for m in row]
        print(f"{c.name:42} {c.fine:3.0f} px/deg, f {c.focal:4.1f} " + " ".join(f"{x:>22}" for x in cells))
    own = [1 + I.READ ** 2 / N.electrons(m, N.GRASS) for _, m in N.NIGHTS[1:]]
    print("of the factor for our camera with the longer lens its own noise makes " + ", ".join(f"{x:.1f}" for x in own) + ", lens and response "
          + ", ".join(f"{N.tube(m, N.GRASS) / x:.1f}" for (_, m), x in zip(N.NIGHTS[1:], own)))
    print("electrons in a pixel and picture, grass: " + "; ".join(
        f"{c.name.strip()}: " + ", ".join(f"{electrons(c, r, N.natural(m) * N.curve(N.GRASS), 1):.2g}" for _, m in N.NIGHTS for r in c.response[:1]) for c in CAMERAS if c.over == 1))


def check():
    """The signal to noise ratio in the gap at which people still read it: the whole gap taken as noise, and with the goggle's own sharpness taken off."""
    print("signal to noise in the smallest gap that people read through an F4949C, by this method; 'just visible' is 2 in night.py")
    best = min(x for _, x in READ) - 2
    for mlx, x in READ:
        light = N.through_tube(N.light(N.glow(2856)) * mlx * WHITE, READ_SNR)
        k = [np.radians(a / 20 / 60) * 2 * CONTRAST / (1 + CONTRAST) * np.sqrt(light * N.EYE) for a in (x, np.sqrt(x ** 2 - best ** 2))]
        print(f"  {mlx:5.2f} mlx, 20/{x:.0f}: {k[1]:.1f} to {k[0]:.1f}")


if __name__ == "__main__":
    table()
    check()
