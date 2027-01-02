#!/usr/bin/env python3
"""What the goggle would show of a real camera's night, before there is an FPGA: noise reduction, tone curve and lens map are the FPGA's own, calculated
(../model), and are given the raw pictures of an IMX585 on a Raspberry Pi 5.

    python3 preview.py dark.raw --covered                       # with the lens covered: black level, the camera's own noise, does it have a pattern (Q-87)?
    python3 preview.py night.raw                                # goggle.png: what the eye would see, one.png: the same of a single picture
    python3 preview.py night.raw --card 900,500,60,60 --film    # how much light a grey card gives, and the grain in motion
    python3 preview.py evenings/2027-01-07/02-garden-long-1     # one that outside.py took: it knows the lens and the black level
    python3 preview.py --trial                                  # tries itself out on made-up pictures of which everything is known

The camera stands still, and nothing much moves before it. It adds 2 x 2 pixels, 60 pictures a second, and there are at least 30 of them, in one file or
many: 1928 x 1090 or 1920 x 1080 pixels, by the camera's driver, two bytes for each, no header. How they are taken: README.md.
"""
import argparse
import functools
import json
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "model"), str(HERE.parent / "sim")]
import calm  # noqa: E402
import goggle as g  # noqa: E402
import mend  # noqa: E402
import path  # noqa: E402
import tables  # noqa: E402
from alike import middle  # noqa: E402
from noise import MOST  # noqa: E402  (pictures averaged at most, by how many the camera exposes for)

SIZES = (1928, 1090), (1920, 1080)  # that the camera sends when it adds 2 x 2 pixels: with InnoMaker's driver, and with Kurokesu's
WANTED = " or ".join(f"{cols} x {rows}" for cols, rows in SIZES) + " pixels with two bytes each"
# What the goggle does at night, by firmware/app/light.c and firmware/tools/calibration.py. trial.py compares them
MIDDLE, MOST_LIFT = 90, 24          # brightness, out of 255, to which it brings the mean of a picture, and how far it goes for that
STEPS_MOST = 16                     # of the camera for an electron
NIGHT_FILTER = 64                   # softens the steps between the 2 x 2 pixels
SETTLED = 16                        # pictures until the noise reduction has settled
UNSTEADY = 8                        # pictures after its start until a camera is steady, by Sony's data sheet (docs/low-light.md): they are left out
LIGHT = (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 1000)
MIDDLE_VIEW = 40, 14, 10            # points to a degree, more than the screen has, and degrees to the side and up


