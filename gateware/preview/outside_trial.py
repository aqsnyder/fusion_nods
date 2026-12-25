#!/usr/bin/env python3
"""Tries outside.py with a made-up camera before the simulation's night scene: programs rpicam-raw and v4l2-ctl that behave as the real ones do by their source and the
driver's manual, a page that is worked as a thumb would, and a person who forgets the cap.

    python3 outside_trial.py                        # four minutes
    python3 outside_trial.py --hold 8000            # leaves it running after that, to look at the page
"""
import argparse
import atexit
import concurrent.futures
import contextlib
import itertools
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import alike  # noqa: E402

STEPS, BLACK = 11.3, 203                                # of the made-up camera at the highest gain, steps for an electron, and its black level
NOISE = {True: 1.7, False: 4.4}                         # electrons, with the quiet mode and without
LEAST = {True: 10 ** (34 * 0.3 / 20), False: 1}         # gain, likewise: the driver goes no lower, whatever it is asked for
PATTERN = 0.12
LARGER = 1.023                                          # that the second lens of 8.45 mm draws. It sits a little off and turned, and is soft on the right
ROWS, COLS = 1090, 1928
OTHER = 1080, 1920                                      # with another driver
START = 0.15                                            # s until the first picture
APART = 512                                             # rows and columns by which two pictures' noise can be apart. With 64 the same noise comes back too often and looks like something in the picture


def flicker(n, rows, shutter):
    """How bright each row of picture n is under lamps that flicker 120 times a second. shutter: µs"""
    wave = np.sin(2 * np.pi * (np.arange(rows)[:, None] / rows * 1.8 + 0.005 * n))
    return (1 + 0.4 * np.sinc(120 * shutter / 1e6) * wave).astype(np.float32)


def recorded(seconds, rate):
    return int((seconds - START) * rate)


