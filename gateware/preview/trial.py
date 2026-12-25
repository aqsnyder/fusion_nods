"""Tries preview.py on pictures of which everything is known: the simulation's night (../sim/night.py) before a camera that lies on a table, in the files that a
Raspberry Pi 5 writes. Its numbers aren't those that the goggle is laid out for, so preview.py has to find them by itself."""
import concurrent.futures as cf
import contextlib
import io
import pathlib
import re
import sys
import tempfile

import numpy as np

import goggle as g
import night
import preview
from alike import middle

FIRMWARE = pathlib.Path(__file__).resolve().parents[2] / "firmware"
sys.path.insert(0, str(FIRMWARE / "tools"))
import calibration  # noqa: E402

STEPS, NOISE, BLACK = 11.3, 1.7, 203                    # of the made-up camera: steps for an electron, electrons of noise, black level
PATTERN = 0.12                                          # electrons by which its pixels always differ
FLICKER = 300                                           # pixels that are far too bright now and then
LEVELS = {"quarter moon": 5.0, "starlight": 1.0}        # electrons from the ground
PICTURES = 48 + preview.UNSTEADY


def write(d, rng, pattern):
    """The files: with the lens covered, and of the same scene under the two nights, one of them as the other driver sends it."""
    odd, sky = rng.integers(0, pattern.size, FLICKER), night.Night(1.0, "lying", g.Unit((0, 0), 0))
    r, c = (np.array(pattern.shape) - (sky.rows, night.calm.COLS)) // 2
    files = {name: open(d / f"{name}.raw", "wb") for name in ("dark", *LEVELS)}
    for n in range(1, PICTURES + 1):
        light = sky.light(n, 1)
        for name, f in files.items():
            e = pattern + rng.standard_normal(pattern.shape, np.float32) * NOISE
            if name in LEVELS:
                e[r:r + sky.rows, c:c + night.calm.COLS] += rng.poisson(light * LEVELS[name])
            e.ravel()[odd[rng.random(FLICKER) < 0.3]] += 60
            cols, rows = preview.SIZES[name == "starlight"]
            raw = np.full((rows, -(-2 * cols // 64) * 32), 0xabcd, np.uint16)                           # a row is filled up to a multiple of 64 bytes, with anything
            raw[:, :cols] = np.clip(np.rint(middle(e, rows, cols) * STEPS + BLACK + max(27 - 3 * n, 0)), 0, 4095).astype(np.uint16) << 4         # at first the camera isn't steady
            f.write(raw.tobytes())
    for f in files.values():
        f.close()


def judged(words):
    """What preview.py finds and says when it is called like that."""
    with contextlib.redirect_stdout(io.StringIO()) as text:
        black_or_steps, noise, *more = preview.main(words)
    return black_or_steps, noise, more[-1], [line for line in text.getvalue().splitlines() if line and "png" not in line]


def main():
    bad, rng = 0, np.random.default_rng(11)

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"{'ok' if ok else 'NOT ok':6s}  {text}", flush=True)

    light = (FIRMWARE / "app/light.c").read_text()
    right, lift, steps = (float(re.search(what + r"\W+([\d.]+)", light)[1]) for what in ("define RIGHT", "define MOST_LIFT", "FULL_STEPS"))
    say(abs(90 * np.sinh(preview.MIDDLE / 255 * np.arcsinh(4095 / 90)) - right) < 1 and lift == preview.MOST_LIFT and steps == preview.STEPS_MOST and calibration.NIGHT_FILTER == preview.NIGHT_FILTER,
        "the same brightness, gain and night filter as in the firmware")
    night.HEADS["lying"] = (0.0, 0.0, 0.0), ((1.0,),) * 3, 0.0                          # it doesn't move at all
    with tempfile.TemporaryDirectory() as d, cf.ProcessPoolExecutor(3) as pool:
        d = night.WORK = pathlib.Path(d)
        night.Night.draw()
        write(d, rng, rng.standard_normal(preview.SIZES[0][::-1], np.float32) * PATTERN)
        black, own, uneven, _ = judged([str(d / "dark.raw"), "--covered"])
        say(abs(black - BLACK) < 0.5 and abs(own / STEPS / NOISE - 1) < 0.03 and abs(uneven / STEPS / PATTERN - 1) < 0.1,
            f"lens covered: black {black:.1f} (is {BLACK}), noise {own / STEPS:.2f} electrons (is {NOISE}), pattern {uneven / STEPS:.3f} (is {PATTERN})")
        for (name, level), (steps, noise, rows, text) in zip(LEVELS.items(), pool.map(judged, [[str(d / f"{name}.raw"), "--black", f"{black:.0f}"] for name in LEVELS])):
            print("\n".join("          " + line for line in text))
            say(abs(steps / STEPS - 1) < 0.03 and abs(noise / NOISE - 1) < 0.05, f"{name}: an electron is {steps:.2f} steps (is {STEPS}), noise {noise:.2f} electrons (is {NOISE})")
            lo, hi, _, one, averaged, shown = next(r for r in rows if r[0] <= level < r[1])
            say(averaged > 3 * one and shown > 0.8 * averaged,
                f"{name}: where {lo:g} to {hi:g} electrons fall, the signal stands {one:.1f} times above the noise in one picture, {averaged:.1f} times averaged and {shown:.1f} as shown")
    return bad > 0