def shape(size):
    """Rows, columns and bytes in a row of the pictures in a file of so many bytes. The Raspberry Pi 5 fills its rows up to a multiple of 64."""
    for k in (64, 32, 16, 256, 128, 2):
        for cols, rows in SIZES:
            wide = -(-2 * cols // k) * k
            if size and size % (rows * wide) == 0:
                return rows, cols, wide


class Pictures:
    """The raw pictures of all files, one after the other, cut to the rows and columns that the goggle reads, or with all their rows. turned: the camera stood on its head."""

    def __init__(self, files, rows=None, turned=False):
        self.at, self.rows, self.way = [], rows, -1 if turned else 1
        for f in files:
            size = pathlib.Path(f).stat().st_size
            has = shape(size)
            if not has:
                raise SystemExit(f"{f} doesn't hold whole pictures of {WANTED}. Was it taken with --mode {SIZES[0][0]}:{SIZES[0][1]}:12:U?")
            one = has[0] * has[2]
            self.at += [(f, n * one, has) for n in range(UNSTEADY, size // one)]
        if len(self.at) < 30:
            raise SystemExit(f"{len(self.at)} pictures are too few, at least 30 are needed. The first {UNSTEADY} of each file don't count: the camera isn't steady yet")
        self.up = not any((self._whole(n) & 15).any() for n in (0, len(self) // 2, len(self) - 1))       # the Pi 5 puts the 12 bits at the upper end of the 16
        first, usual = [float(self._whole(n)[::16, ::16].mean()) for n in range(8)], float(self._whole(len(self) // 2)[::16, ::16].mean())
        self.at = self.at[max((n + 1 for n, x in enumerate(first) if abs(x / usual - 1) > 0.02), default=0):]       # those before the camera had its exposure and gain

    def _whole(self, n):
        f, start, (rows, cols, wide) = self.at[n]
        return np.fromfile(f, "<u2", rows * wide // 2, offset=start).reshape(rows, -1)[::self.way, :cols][:, ::self.way]

    def __len__(self):
        return len(self.at)

    def __iter__(self):
        for n in range(len(self)):
            x = self._whole(n)
            x = middle(x, self.rows or len(x), calm.COLS)
            yield x >> 4 if self.up else x


def mean_and_noise(pictures):
    """The mean of each pixel and its variance, from the step between one picture and the next, so that a lamp that slowly gets brighter doesn't count."""
    total, steps, last = 0, 0, None
    for x in pictures:
        x = x.astype(np.float64)
        total = total + x
        if last is not None:
            steps = steps + (x - last) ** 2
        last = x
    return (total / len(pictures)).astype(np.float32), (steps / (2 * len(pictures) - 2)).astype(np.float32)


def usual(noise, pictures):
    """The variance of an ordinary pixel, whatever a few odd ones do: the middle one of all, which lies a little below their mean."""
    return float(np.median(noise)) / (1 - 2 / (9 * 2 * len(pictures) / 3)) ** 3


def camera(mean, noise, black):
    """Steps for an electron, and the camera's own noise in electrons: light comes in single electrons, so its variance grows with it, by just that many steps."""
    light, use = mean - black, mean < 3000
    p = np.pad(light, 2, "edge")
    near = (sum(np.roll(p, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3))[2:-2, 2:-2] - light) / 24            # sorted by its neighbours: by its own mean
    edges = np.unique(np.quantile(near[use], np.linspace(0, 1, 41)))                                                         # noise would sort it, too
    where = np.digitize(near, edges[1:-1])
    x, y, many = [], [], []
    for i in range(len(edges) - 1):
        a = use & (where == i)
        a &= noise < 4 * max(np.median(noise[a]), 1e-3) if a.any() else a       # not what moves, and no pixel that flickers
        if a.sum() > 500:
            x, y, many = [*x, light[a].mean()], [*y, noise[a].mean()], [*many, a.sum()]
    x, y = np.array(x), np.array(y)
    if len(x) < 5 or y.max() < 1.5 * y.min():
        raise SystemExit("All of the picture is about equally bright, so how many steps an electron gives can't be told from its noise. Give --steps and --noise.")
    w = np.sqrt(many) / y
    slope, start = np.linalg.lstsq(np.stack([x, np.ones_like(x)], 1) * w[:, None], y * w, rcond=None)[0]
    return float(slope), float(np.sqrt(max(start, 0)) / slope)


def goggle_with(lens, shorter=0.15):
    """The goggle with one of the two lenses, "long" or "short", or with another one: its focal length in mm, and by which share it draws smaller 36 degrees off."""
    unit = g.Unit((0, 0), 0, 0, 0, 100, g.lens(*g.LENSES[lens]) if lens in g.LENSES else g.lens(float(lens), -shorter))
    tables.choose(unit)
    return unit


def lift(x, black):
    """How many times brighter the goggle makes such a picture, when its light meter has settled."""
    light = np.maximum(x[::4, ::4].astype(np.float32) - black, 0)
    lo, hi = 1.0, float(MOST_LIFT)
    for _ in range(20):
        mid = (lo * hi) ** 0.5
        lo, hi = (mid, hi) if tables.brightness(np.minimum(light * mid, 4095)).mean() < MIDDLE else (lo, mid)
    return lo


class Goggle:
    """One eye of the goggle, from the camera's numbers to what the eye sees."""

    def __init__(self, unit, black, steps, own, exposed_for):
        self.unit, self.black, self.steps, self.over = unit, black, steps, exposed_for
        self.nothing = np.zeros((unit.rows // 2, g.CAM_COLS // 2), np.float32)
        self.reg = calm.longer(calm.settings(steps, own, MOST[exposed_for], lift=0), exposed_for)
        self.bright = 1.0
        self.kept = np.zeros((unit.rows // 2 + 2, calm.COLS), np.uint16)

    @functools.cached_property
    def where(self):
        return path.places(self.unit, 0)

    def meter(self, x):
        """The first bits of brightness come out of the noise reduction, so that nothing is lost in between: firmware/app/light.c, show()."""
        self.bright = lift(x, self.black)
        self.reg["NR_LIFT"] = sum(self.bright >= 2 << i for i in range(3))

    def mended(self, x):
        return calm.as_one(mend.mend(x, self.black, round(10 * self.steps)), self.black, self.over)

    def next(self, x):
        self.kept = calm.average(x, self.kept, self.black, self.reg)
        return calm.smooth(self.kept, self.black, self.reg)

    def corrected(self, x, lifted):
        """lifted: the bits of brightness that x has already."""
        return path.corrected(x, self.black, NIGHT_FILTER, self.bright * 256 / (1 << lifted), True)

    def seen(self, x, lifted=0, view=(20, 36.0, 24.5)):
        """Through the eyepiece: points to a degree, and degrees to the side and up."""
        return np.round(path.view(path.draw(self.where, self.corrected(x, lifted), self.nothing, "low-light", skip=self.unit.skip, blue=self.unit.blue), *view)).astype(np.uint8)

    @functools.lru_cache(2)
    def _strips(self, per_degree, wide, high, rows=20):
        """Where each point of the picture lies in the camera's, four points to a pixel. A few rows at a time, because a Raspberry Pi has little memory."""
        strips = []
        for top in range(0, high, rows):
            x, y = np.meshgrid((np.arange(2 * wide) + 0.5 - wide) / (2 * per_degree), (np.arange(2 * top, 2 * min(top + rows, high)) + 0.5 - high) / (2 * per_degree))
            strips.append((*(a.astype(np.float32) for a in self.unit.camera(0, x, y)), np.hypot(x, y) <= g.FIELD))
        return strips

    def straight(self, x, per_degree=20, wide=1440, high=980):
        """The same in grey and much quicker: from the camera's places to the eye's without the screen's pixels between them."""
        x = self.corrected(x, self.reg["NR_LIFT"])
        seen = [(np.clip(path.cubic(x, u, v), 0, 255) * inside).reshape(-1, 2, wide, 2).mean((1, 3)) for u, v, inside in self._strips(per_degree, wide, high)]
        return np.round(np.concatenate(seen)).astype(np.uint8)


def save(name, picture, out):
    from PIL import Image
    Image.fromarray(picture).save(out / name)


def covered(pictures, out):
    """With the lens covered. What a pixel shows in every picture alike is its pattern: the noise reduction can't take that out."""
    mean, noise = mean_and_noise(pictures)
    black, own = float(np.median(mean)), usual(noise, pictures) ** 0.5
    near = np.abs(mean - black) < 5 * own
    pattern = float(np.sqrt(max(mean[near].var() - noise[near].mean() / len(pictures), 0)))
    save("covered.png", np.clip((mean - black) * 32 / own + 128, 0, 255).astype(np.uint8), out)
    print(f"{len(pictures)} pictures. Black is {black:.0f}. A pixel's noise is {own:.2f} steps, its pattern {pattern:.2f} steps, and {(~near).sum()} pixels stand out by more than 5 times the noise.\n"
          f"With 16 steps for an electron the noise is {own / 16:.2f} and the pattern {pattern / 16:.2f} electrons. covered.png shows the mean, black in the middle grey.")
    return black, own, pattern


def judge(pictures, eye, mean, noise):
    """Runs all pictures through the noise reduction. How far a single one, the average and what is shown are from the light that fell, by brightness."""
    truth = (mean - eye.black) / eye.over
    bins, left, count = np.digitize(truth / eye.steps, LIGHT), np.zeros((3, len(LIGHT) + 1)), 0
    for n, x in enumerate(pictures):
        x = eye.mended(x)
        shown = eye.next(x)
        if n < SETTLED or n % 3:
            continue
        count += 1
        for k, y in enumerate((x, eye.kept & 0xfff, None)):
            off = (y.astype(np.float32) - eye.black if k < 2 else (shown.astype(np.float32) - eye.black) / (1 << eye.reg["NR_LIFT"])) - truth
            left[k] += np.bincount(bins.ravel(), (off * off).ravel(), len(LIGHT) + 1)
    many = np.bincount(bins.ravel(), minlength=len(LIGHT) + 1)
    light = np.sqrt(np.bincount(bins.ravel(), (truth * truth).ravel(), len(LIGHT) + 1) / np.maximum(many, 1))
    unsure = np.bincount(bins.ravel(), noise.ravel(), len(LIGHT) + 1) / np.maximum(many, 1) / eye.over ** 2 / len(pictures)      # the mean isn't quite the truth itself
    rows = [(LIGHT[i - 1], LIGHT[i], many[i] / many.sum(), *(light[i] / np.sqrt(left[:, i] / many[i] / count + unsure[i]))) for i in range(1, len(LIGHT)) if many[i] > many.sum() / 200]
    return shown, rows


def run(a):
    unit = goggle_with(a.lens, a.shorter)
    pictures = Pictures(a.files, unit.rows // 2 + 2, a.turned)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.covered:
        return covered(pictures, a.out)
    mean, noise = mean_and_noise(pictures)
    steps, own = (a.steps, a.noise) if a.steps and a.noise else camera(mean, noise, a.black)
    eye = Goggle(unit, a.black, steps, own, a.exposed_for)
    eye.meter(np.maximum((mean - a.black) / a.exposed_for + a.black, 0))
    print(f"{len(pictures)} pictures. An electron is {steps:.1f} steps, the camera's own noise {own:.2f} electrons in a pixel. The goggle makes it {eye.bright:.1f} times brighter.")
    if steps > 1.3 * STEPS_MOST:
        print(f"That is more gain than the goggle uses, {STEPS_MOST} steps at most: bright things are cut off here that it would show.")
    shown, rows = judge(pictures, eye, mean, noise)
    print("\n  electrons in a pixel   share of      signal over noise\n  and picture            the picture   one picture   averaged   as shown")
    for lo, hi, share, *clear in rows:
        print(f"  {f'{lo:g} to {hi:g}':21}  {share:10.0%} {clear[0]:12.1f} {clear[1]:10.1f} {clear[2]:10.1f}")
    if a.card:
        c, r, wide, high = a.card
        card = (mean[r:r + high, c:c + wide] - a.black) / steps
        print(f"\nThe card: {card.mean():.2f} electrons in a pixel and picture, from {np.quantile(card, 0.05):.2f} to {np.quantile(card, 0.95):.2f}.")
    first = next(iter(pictures))
    save("camera.png", np.round(tables.brightness(np.clip((mean - a.black) / a.exposed_for * eye.bright, 0, 4095))).astype(np.uint8), a.out)
    save("one.png", eye.seen(eye.mended(first)), a.out)
    save("goggle.png", eye.seen(shown, eye.reg["NR_LIFT"]), a.out)
    save("middle.png", eye.seen(shown, eye.reg["NR_LIFT"], MIDDLE_VIEW), a.out)
    print(f"\nIn {a.out}: goggle.png is what the eye sees, middle.png the middle of it with every pixel of the screen, one.png a single picture without noise reduction,\n"
          "camera.png the mean of all as the camera sends them.")
    if a.film:
        film(pictures, eye, a.out / "goggle.mp4")
    return steps, own, eye, rows


def film(pictures, eye, name, wide=1440, high=980):
    """The same at 60 pictures a second, because grain that moves looks finer than in a single picture."""
    eye.kept[:] = 0
    into = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{wide}x{high}", "-r", "60", "-i", "-", "-pix_fmt", "yuv420p", "-crf", "14",
                             str(name)], stdin=subprocess.PIPE)
    for n, x in enumerate(pictures):
        y = eye.next(eye.mended(x))
        if n >= SETTLED:
            into.stdin.write(eye.straight(y, 20, wide, high).tobytes())
    into.stdin.close()
    if into.wait():
        raise SystemExit("ffmpeg failed")
    print(f"{name.name}: the grain in motion, {len(pictures) - SETTLED} pictures.")


def asked(words=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*", type=pathlib.Path)
    p.add_argument("--covered", action="store_true", help="these pictures were taken with the lens covered")
    p.add_argument("--black", type=int, default=200, help="black level of the 12 bits, as --covered found it")
    p.add_argument("--steps", type=float, help="steps of the 12 bits for an electron, if the pictures don't show it by themselves")
    p.add_argument("--noise", type=float, help="the camera's own noise in a pixel, electrons, likewise")
    p.add_argument("--exposed-for", type=int, choices=MOST, default=1, help="for how many pictures' time each was exposed, as the goggle does when the head is still")
    p.add_argument("--lens", default="long", help="long or short: the lens sold as 6 mm or the one sold as 4 mm (../model/goggle.py). Or the focal length of another one, in mm")
    p.add_argument("--shorter", type=float, default=0.15, help="for another one: share by which it draws smaller 36 degrees off than one that keeps lines straight")
    p.add_argument("--card", type=lambda s: [int(v) for v in s.split(",")], help="column, row, width and height of a grey card in camera.png")
    p.add_argument("--film", action="store_true", help="also goggle.mp4, with ffmpeg: two or three seconds for each picture")
    p.add_argument("--out", type=pathlib.Path, help="folder for the pictures; otherwise one beside the first file")
    p.add_argument("--turned", action="store_true", help="the camera stood on its head")
    p.add_argument("--trial", action="store_true")
    a = p.parse_args(words)
    if a.trial:
        import trial
        sys.exit(trial.main())
    if not a.files:
        p.error("no pictures")
    if a.files[0].is_dir():                                                     # from outside.py: what was taken as the goggle takes it while the head moves, or --exposed-for 4
        about = json.loads((a.files[0] / "about.json").read_text())
        a.files, a.lens, a.black, a.turned = [a.files[0] / f"{a.exposed_for}.raw"], about["lens"], about["black"], about["turned"]
    a.out = a.out or a.files[0].with_name(a.files[0].stem + "-goggle")
    return a


def main(words=None):
    return run(asked(words))


if __name__ == "__main__":
    main()