def camera():
    """The made-up rpicam-raw."""
    p = argparse.ArgumentParser()
    for name in ("-t", "--mode", "--framerate", "--shutter", "--gain", "-o", "--metadata"):
        p.add_argument(name)
    a = p.parse_args(sys.argv[2:])
    at = pathlib.Path(os.environ["MADE_UP"])
    now = json.loads((at / "now.json").read_text())
    if now["gone"]:
        print("ERROR: *** no cameras available ***", file=sys.stderr)
        sys.exit(255)
    wish, _, bits, packing = a.mode.split(":")
    assert (bits, packing) == ("12", "U")
    rate, over, gain = float(a.framerate), float(a.shutter) / 16500, max(float(a.gain), LEAST[(at / "quiet").exists()])
    assert over * 16500 < 1e6 / rate, "the exposure doesn't fit into the time of a picture"
    rows, cols = now["size"]
    small = int(wish) < 1.5 * cols                                              # this mode, or the one with every pixel: rpicam-apps takes the one that comes nearest
    high, wide = (rows, cols) if small else (2 * rows, 2 * cols)

    def falls():
        """Electrons in a picture, and what the noise adds to them: as if they came one by one, and the camera's own."""
        s = json.loads((at / "now.json").read_text())
        light = np.load(at / f"light-{s['lens']}{'-soft' if s['soft'] else ''}.npy") * (0 if s["cap"] else s["level"]) * over
        light = alike.middle(light[::-1, ::-1] if s["turned"] else light, rows, cols)
        own = NOISE[(at / "quiet").exists()]
        if not small:
            light, own = np.repeat(np.repeat(light, 2, 0), 2, 1) / 4, own / 2
        elif s["cropped"]:
            light = alike.middle(np.repeat(np.repeat(light, 2, 0), 2, 1), rows, cols) / 4
        return light + (alike.middle(np.load(at / "pattern.npy"), rows, cols) if small else 0), np.sqrt(light + own**2)

    seen, (light, noise) = (at / "now.json").stat().st_mtime_ns, falls()
    row = -(-2 * wide // 64) * 64
    print("[0:12:34.567890123] [1234]  INFO Camera camera_manager.cpp:340 libcamera v0.6.0\n"
          f"Mode selection for {a.mode}\nRaw stream: {wide}x{high} stride {row} format R16", file=sys.stderr, flush=True)
    rng = np.random.default_rng()
    odd = np.random.default_rng(7).integers(0, light.size, 300)                 # pixels that flicker, always the same ones
    pool = rng.standard_normal((high + APART, wide + APART), np.float32)                    # each picture's noise is cut out of it at another place: drawing it anew takes five times as long
    out = sys.stdout.buffer if a.o == "-" else open(a.o, "wb")
    many = 10**9 if a.t == "0" else recorded(float(a.t) / 1000, rate)
    told, begun = [], time.time()
    with contextlib.suppress(BrokenPipeError):
        for n in range(many):
            if a.o == "-" and (at / "now.json").stat().st_mtime_ns != seen:
                seen, (light, noise) = (at / "now.json").stat().st_mtime_ns, falls()
            if now["lamps"]:
                lit = light * flicker(n, high, float(a.shutter))
                noise = np.sqrt(lit + 3)
            else:
                lit = light
            r, c = rng.integers(0, APART, 2)
            e = pool[r:r + high, c:c + wide] * noise
            e += lit if n > 1 else lit / 2                                                                   # two pictures until gain and exposure hold
            e.ravel()[odd[rng.random(len(odd)) < 0.3]] += 60
            e *= np.float32(STEPS * gain / 32)
            e += np.float32(BLACK + 0.5 + max(24 - 3 * n, 0))                                                # Sony calls the first 8 not yet steady: here black sinks to where it belongs
            raw = np.full((high, row // 2), 0xabc0, np.uint16)
            raw[:, :wide] = np.clip(e, 0, 4095).astype(np.uint16) << 4
            out.write(raw.tobytes())
            told.append(f'{{\n "SensorTimestamp": {int(1e9 * (12 + (n + (now["loses"] and n > 20)) / rate))},\n "ExposureTime": {a.shutter},\n "AnalogueGain": {gain:.6f},\n "ColourGains": [ 1.000000, 1.000000 ],'
                        f'\n "SensorTemperature": 31.000000\n}}')
            if a.o == "-":
                time.sleep(max(0, begun + (n + 1) / rate - time.time()))
        out.flush()
    if a.metadata:
        pathlib.Path(a.metadata).write_text("[\n" + ",\n".join(told) + "\n]\n")


def lights(at):
    """What falls on the sensor behind each lens, in electrons a picture where the ground gets one."""
    import night
    import preview
    night.HEADS["lying"] = (0.0, 0.0, 0.0), ((1.0,),) * 3, 0.0
    night.WORK = at
    night.Night.draw()
    focal, *bend = preview.g.LENSES["long"]
    other = preview.g.Unit((0.4, 0), ((0.15, -0.3), (0, 0)), 0, 0, 100, preview.g.lens(focal * LARGER, *bend))

    def spread(x, n):
        p = np.pad(x, n, "edge")
        return sum(np.roll(p, (i, j), (0, 1)) for i in range(-n, n + 1) for j in range(-n, n + 1))[n:-n, n:-n] / (2 * n + 1) ** 2

    for lens, unit in [(lens, preview.goggle_with(lens)) for lens in preview.g.LENSES] + [("other", other)]:
        sky = night.Night(1.0, "lying", unit)
        light, r, c = np.zeros((ROWS, COLS), np.float32), (ROWS - sky.rows) // 2, (COLS - night.calm.COLS) // 2
        light[r:r + sky.rows, c:c + night.calm.COLS] = sky.light(1, 1)
        light[:, :c], light[:, -c:], light[:r], light[-r:] = light[:, c:c + 1], light[:, -c - 1:-c], light[r], light[-r - 1]
        if lens == "other":
            light[:, COLS * 2 // 3:] = spread(light, 2)[:, COLS * 2 // 3:]
        np.save(at / f"light-{lens}.npy", light)
        np.save(at / f"light-{lens}-soft.npy", spread(light, 3))                # out of focus
    np.save(at / "pattern.npy", np.random.default_rng(11).standard_normal((ROWS, COLS), np.float32) * PATTERN)


def slow(folder):
    """Green of what the eye sees, by the way that preview.py takes, over every pixel of the screen, with what it reads from the folder."""
    import preview
    a = preview.asked([str(folder)])
    unit, about = preview.goggle_with(a.lens), json.loads((folder / "seen.json").read_text())
    pictures = preview.Pictures(a.files, unit.rows // 2 + 2, a.turned)
    eye = preview.Goggle(unit, a.black, *about["measured"], a.exposed_for)
    eye.meter(preview.mean_and_noise(pictures)[0])
    for x in itertools.islice(pictures, 20):
        last = eye.next(eye.mended(x))
    return eye.seen(last, eye.reg["NR_LIFT"])[..., 1].astype(float)


class Phone:
    """What a thumb does on the page, and what the eyes read there."""

    def __init__(self, at, words=()):
        self.program = subprocess.Popen([sys.executable, str(HERE / "outside.py"), "--port", "0", *words], stdout=subprocess.PIPE, text=True, cwd=at)
        atexit.register(self.program.kill)
        self.said = []
        for line in self.program.stdout:
            self.said.append(line.strip())
            if line.startswith("http://"):
                break
        self.home = self.said[-1]

    def ask(self, path, tap=False):
        with urllib.request.urlopen(urllib.request.Request(self.home + path, method="POST" if tap else "GET"), timeout=20) as r:
            body = r.read()
        return body if r.headers["Content-Type"] == "image/jpeg" else json.loads(body)

    def until(self, right, most=90):
        """Waits until the page says so."""
        end = time.time() + most
        while time.time() < end:
            s = self.ask("/state")
            if right(s):
                return s
            time.sleep(0.2)
        raise SystemExit(f"NOT ok  that never came. The page says: {s}")

    def tap(self, path):
        self.ask(path, tap=True)
        return self.until(lambda s: not s["busy"])


def main(hold, keep):
    bad, begun = 0, time.time()

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"{'ok' if ok else 'NOT ok':6s} {time.time() - begun:4.0f} s  {text}", flush=True)

    import preview
    from PIL import Image

    import outside
    light = (HERE.parents[1] / "firmware/app/light.c").read_text()
    right, less = float(re.search(r"define RIGHT ([\d.]+)", light)[1]), float(re.search(r"\? ([\d.]+)f : 1\)\) steps /= 2", light)[1])
    say(right == outside.RIGHT and less == outside.LESS, "the gain goes by the same two numbers as in the firmware")
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        at = pathlib.Path(d)
        (at / "bin").mkdir()
        for name, what in {"rpicam-raw": f'exec "{sys.executable}" "{__file__}" --camera "$@"', "sudo": f"printf '%s ' \"$@\" > {at}/sudo",
                           "v4l2-ctl": f'case "$*" in *--list-ctrls*) echo "                     hcg_enable 0x009819e2 (bool)   : default=0 value=0";; *hcg_enable=1*) touch {at}/quiet;; esac'}.items():
            (at / "bin" / name).write_text(f"#!/bin/sh\n{what}\n")
            (at / "bin" / name).chmod(stat.S_IRWXU)
        os.environ |= {"PATH": f"{at}/bin:{os.environ['PATH']}", "MADE_UP": d, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
        lights(at)

        def world(**new):
            now.update(new)
            (at / "next.json").write_text(json.dumps(now))
            (at / "next.json").replace(at / "now.json")

        now = {}
        world(size=[ROWS, COLS], lens="long", cap=False, level=5.0, soft=False, cropped=False, turned=False, gone=False, loses=False, lamps=False)
        outside.MEMORY = at
        small = np.load(at / "light-long.npy") * 5
        crop = alike.middle(np.repeat(np.repeat(small, 2, 0), 2, 1), ROWS, COLS) / 4
        say(outside.shows_all(32, small) is True and outside.shows_all(32, crop) is False, "it can tell a mode that shows everything from one that shows only the middle")

        phone = Phone(at)
        phone.ask("/clock?ms=1799368200000", tap=True)                          # the evening of 2027-01-07 in New York
        say("is on" in phone.said[0] and (at / "quiet").exists(), "it finds the switch for the sensor's quiet mode")
        s = phone.until(lambda s: s["electrons"] and not s["trouble"] and s["sharp"][0])
        say(s["gain"] == 32, f"a quarter moon: gain {s['gain']}")

        world(level=100.0)                                                      # by the light of a torch
        phone.until(lambda s: s["gain"] < 8, 20)
        phone.ask("/again", tap=True)
        good, soft, again = (world(soft=out) or time.sleep(5) or phone.ask("/state")["sharp"] for out in (False, True, False))
        say(all(v and v > 75 for v in good[:4]) and all(b is None or b < 0.6 * a for a, b in zip(good[:4], soft)) and again[0] > 75,          # at the bottom there is only smooth ground
            f"by the light of a torch, sharpness: {good} in focus, {soft} out of it, {again} back again")
        world(level=5.0)
        phone.until(lambda s: s["gain"] == 32, 20)

        s = phone.tap("/take")
        say("cap" in (s["trouble"] or ""), f"without dark pictures: “{s['trouble']}”")
        s = phone.tap("/cap")
        say("Light gets in" in (s["trouble"] or ""), f"the cap forgotten: “{s['trouble']}”")
        world(cap=True)
        s = phone.tap("/cap")
        dark = json.loads(next(at.glob("evenings/*/dark/dark.json")).read_text())
        off = max(abs(dark[str(g)]["black"] - BLACK) for g in outside.GAINS)
        say(not s["trouble"] and off < 0.6 and abs(dark["32"]["own"] / STEPS / NOISE[True] - 1) < 0.03 and abs(dark["32"]["pattern"] / STEPS / PATTERN - 1) < 0.2,
            f"in the dark: black {dark['32']['black']} (is {BLACK}), noise {dark['32']['own'] / STEPS:.2f} electrons (is {NOISE[True]}), pattern {dark['32']['pattern'] / STEPS:.2f} (is {PATTERN})")

        good, soft = (world(cap=False, level=1.0, soft=out) or time.sleep(6) or phone.ask("/state")["sharp"] for out in (False, True))
        say((good[0] or 0) > 75 and all(b is None or a and b < 0.6 * a for a, b in zip(good, soft)), f"in starlight, sharpness: {good} in focus, {soft} out of it: neither the camera's pattern nor pixels that flicker look like sharpness")
        world(level=5.0, soft=False)

        phone.ask("/set?place=garden", tap=True)
        for lens in ("long", "short"):
            world(cap=False, lens=lens, loses=lens == "short", turned=lens == "short")                      # the short one with the camera on its head, and pictures get lost
            phone.ask(f"/set?lens={lens}&number=2&turned={int(now['turned'])}", tap=True)
            s = phone.tap("/take")
            say(not s["trouble"] and len(s["shots"]) == (1 if lens == "long" else 2) and s["shots"][-1]["remarks"] == [f"{x} x: 1 lost on the way" for x in (1, 4)][:2 * now["loses"]],
                f"{lens} lens: taken as {s['shots'][-1]['id'] if s['shots'] else s}, {s['shots'][-1]['remarks'] or 'no remarks'}")
        s = phone.until(lambda s: len(s["shots"]) == 2 and all(shot.get("light") is not None for shot in s["shots"]), 240)
        say(s["whole"] is True, "the mode shows everything")
        folders, seen, pool = [at / "evenings/2027-01-07" / shot["id"] for shot in s["shots"]], [], concurrent.futures.ProcessPoolExecutor(2)
        longer_way = [pool.submit(slow, folder) for folder in folders]                                      # meanwhile the thumb goes on
        for shot, lens, folder in zip(s["shots"], ("long", "short"), folders):
            rows = preview.goggle_with(lens).rows // 2 + 2
            truth = np.load(at / f"light-{lens}.npy")[(ROWS - rows) // 2:, 4:-4][:rows] * 5
            steps, noise = shot["measured"]
            say(abs(steps / STEPS - 1) < 0.03 and abs(noise / NOISE[True] - 1) < 0.06 and abs(shot["light"] / np.median(truth) - 1) < 0.05,
                f"{lens} lens: an electron is {steps} steps (is {STEPS}), noise {noise} (is {NOISE[True]}), half of the picture below {shot['light']} electrons (is {np.median(truth):.2f})")
            quick, still = (np.array(Image.open(folder / f"{over}-all.jpg")).astype(float) for over in (1, 4))
            seen.append(quick)
            say(np.abs(still - quick).mean() < 9, f"{lens} lens: with longer exposures it shows the same")
        like, upside = (float(np.corrcoef(seen[0][200:-200, 200:-200].ravel(), x[200:-200, 200:-200].ravel())[0, 1]) for x in (seen[1], seen[1][::-1, ::-1]))
        say(like > 0.9 > upside, f"both lenses show everything at the same place, also with the camera on its head: alike to {like:.2f}, turned {upside:.2f}")
        say(phone.ask("/shot/" + s["shots"][0]["id"] + "/4-middle.jpg")[:2] == b"\xff\xd8" and phone.ask("/now.jpg?middle")[:2] == b"\xff\xd8", "the pictures reach the phone")
        for path in ("/shot/../../bin/sudo", "/shot/dark/1.raw", f"/shot/{s['shots'][0]['id']}/about.json", "/set.json"):
            with contextlib.suppress(urllib.error.HTTPError):
                phone.ask(path)
                say(False, f"{path} should not be there")

        world(gone=True)
        phone.ask("/take", tap=True)
        s = phone.until(lambda s: s["trouble"])
        say("no cameras available" in s["trouble"], f"the cable out: “{s['trouble']}”")
        world(gone=False, level=400.0)

        def settles(lens, level):
            """Does the gain come to where the firmware's rule wants it, and stay there?"""
            want = next(g for g in outside.GAINS + outside.IN_LIGHT if outside.looks(np.load(at / f"light-{lens}.npy") * level * STEPS * g / 32) <= outside.RIGHT)
            phone.until(lambda s: not s["trouble"] and s["gain"] == want, 30)
            time.sleep(2)
            return phone.ask("/state")["gain"], want

        gain, want = settles("short", 400)
        say(gain == want, f"in again, under street lamps: gain {gain} (should be {want})")

        world(lens="other", level=4e4, turned=False, loses=False, lamps=True)
        phone.ask("/set?lens=long&number=3&turned=0", tap=True)
        gain, want = settles("other", 4e4)
        phone.ask("/again", tap=True)
        sharp = [time.sleep(1.2) or phone.ask("/state")["sharp"] for _ in range(4)]
        say(gain == want < outside.LEAST and all(s[0] > 85 for s in sharp), f"in a lit room it exposes {1 / outside.split(gain)[1]:.0f} times shorter (should be {1 / outside.split(want)[1]:.0f}), and while the lamps flicker the sharpness stays where it is: {sharp}")
        s = phone.tap("/take")
        s = phone.until(lambda s: len(s["shots"]) == 3 and s["shots"][2].get("light") is not None, 120)
        third = s["shots"][2]
        # what flickers looks like 2 % more noise, and so like larger steps
        lamps = np.mean([flicker(n, ROWS, outside.SHUTTER[1] * outside.split(gain)[1]) for n in range(preview.UNSTEADY, recorded(outside.SECONDS[1], 60))], 0)
        beside, truth = third["against"], float(np.median((np.load(at / "light-other.npy") * lamps)[4:-4, 4:-4])) * 4e4
        say(not third["remarks"] and abs(third["measured"][0] / STEPS - 1) < 0.04 and abs(third["light"] / truth - 1) < 0.07 and s["noise"] < 2,
            f"taken there: an electron is {third['measured'][0]} steps, half of the picture below {third['light']:.0f} electrons (is {truth:.0f}), the camera's noise {s['noise']}")
        middle, left, right = (int(re.sub(r"\D", "", str(v)) or 0) for v in beside["sharp"][:3])                      # "under 40" counts as 40
        say(beside["number"] == 2 and abs(beside["larger"] - 100 * (LARGER - 1)) < 0.15 and abs(beside["turned"] + 0.4) < 0.1 and min(middle, left) > 70 > right,
            f"that lens draws {beside['larger']} % larger than the first one (is {100 * (LARGER - 1):.1f}), and is this sharp beside it, in percent: {beside['sharp']} (it is soft on the right)")
        s = phone.ask("/state")
        world(turned=True)
        phone.ask("/set?turned=1", tap=True)

        world(cap=True)
        s = phone.tap("/cap")
        both = sorted(f.parent.name for f in at.glob("evenings/2027-01-07/dark*/1.raw"))
        say(not s["trouble"] and len(both) == 2 and both[0] == "dark" and s["dark"], f"without light once more at the end, and the first ones are kept: {both}")

        phone.ask("/off", tap=True)
        time.sleep(0.5)
        say((at / "sudo").read_text().split() == ["-n", "poweroff"], "it can be switched off from the phone")
        phone.program.terminate()
        next(at.glob("evenings/*/02-*/seen.json")).unlink()
        phone = Phone(at)
        phone.ask("/clock?ms=1799368200000", tap=True)
        s = phone.ask("/state")
        say(len(s["shots"]) == 3 and s["dark"] and s["place"] == "garden", "switched on again it goes on where it was")
        second = subprocess.run([sys.executable, str(HERE / "outside.py"), "--port", phone.home.rsplit(":", 1)[1]], cwd=at, capture_output=True, text=True, timeout=20)
        say(second.returncode and "Does it run already?" in second.stderr, f"started twice: “{second.stderr.strip().splitlines()[-1]}”")
        s = phone.until(lambda s: s["shots"][1].get("light") is not None)
        say(True, "and works out what was left undone")
        phone.program.terminate()
        home = Phone(at, ["--look", str(next(at.glob("evenings/2027-01-07")))])
        s = home.ask("/state")
        say(not s["camera"] and len(s["shots"]) == 3, "at home it shows the evening without a camera")
        for lens, quick, other in zip(("long", "short"), seen, longer_way):
            off = np.abs(other.result() - quick).mean()
            say(off < 1.5, f"{lens} lens: the phone's picture is {off:.1f} of 255 from the one that goes over the screen's pixels")

        # a short evening with a driver that sends other sizes
        home.program.terminate()
        (at / "other").mkdir()
        world(size=OTHER, lens="long", cap=True, level=5.0, turned=False, loses=False, lamps=False)
        phone = Phone(at / "other")
        phone.ask("/clock?ms=1799368200000", tap=True)
        phone.until(lambda s: not s["trouble"], 20)
        s = phone.tap("/cap")
        black, own = (float(json.loads((at / "other/evenings/2027-01-07/dark/dark.json").read_text())["32"][k]) for k in ("black", "own"))
        say(not s["trouble"] and abs(black - BLACK) < 0.6 and abs(own / STEPS / NOISE[True] - 1) < 0.03, f"with a driver that sends {OTHER[1]} x {OTHER[0]}: black {black}, noise {own / STEPS:.2f} electrons, {s['trouble'] or 'no trouble'}")
        for n, lens in enumerate(("long", "other"), 1):
            world(cap=False, lens=lens)
            phone.ask(f"/set?number={n}", tap=True)
            s = phone.tap("/take")
        s = phone.until(lambda s: len(s["shots"]) == 2 and all(shot.get("light") is not None for shot in s["shots"]), 240)
        first, beside, folder = s["shots"][0], s["shots"][1]["against"], at / "other/evenings/2027-01-07" / s["shots"][0]["id"]
        off = np.abs(np.array(Image.open(folder / "1-all.jpg")).astype(float) - seen[0]).mean()
        say(preview.shape((folder / "1.raw").stat().st_size)[:2] == OTHER and s["whole"] is True and not first["remarks"] and off < 9, f"there the phone's picture is {off:.1f} of 255 from the one with the first driver")
        say(abs(beside["larger"] - 100 * (LARGER - 1)) < 0.15 and abs(beside["turned"] + 0.4) < 0.1, f"and the other lens draws {beside['larger']} % larger, turned by {beside['turned']}, this sharp beside it: {beside['sharp']}")
        phone.program.terminate()
        print(f"{bad} things are not right. {time.time() - begun:.0f} s", flush=True)
        if keep:
            shutil.copytree(at / "evenings", keep, dirs_exist_ok=True)
        if hold:
            world(size=[ROWS, COLS], level=5.0, lens="long", turned=False, loses=False, lamps=False)
            os.chdir(at)
            subprocess.run([sys.executable, str(HERE / "outside.py"), "--port", str(hold)])
    return bad > 0


if __name__ == "__main__":
    if "--camera" in sys.argv[1:2]:
        camera()
    else:
        q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        q.add_argument("--hold", type=int, metavar="PORT")
        q.add_argument("--keep", type=pathlib.Path, metavar="FOLDER", help="copy what was taken there")
        b = q.parse_args()
        sys.path[:0] = [str(HERE.parent / "model"), str(HERE.parent / "sim")]
        sys.exit(main(b.hold, b.keep))
