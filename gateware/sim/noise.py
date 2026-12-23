"""The noise reduction by itself: is the RTL the same as model/calm.py bit for bit, also when the memory fails, and what does it gain?"""
import subprocess

import numpy as np

import calm
import night

WORK = night.WORK
REG = calm.settings()
EDGE = np.s_[60:-60, 140:-140]                  # away from the edge, where new things come in and the average is young


def table_words(n, shifts):
    """Words of the table SHIFT for picture n."""
    return (n & 15) << 16 | (shifts[..., 0].ravel() & 255) << 8 | shifts[..., 1].ravel() & 255


def error(a, light, times=1):
    """Root mean square distance from the light that fell, in electrons per pixel."""
    return float(np.sqrt(np.mean(((a.astype(np.float32) - night.BLACK) / night.STEPS / times - light)[EDGE] ** 2)))


def gain(level, one, after):
    """How many times more light a single picture would need to be as clean: its error grows with the light's root, plus the camera's own."""
    s = (level / after) ** 2
    return (s + np.sqrt(s * s + 4 * s * night.READ_NOISE ** 2)) / 2 / level


def clean(level, head, unit, drift=0.1, pictures=24):
    """What is left of the noise after so many pictures, calculated. The motion sensor's zero is off by `drift` degrees per second."""
    sky, kept = night.Night(level, head, unit), None
    for n in range(1, pictures + 1):
        light = sky.light(n)
        x, shifts = sky.picture(n, light), sky.shifts(n, drift=drift)
        kept = calm.average(x, calm.follow(kept, shifts) if n > 1 else np.zeros_like(x), night.BLACK, REG)
    shown = calm.smooth(kept, night.BLACK, REG)
    one, after, seen = error(x, light), error(kept & 0xfff, light), error(shown, light, 1 << REG["NR_LIFT"])
    if level == 1 and drift < 1:
        np.savez(WORK / f"clean_{level}_{head}.npz", light=light, one=x, average=kept, shown=shown)
    return {"electrons": level, "head": head, "motion_sensor_off": drift, "one_picture": round(one, 2), "averaged": round(after, 2), "shown": round(seen, 2),
            "pictures_averaged": round(float((kept >> 12)[EDGE].mean()), 1), "as_if_light_times": round(gain(level, one, after), 1)}


def alone(level, unit, registers):
    """Ten pictures through the RTL: four of a night from a walking head, one of random numbers, one with tiles that jump, one during
    which the memory is gone, and three more. Everything shown and kept has to be what the model says."""
    sky, rng, total, dead = night.Night(level, "walking", unit), np.random.default_rng(7), 10, 6
    pictures, shifts = [], []
    for n in range(total):
        pictures.append(rng.integers(0, 4096, (calm.ROWS, calm.COLS)).astype(np.uint16) if n == 4 else sky.picture(n + 1))
        s = sky.shifts(n + 1)
        if n in (3, 5):
            s = rng.integers(-127, 128, s.shape)
            s[rng.random(calm.TILES) < 0.1, 0] = calm.NOWHERE
        shifts.append(s)
    f = {k: str(WORK / f"alone.{k}") for k in ("cfg", "px", "shifts", "out", "kept")}
    np.array([[registers[k], v] for k, v in {**REG, "CTRL": 0x181}.items()], np.uint32).tofile(f["cfg"])
    np.stack(pictures).tofile(f["px"])
    np.concatenate([table_words(n + 1, s) for n, s in enumerate(shifts)]).astype(np.uint32).tofile(f["shifts"])
    r = subprocess.run([str(WORK / "calm_bench/tb"), "--frames", str(total), "--dead", str(dead), *(a for k, v in f.items() for a in (f"--{k}", v))],
                       capture_output=True, text=True, check=True)
    out, kept = (np.fromfile(f[k], np.uint16).reshape(total, calm.ROWS, calm.COLS) for k in ("out", "kept"))
    past, wrong = np.zeros_like(kept[0]), []
    for n in range(total):                      # the picture without a memory isn't kept, nor is the one that finds it still busy
        past = calm.average(pictures[n], calm.follow(past, shifts[n]) if n and n not in (dead, dead + 1, dead + 2) else past * 0, night.BLACK, REG)
        wrong.append(int((out[n] != calm.smooth(past, night.BLACK, REG)).sum()) + (n not in (dead, dead + 1)) * int((kept[n] != past).sum()))
    words = dict(line.rsplit(": ", 1) for line in r.stdout.splitlines() if ": " in line)
    return {"pictures": total, "pixels_wrong": sum(wrong), "clocks_from_row_in_to_row_out": int(words["clocks from a row in to the row out"]),
            "memory_words_a_picture": round(int(words["words of the memory"]) / (total - 3))}
