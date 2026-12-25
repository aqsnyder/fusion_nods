"""The noise reduction by itself: is the RTL the same as model/calm.py bit for bit, also when the memory fails, and what does it gain?"""
import subprocess

import numpy as np

import calm
import night

WORK = night.WORK
REG = calm.settings()
MOST = {1: 16, 2: 16, 4: 8}                     # pictures averaged at most, by how many the camera exposes for: half a second in all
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


def clean(level, head, unit, drift=0.1, pictures=24, over=1):
    """What is left of the noise after so many pictures, calculated. The motion sensor's zero is off by `drift` degrees per second. The
    camera exposes each time for `over` pictures."""
    sky = night.Night(level, head, unit, plan=lambda n: 0 if n % over else over)
    kept = np.zeros((sky.rows, calm.COLS), np.uint16)
    reg = calm.longer({**REG, "NR_MOST": MOST[over]}, over)
    for n in range(1, pictures + 1):
        kept = calm.follow(kept, sky.shifts(n, drift=drift))
        if sky.plan(n):
            light = sky.light(n)
            x = calm.as_one(sky.picture(n, light), night.BLACK, sky.plan(n))
            light = light * (night.EXPOSURE / sky.exposure(n))
            kept = calm.average(x, kept, night.BLACK, reg)
    shown = calm.smooth(kept, night.BLACK, reg)
    one, after, seen = error(x, light), error(kept & 0xfff, light), error(shown, light, 1 << REG["NR_LIFT"])
    if level <= 1 and drift < 1:
        np.savez(WORK / f"clean_{level}_{head}_{over}.npz", light=light, one=x, average=kept, shown=shown)
    return {"electrons": level, "head": head, "motion_sensor_off": drift, "exposed_for": over, "one_picture": round(one, 2), "averaged": round(after, 2), "shown": round(seen, 2),
            "pictures_averaged": round(float((kept >> 12)[EDGE].mean()), 1), "as_if_light_times": round(gain(level, one, after), 1)}


def alone(level, unit, registers):
    """Nineteen pictures through the RTL. First ten that the camera sends one by one: of a night from a walking head, one of random numbers,
    two with tiles that jump, one during which the memory is gone, one for which the shifts of the lower tiles come too late. Then longer
    exposures: of two pictures, of four although a fourth picture without rows is asked for, and one with the memory gone in the middle.
    Everything shown and kept has to be what the model says."""
    exposed = [1] * 10 + [0, 2, 0, 0, 0, 4, 0, 2, 1]                                # for how many pictures; 0: the camera sends nothing
    asked, dead, jumps, noise, late, in_time = (10, 12, 13, 14, 15, 16, 17), (6, 16), (3, 5, 10), 4, 9, 3
    sky, rng, total = night.Night(level, "walking", unit, plan=lambda n: exposed[n - 1]), np.random.default_rng(7), len(exposed)
    pictures, shifts = [], []
    for n in range(total):
        pictures.append(rng.integers(0, 4096, (sky.rows, calm.COLS)).astype(np.uint16) if n == noise or not exposed[n] else sky.picture(n + 1))
        s = sky.shifts(n + 1)
        if n in jumps:
            s = rng.integers(-127, 128, s.shape)
            s[rng.random(calm.TILES) < 0.1, 0] = calm.NOWHERE
        shifts.append(s)
    table = [table_words(n + 1, s) for n, s in enumerate(shifts)]
    table[late][in_time * calm.TILES[1]:] = table[late - 1][in_time * calm.TILES[1]:]     # the picture's before still stand there
    shifts[late][in_time:, :, 0] = calm.NOWHERE
    f = {k: str(WORK / f"alone.{k}") for k in ("cfg", "px", "shifts", "holds", "out", "kept")}
    np.array([[registers[k], v] for k, v in {**REG, "CTRL": 0x181, "CAM_ROWS": unit.rows}.items()], np.uint32).tofile(f["cfg"])
    np.stack(pictures).tofile(f["px"])
    np.concatenate(table).astype(np.uint32).tofile(f["shifts"])
    np.array([(16 | (n + 1) & 15) * (n in asked) for n in range(total)], np.uint32).tofile(f["holds"])
    r = subprocess.run([str(WORK / "calm_bench/tb"), "--frames", str(total), "--rows", str(sky.rows), *(a for k, v in f.items() for a in (f"--{k}", v)), *(a for d in dead for a in ("--dead", str(d)))],
                       capture_output=True, text=True, check=True)
    out, kept = (np.fromfile(f[k], np.uint16).reshape(total, sky.rows, calm.COLS) for k in ("out", "kept"))
    gone = [d for m in dead for d in (m, m + 1)]                                    # a picture without a memory isn't kept, nor is the one that finds it still busy
    past, wrong, reg = np.zeros_like(kept[0]), [], REG
    for n, over in enumerate(exposed):
        past = calm.follow(past, shifts[n]) if n and n not in gone and n - 1 not in gone else past * 0
        if over:
            reg = calm.longer(REG, over)
            past = calm.average(calm.as_one(pictures[n], night.BLACK, over), past, night.BLACK, reg)
        else:
            past = calm.between(past, night.BLACK, reg)
        wrong.append(int((out[n] != calm.smooth(past, night.BLACK, reg)).sum()) + (n not in gone) * int((kept[n] != past).sum()))
    sent = [line.split()[2] == "sent," for line in r.stdout.splitlines() if line.startswith("picture ")]
    words = dict(line.rsplit(": ", 1) for line in r.stdout.splitlines() if ": " in line)
    return {"pictures": total, "held_back_as_asked": sent == [o > 0 for o in exposed], "pixels_wrong": sum(wrong), "clocks_from_row_in_to_row_out": int(words["clocks from a row in to the row out"]),
            "memory_words_a_picture": int(words["words of the memory in a picture"])}
