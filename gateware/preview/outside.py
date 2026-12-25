#!/usr/bin/env python3
"""An evening outside with the first camera. Runs on the Raspberry Pi behind the camera and is worked from a phone: it shows what the camera sees, helps to focus,
takes the raw pictures that preview.py needs with one tap, and soon after shows what the goggle would make of them.

    python3 outside.py                                      # then http://<address of the Pi>:8000 on a phone in the same network
    python3 outside.py --look evenings/2027-01-07           # at home, on any computer: only what was taken that evening

It needs numpy and Pillow, and the programs rpicam-raw and v4l2-ctl, all of which Raspberry Pi OS has. How an evening goes: README.md. outside_trial.py tries it
out with a made-up camera.
"""
import argparse
import concurrent.futures
import contextlib
import datetime
import http.server
import io
import itertools
import json
import os
import pathlib
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

import numpy as np
from PIL import Image

import alike
import preview
from alike import FULL, HALF, LEAST
from preview import SIZES, tables

HERE = pathlib.Path(__file__).resolve().parent
MEMORY = pathlib.Path("/dev/shm/outside")               # a second of raw pictures is 250 MB, too quick for the card
SHUTTER = {1: 16500, 4: 66000}                          # µs, by for how many pictures' time the camera exposes: one while the head moves, four while it is still
SECONDS = {1: 1.2, 4: 3.6}                              # that are recorded: 72 and 54 pictures, less those until the camera has started and is steady
GAINS = FULL, 16, 8, LEAST                              # with its quiet mode on the sensor has none below 3.2
IN_LIGHT = tuple(LEAST * 2.0**-n for n in range(1, 11)) # below that it exposes for so much shorter, so that it can be tried in a lit room
RIGHT, LESS = 211, 0.75                                 # steps above black that look right, and how far below them the gain goes up again: firmware/app/light.c
SETTLED = {1: 20, 4: 12}                                # pictures until the noise reduction doesn't get any better
FREE = 1.5e9                                            # bytes that stay free on the card


class Trouble(Exception):
    """Something for the person with the phone to read."""


class Silent(Trouble):
    """The camera gave no pictures."""


def keep(file, what):
    """Whole or not at all: the page may read it meanwhile, or somebody pulls the plug."""
    file.with_suffix(".new").write_text(json.dumps(what, indent=1))
    file.with_suffix(".new").replace(file)


def split(gain):
    """The camera's own gain, and for which share of the longest time it exposes."""
    return max(gain, LEAST), min(gain / LEAST, 1)


def words(size, over, gain, seconds, out, *more):
    """The call of rpicam-raw. It ends by its time only: it doesn't know --frames. Of the driver's sizes it takes the one that comes nearest."""
    own, share = split(gain)
    return ["rpicam-raw", "-t", str(round(seconds * 1000)), "--mode", f"{size[0]}:{size[1]}:12:U", "--framerate", str(60 // over), "--shutter", str(round(SHUTTER[over] * share)),
            "--gain", str(own), "-o", str(out), *map(str, more)]


def complaint(text):
    lines = [line.strip() for line in text.splitlines() if re.search(r"error|no cameras|fail|unable", line, re.I)]
    return Silent("The camera: " + (lines[-1] if lines else "rpicam-raw ended without a picture"))


def record(out, over, gain, seconds, size=SIZES[0]):
    """Some seconds of raw pictures. Returns what the camera says about them, with a remark for everything that isn't as it was asked for."""
    told = out.with_suffix(".json")
    out.parent.mkdir(exist_ok=True)
    try:
        p = subprocess.run(words(size, over, gain, seconds, out, "--metadata", told), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace", timeout=seconds + 20)
    except FileNotFoundError:
        raise Trouble("There is no program rpicam-raw here") from None
    except subprocess.TimeoutExpired:
        raise Silent("The camera doesn't answer any more. Switch off and on again") from None
    if p.returncode or not out.exists() or not out.stat().st_size:
        raise complaint(p.stderr)
    text = told.read_text() if told.exists() else ""
    told.unlink(missing_ok=True)
    of = lambda key: np.array([float(v) for v in re.findall(rf'"{key}": *(-?[\d.]+)', text)])
    own, share = split(gain)
    exposure, analogue, wanted, remarks = of("ExposureTime"), of("AnalogueGain"), SHUTTER[over] * share, []
    lost = int(np.maximum(np.round(np.diff(of("SensorTimestamp")) * 60e-9 / over) - 1, 0).sum())
    if lost:
        remarks.append(f"{lost} lost on the way")
    if len(exposure) and abs(np.median(exposure) - wanted) > max(0.03 * wanted, 30):
        remarks.append(f"exposed for {np.median(exposure) / 1000:.2f} ms instead of {wanted / 1000:.2f}")
    if len(analogue) and abs(np.median(analogue) / own - 1) > 0.1:
        remarks.append(f"gain {np.median(analogue):.1f} instead of {own}")
    warm = of("SensorTemperature")
    return {"remarks": remarks, "sensor": round(float(np.median(warm)), 1) if len(warm) else None}


def high_conversion():
    """The driver has a switch for the sensor's quiet mode, and it is off at first. Returns whether it was found."""
    for at in sorted(pathlib.Path("/dev").glob("v4l-subdev*")) or [pathlib.Path("/dev/v4l-subdev0")]:
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            has = re.search(r"^\s*(\w*hcg\w*)", subprocess.run(["v4l2-ctl", "-d", str(at), "--list-ctrls"], capture_output=True, text=True, timeout=5).stdout, re.M | re.I)
            if has and subprocess.run(["v4l2-ctl", "-d", str(at), "--set-ctrl", f"{has[1]}=1"], capture_output=True, timeout=5).returncode == 0:
                return True
    return False


def looks(light):
    """At how many steps above black a picture of these stands for the goggle's light meter."""
    return 90 * np.sinh(tables.brightness(np.clip(light, 0, 4095)).mean() / 255 * np.arcsinh(4095 / 90))


def goggles_gain(light, now):
    """The gain that the goggle's program would set, from a picture taken with the gain `now`."""
    at = looks(light) / now
    return next((gain for gain in GAINS + IN_LIGHT if at * gain <= RIGHT * (LESS if gain > now else 1)), IN_LIGHT[-1])


class Evening:
    """The folder with everything that was taken, and what is set on the page."""

    def __init__(self, at=None):
        self.home, self.fixed, self.ahead = pathlib.Path("evenings"), at, None
        self.kept = (at or self.home) / "set.json"
        self.set = {"lens": "long", "number": 1, "place": "1", "turned": False, "steps": 16.0, "whole": None}
        with contextlib.suppress(OSError, ValueError):
            self.set |= json.loads(self.kept.read_text())

    def now(self):
        """By the phone's clock: the Raspberry Pi has none that goes on while it is off."""
        return datetime.datetime.now() + datetime.timedelta(seconds=self.ahead or 0)

    @property
    def at(self):
        return self.fixed or self.home / f"{self.now() - datetime.timedelta(hours=12):%Y-%m-%d}"        # after midnight it is still the same evening

    def change(self, **new):
        self.set |= new
        self.kept.parent.mkdir(parents=True, exist_ok=True)
        keep(self.kept, self.set)

    def dark(self):
        """What the camera gave without light this evening, by gain: black, its own noise and its pattern, in steps."""
        with contextlib.suppress(OSError, ValueError):
            return json.loads((self.at / "dark" / "dark.json").read_text())

    def black(self, gain):
        return (self.dark() or {}).get(str(split(gain)[0]), {}).get("black", 200.0)

    def pattern(self, gain, size):
        """The camera's own, twice, from the pictures without light, with so many rows and columns. None before there are any."""
        with contextlib.suppress(OSError):
            return alike.middle(np.load(self.at / "dark" / "halves.npy").astype(np.float32) * (split(gain)[0] / FULL), *size)

    def shots(self):
        found = []
        for f in sorted(self.at.glob("*/about.json")):
            with contextlib.suppress(OSError, ValueError):
                seen = f.with_name("seen.json")
                found.append(json.loads(f.read_text()) | {"id": f.parent.name} | (json.loads(seen.read_text()) if seen.exists() else {}))
        return found


class Live(threading.Thread):
    """What the camera sees now: the mean of its last pictures, how bright it is, and how sharp at five places."""

    def __init__(self, evening):
        super().__init__(daemon=True)
        self.evening, self.camera, self.wanted = evening, threading.Lock(), threading.Event()
        self.process, self.trouble, self.gain, self.lift, self.count = None, "Waiting for the camera", GAINS[0], 1.0, 0
        self.mean = np.zeros(SIZES[0][::-1], np.float32)
        self.again()
        self.wanted.set()

    def again(self):
        """The sharpness is compared with the best so far. With a new lens it starts afresh, and with new pictures without light, because what they show is taken off."""
        self.five, self.anew = alike.five(self.evening.set["lens"]), True

    def run(self):
        while True:
            self.wanted.wait()
            with self.camera:
                try:
                    self.watch()
                except FileNotFoundError:
                    self.trouble = "There is no program rpicam-raw here"
                except Exception as e:                                          # it has to come back by itself, whatever it was
                    if self.wanted.is_set():
                        self.trouble = str(e) if isinstance(e, Trouble) else f"{type(e).__name__}: {e}"
            time.sleep(2 if self.trouble else 0.1)

    @contextlib.contextmanager
    def away(self):
        """Takes the camera for something else."""
        self.wanted.clear()
        if self.process:
            self.process.terminate()
        with self.camera:
            try:
                yield
            finally:
                self.wanted.set()

    def ready(self):
        """Waits until the camera has shown enough to know which gain is right."""
        end = time.time() + 10
        while self.trouble or self.count < 8:
            if time.time() > end:
                raise Trouble(self.trouble or "The camera isn't ready yet")
            time.sleep(0.1)

    def watch(self):
        """Until the gain has to change or something else wants the camera."""
        gain = self.gain
        with tempfile.TemporaryFile() as err, subprocess.Popen(words(SIZES[0], 4, gain, 0, "-"), stdout=subprocess.PIPE, stderr=err, bufsize=1 << 20) as p:
            self.process = p
            try:
                first, text = p.stdout.peek(1), os.pread(err.fileno(), 1 << 16, 0).decode(errors="replace")
                if not self.wanted.is_set():
                    return
                shape = re.search(r"Raw stream: (\d+)x(\d+) stride (\d+)", text)
                if not first or not shape:
                    raise complaint(text)
                wide, high, stride = map(int, shape.groups())
                if (wide, high) not in SIZES or stride < 2 * wide:
                    raise Trouble(f"The camera sends {wide} x {high} pixels, {stride} bytes in a row, instead of {preview.WANTED}. Is it the right driver?")
                if self.mean.shape != (high, wide):
                    self.mean = np.zeros((high, wide), np.float32)
                raw, black, self.count, self.trouble = np.empty((high, stride // 2), "<u2"), self.evening.black(gain), 0, None
                self.pairs, self.same, self.spread, self.light, self.dark = 0, *np.zeros((2, 5)), 1, self.evening.pattern(gain, (high, wide))
                self.bad = None if self.dark is None else alike.stuck(self.dark)
                unsteady = preview.UNSTEADY
                while self.wanted.is_set() and p.stdout.readinto(raw) == raw.nbytes:
                    if unsteady:
                        unsteady -= 1
                        continue
                    x = raw[:, :wide]
                    self.take_in(x if (x[::97] & 15).any() else x >> 4, round(black))                         # the Pi 5 puts the 12 bits at the upper end of the 16
                    if self.count % 8 == 0:
                        self.lift = self.brighter()
                        self.gain = goggles_gain(self.mean[::4, ::4] / 4, gain)
                        if self.gain != gain:
                            return
                if self.wanted.is_set():
                    raise complaint(os.pread(err.fileno(), 1 << 16, 0).decode(errors="replace"))
            finally:
                self.process = None
                p.terminate()

    def take_in(self, x, black):
        """A new picture. The sharpness multiplies the edges of one picture with those of the next: noise is never twice the same, so it falls out."""
        self.count += 1
        self.mean += (x - np.float32(black) - self.mean) * max(1 / self.count, 1 / 8)
        if self.count < 8:
            return
        if self.count % 8 == 0 or self.anew:
            light = float(self.mean[::8, ::8].mean())
            if self.anew or not 0.5 < light / self.light < 2:                                       # the cap is off, or somebody has switched on a lamp
                self.pairs, self.same, self.spread, self.light = 0, *np.zeros((2, 5)), max(light, 1)
            if self.anew:
                self.best, self.anew = np.zeros(5), False
            row, col = (n // 2 for n in self.mean.shape)
            self.squares, self.last = [np.s_[..., row + r - HALF:row + r + HALF, col + c - HALF:col + c + HALF] for r, c in self.five], None
            self.own = [0 if self.dark is None else alike.shared(*(self.square(self.dark, s) / alike.around(self.square(self.mean, s)))) for s in self.squares]
        now = [self.square(x, s) - np.float32(black) for s in self.squares]
        if np.mean(now) < 1:                                                                        # under the cap there is nothing to be sharp
            self.last = None
            return
        now = [alike.flat(x, alike.around(x), 3 if self.gain < LEAST else np.inf) for x in now]         # in the dark a lamp is the best to focus by, and longer exposures don't see it flicker
        if self.last:
            self.pairs += 1
            k = max(1 / self.pairs, 1 / 15)
            same = np.array([alike.shared(a, b) for a, b in zip(self.last, now)]) - self.own
            self.spread += ((same - self.same) ** 2 - self.spread) * k
            self.same += (same - self.same) * k
        self.last = now

    def square(self, x, s):
        """One of the five places, without the pixels that are never black."""
        return x[s] if self.bad is None else alike.healed(x[s].copy(), self.bad[s[1:]])

    def brighter(self):
        """As bright as the goggle would show it."""
        return preview.lift(self.mean, 0)

    def glare(self):
        """Is it too bright even for the shortest exposure?"""
        return self.gain == IN_LIGHT[-1] and self.count >= 8 and looks(self.mean[::8, ::8] / 4) > 4 * RIGHT

    def sharp(self):
        """How sharp the middle is, the left, the right, the top and the bottom, in percent of the best so far. None where there is nothing to tell it by."""
        if self.trouble or self.anew or self.count < 8 or self.pairs < 5:
            return [None] * 5
        sure = self.same > 5 * np.sqrt(self.spread / min(self.pairs, 30))       # the mean of so many pictures is that uncertain. The weights of all those before the last fifteen fade
        value = np.where(sure, self.same, 0)
        self.best = np.maximum(self.best, value)
        found = [round(100 * float(v / b)) if s else None for v, b, s in zip(value, self.best, sure)]
        return [found[i] for i in ((0, 2, 1, 4, 3) if self.evening.set["turned"] else range(5))]

    def electrons(self):
        """In a pixel of the very middle and a sixtieth of a second."""
        return float(alike.middle(self.mean, 60, 60).mean()) / 4 / (self.evening.set["steps"] * self.gain / GAINS[0])

    def jpeg(self, middle):
        x = self.mean
        x = alike.middle(x, 180, 320) if middle else (x[::2, ::2] + x[1::2, 1::2]) / 2
        way = -1 if self.evening.set["turned"] else 1
        return picture(np.round(tables.brightness(np.clip(x * self.lift, 0, 4095))).astype(np.uint8)[::way, ::way])


def picture(x):
    out = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(x)).save(out, "JPEG", quality=88)
    return out.getvalue()


def without_light(evening, live, say):
    """With the cap on, at every gain: black, the camera's own noise, and its pattern. An earlier one of the evening is kept: then the camera was colder."""
    found, folder, last, raw = {}, evening.at / "dark.new", evening.at / "dark", MEMORY / "dark.raw"
    steps = [(GAINS[0], 1), (GAINS[-1], 1), *((gain, 1) for gain in GAINS[1:-1]), (GAINS[0], 4)]        # the first two show whether it is dark
    with live.away():
        folder.mkdir(parents=True, exist_ok=True)
        for n, (gain, over) in enumerate(steps):
            say(f"Leave the cap on: {n + 1} of {len(steps)}")
            told = record(raw, over, gain, SECONDS[over])
            pictures = preview.Pictures([raw])
            mean, noise = preview.mean_and_noise(pictures)
            black, own = float(np.median(mean)), preview.usual(noise, pictures) ** 0.5
            near = np.abs(mean - black) < 5 * own
            uneven = float(np.sqrt(max(mean[near].var() - noise[near].mean() / len(pictures), 0)))
            if n == 0:
                first = black
            if n == 1 and first - black > 0.3 * evening.set["steps"]:
                raise Trouble("Light gets in: with more gain it is brighter. Is the cap on, and is it dense?")
            found[str(gain) if over == 1 else f"{gain}x{over}"] = {"black": round(black, 1), "own": round(own, 2), "pattern": round(uneven, 2), "sensor": told["sensor"]}
            if n == 0:
                alike.keep(folder, pictures, black)
            if gain == GAINS[0]:
                shutil.move(raw, folder / f"{over}.raw")
        found["time"] = f"{evening.now():%H:%M:%S}"
        keep(folder / "dark.json", found)
        if last.exists():
            last.rename(last.with_name("dark-" + evening.dark()["time"].replace(":", "")))
        folder.rename(last)
        live.again()


def shows_all(gain, small):
    """Does the mode that adds 2 x 2 pixels show as much as the one with every pixel? One maker calls it "cropped". None if it is too dark to tell."""
    raw, (rows, cols) = MEMORY / "big.raw", small.shape
    record(raw, 4, gain, 1.4, (2 * cols, 2 * rows))
    size = raw.stat().st_size
    wide = next((w for w in range(4 * cols, 8193, 8) if size % (w * 2 * rows) == 0), None)         # bytes in a row: it is filled up
    if not wide:
        raw.unlink()
        return None
    many = min(size // (wide * 2 * rows), 8)                                                        # the last ones: at first the camera isn't steady
    big = np.fromfile(raw, "<u2", many * rows * wide, offset=size - many * 2 * rows * wide).reshape(many, 2 * rows, -1)[:, :, :2 * cols].mean(0, dtype=np.float32)
    raw.unlink()

    def rough(x):
        """Coarse, and only what changes from place to place."""
        x = alike.binned(x, 10)
        return np.diff(np.log(np.maximum(x - x.min() + 0.05 * np.ptp(x), 1e-3)), axis=1).ravel()

    like = [float(np.corrcoef(rough(small), rough(x))[0, 1]) for x in (alike.binned(big, 2), alike.middle(big, rows, cols))]
    return None if max(like) < 0.3 else like[0] > like[1]


def take(evening, live, say):
    """One place with one lens: a second as the goggle sees it while the head moves, and three as while it is still."""
    dark, s = evening.dark(), dict(evening.set)
    if not dark:
        raise Trouble("First the pictures without light, please: put the cap on")
    live.ready()
    if shutil.disk_usage(evening.at).free < FREE:
        raise Trouble("The card is full")
    remarks, gain, number = [], live.gain, 1 + max((int(f.name[:2]) for f in evening.at.glob("[0-9][0-9]-*")), default=0)
    with live.away():
        if s["whole"] is None:
            say("Looking whether the small mode shows everything")
            evening.change(whole=shows_all(gain, live.mean))
        for over in SHUTTER:
            say("Hold still, a second" if over == 1 else "Hold still, four seconds")
            told = record(MEMORY / f"{over}.raw", over, gain, SECONDS[over])
            remarks += [f"{over} x: {r}" for r in told["remarks"]]
    folder = evening.at / f"{number:02d}-{re.sub(r'[^A-Za-z0-9]+', '-', s['place']).strip('-') or 'place'}-{s['lens']}-{s['number']}"
    folder.mkdir(parents=True, exist_ok=True)
    say("Onto the card")
    for over in SHUTTER:
        shutil.move(MEMORY / f"{over}.raw", folder / f"{over}.raw")
    empty = dark[str(split(gain)[0])]
    about = {k: s[k] for k in ("lens", "number", "place", "turned", "steps")} | {"gain": gain, "black": round(empty["black"]), "own": empty["own"], "time": f"{evening.now():%H:%M}",
                                                                      "sensor": told["sensor"], "remarks": remarks}
    keep(folder / "about.json", about)
    return folder


def shown(folder, about, unit, over):
    """What the goggle would make of the pictures that were exposed for the time of 1 or 4: all of the view, and its middle."""
    pictures = preview.Pictures([folder / f"{over}.raw"], unit.rows // 2 + 2, about["turned"])
    mean, noise = preview.mean_and_noise(pictures)
    if over == 1:
        alike.keep(folder, pictures, about["black"])
    gain, share = split(about["gain"])
    try:
        steps = preview.camera(mean, noise, about["black"])[0]
        measured = round(steps * FULL / gain, 2), round(about["own"] / steps, 2)
    except SystemExit:                                                          # evenly bright: then as the last pictures said
        steps, measured = about["steps"] * gain / FULL, None
    own = about["own"] / steps
    eye = preview.Goggle(unit, about["black"], steps, own, over)
    light = (mean - about["black"]) / over
    eye.meter(np.maximum(light + about["black"], 0))
    for x in itertools.islice(pictures, SETTLED[over]):
        last = eye.next(eye.mended(x))
    for name, view in (("all", (20, 1440, 980)), ("middle", (40, 1120, 760))):
        (folder / f"{over}-{name}.jpg").write_bytes(picture(eye.straight(last, *view)))
    return {"light": round(float(np.median(light)) / steps / share, 2), "measured": measured}


def against(folder, about):
    """The first picture of this place through another lens of the same kind, and how this one looks beside it."""
    for f in sorted(folder.parent.glob("[0-9][0-9]-*/about.json")):
        first = json.loads(f.read_text())
        if f.parent.name < folder.name and all(first[k] == about[k] for k in ("place", "lens")) and first["number"] != about["number"] and f.with_name("halves.npy").exists():
            return {"number": first["number"]} | (alike.beside(f.parent, folder) or {"larger": None})


def show(folder):
    about = json.loads((folder / "about.json").read_text())
    unit = preview.goggle_with(about["lens"])
    free = re.search(r"MemAvailable: *(\d+)", pathlib.Path("/proc/meminfo").read_text())
    with concurrent.futures.ProcessPoolExecutor(2 if free and int(free[1]) > 1.2e6 else 1) as pool:       # each takes 320 MB, and the next pictures 440
        moving, still = pool.map(shown, *zip(*((folder, about, unit, over) for over in SHUTTER)))
    moving |= {"measured": moving["measured"] or still["measured"], "against": against(folder, about)}
    keep(folder / "seen.json", moving)


class Work(threading.Thread):
    """What takes a while, one after the other. What the goggle would show is worked out in a program of its own that lets the others go first."""

    def __init__(self, evening, live):
        super().__init__(daemon=True)
        self.evening, self.live, self.todo, self.busy, self.trouble, self.passes = evening, live, queue.Queue(), None, None, False
        self.showing, self.now_showing = queue.Queue(), None
        threading.Thread(target=self.show_all, daemon=True).start()

    def ask(self, what):
        if self.busy:
            return
        self.busy, self.trouble, self.passes = "Starting", None, False
        self.todo.put(what)

    def run(self):
        while True:
            what = self.todo.get()
            try:
                folder = what(self.evening, self.live, lambda text: setattr(self, "busy", text))
                if folder:
                    self.showing.put(folder)
            except Trouble as e:
                self.trouble, self.passes = str(e), isinstance(e, Silent)
            except (Exception, SystemExit) as e:                                # the evening has to go on
                self.trouble = f"{type(e).__name__}: {e}"
            finally:
                self.busy = None

    def told(self):
        """What went wrong. That the camera gave nothing is forgotten when it has worked again for ten seconds."""
        if self.passes and not self.live.trouble and self.live.count > 150:
            self.trouble, self.passes = None, False
        return self.live.trouble or self.trouble

    def show_all(self):
        for f in sorted(self.evening.fixed.glob("*/about.json") if self.evening.fixed else self.evening.home.glob("*/*/about.json")):          # what a former start left undone
            if not f.with_name("seen.json").exists():
                self.showing.put(f.parent)
        while True:
            folder = self.now_showing = self.showing.get()
            os.sync()                                                           # the raw pictures first, in case somebody pulls the plug
            p = subprocess.run(["nice", "-n", "10", sys.executable, __file__, "--show", str(folder)], capture_output=True, text=True)
            if p.returncode:
                self.trouble = f"{folder.name} could not be shown: {(p.stderr.strip().splitlines() or ['?'])[-1]}"
            else:
                measured = json.loads((folder / "seen.json").read_text()).get("measured")
                if measured:
                    self.evening.change(steps=measured[0])
            self.now_showing = None


class Page(http.server.BaseHTTPRequestHandler):
    evening = live = work = None

    def log_message(self, *_):
        pass

    def answer(self, body, kind="application/json", code=200):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "max-age=3600" if kind == "image/jpeg" and "/shot/" in self.path else "no-store")
        self.end_headers()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.wfile.write(body)

    def state(self):
        e, live, work = self.evening, self.live, self.work
        dark = e.dark()
        told = {**{k: e.set[k] for k in ("lens", "number", "place", "turned", "whole")}, "camera": bool(live), "clock": e.ahead is not None, "shots": e.shots(), "dark": dark and dark["time"][:5], "evening": e.at.name}
        if live:
            high, wide = live.mean.shape
            noise = round(dark[str(GAINS[0])]["own"] / e.set["steps"], 2) if dark and any(s.get("measured") for s in told["shots"]) else None
            told |= {"trouble": work.told(), "busy": work.busy, "gain": live.gain, "exposed": split(live.gain)[1], "electrons": live.electrons() if live.count else None, "sharp": live.sharp(),
                     "five": [[round(50 + 100 * c / wide, 1), round(50 + 100 * r / high, 1)] for r, c in live.five],
                     "showing": work.now_showing and work.now_showing.name, "waiting": work.showing.qsize(), "free": round(shutil.disk_usage(HERE).free / 1e9), "noise": noise, "glare": live.glare()}
        return told

    def do_GET(self):
        at = urllib.parse.urlsplit(self.path)
        if at.path == "/":
            return self.answer((HERE / "outside.html").read_bytes(), "text/html; charset=utf-8")
        if at.path == "/state":
            return self.answer(self.state())
        if at.path == "/now.jpg" and self.live:
            return self.answer(self.live.jpeg("middle" in at.query), "image/jpeg")
        if at.path.startswith("/shot/"):
            _, _, folder, name = (urllib.parse.unquote(at.path) + "///").split("/")[:4]
            if folder in {s["id"] for s in self.evening.shots()} and re.fullmatch(r"[14]-(all|middle)\.jpg", name) and (self.evening.at / folder / name).exists():
                return self.answer((self.evening.at / folder / name).read_bytes(), "image/jpeg")
        self.answer({"trouble": "There is no such page"}, code=404)

    def do_POST(self):
        at = urllib.parse.urlsplit(self.path)
        words, e = {k: v[0] for k, v in urllib.parse.parse_qs(at.query).items()}, self.evening
        if at.path == "/clock" and words.get("ms", "").isdigit():
            e.ahead = int(words["ms"]) / 1000 - time.time()
        elif at.path == "/set":
            new = {}
            if words.get("lens") in preview.g.LENSES:
                new["lens"] = words["lens"]
            if words.get("number") in ("1", "2", "3"):
                new["number"] = int(words["number"])
            if words.get("place"):
                new["place"] = words["place"][:40]
            if "turned" in words:
                new["turned"] = words["turned"] == "1"
            other = any(new.get(k, e.set[k]) != e.set[k] for k in ("lens", "number"))
            e.change(**new)
            if self.live and other:
                self.live.again()
        elif at.path == "/again" and self.live:
            self.live.again()
        elif at.path in ("/cap", "/take") and self.work:
            self.work.ask(without_light if at.path == "/cap" else take)
        elif at.path == "/off" and self.work:
            switch_off(self.work)
        self.answer(self.state())


def switch_off(work):
    """It may only do so by itself where its user may use sudo without a password, as on a fresh Raspberry Pi OS."""
    if subprocess.run(["sudo", "-n", "poweroff"], capture_output=True).returncode:
        work.trouble = "It may not switch itself off. Press the button on the Raspberry Pi twice"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--look", type=pathlib.Path, metavar="FOLDER", help="show the pictures of an evening, without a camera")
    p.add_argument("--out", type=pathlib.Path, help="folder for the evening; otherwise evenings/ and the date")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--show", type=pathlib.Path, help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.show:
        return show(a.show)
    os.environ["PATH"] = "/usr/local/bin:" + os.environ.get("PATH", "/usr/bin:/bin")        # some drivers put their own rpicam-raw there, and cron doesn't look for it
    if a.look and not a.look.is_dir():
        p.error(f"there is no folder {a.look}")
    try:
        server = http.server.ThreadingHTTPServer(("", a.port), Page)
    except OSError as e:
        p.error(f"port {a.port}: {e.strerror}. Does it run already?")
    Page.evening = Evening(a.look or a.out)
    if not a.look:
        print("The sensor's quiet mode (high conversion gain) is on." if high_conversion() else "The driver has no switch for the sensor's quiet mode (high conversion gain): look at the noise on the page.")
        Page.live = Live(Page.evening)
        Page.live.start()
        Page.work = Work(Page.evening, Page.live)
        Page.work.start()
    server.daemon_threads = True
    print(f"http://localhost:{server.server_address[1]}", flush=True)
    with contextlib.suppress(KeyboardInterrupt):
        server.serve_forever()


if __name__ == "__main__":
    main()
