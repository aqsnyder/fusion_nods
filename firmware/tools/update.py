#!/usr/bin/env python3
"""Puts new software into the closed goggle, through its battery socket.

    python3 tools/update.py make goggle.zip --fpga picture.hex      from the programs that build.py has made, and Efinity's file
                            [--calibration calibration.bin]         only if this program needs another one, or the goggle was measured
                            [--bench]                               for the bought board on the bench: neither takes the other's
    python3 tools/update.py show goggle.zip         what is in such a file
    python3 tools/update.py send goggle.zip         into the goggle
    python3 tools/update.py state                   what is in the goggle
    python3 tools/update.py back                    the goggle goes back to the version before
    python3 tools/update.py adapter                 puts the adapter's own program onto a Pico with MicroPython (needs mpremote)

For the last four connect the adapter (adapter/main.py) to this computer. For "send", "state" and "back" take the pack off the battery cable and put
the adapter's plug there. The goggle notices that by itself and begins to ask. It asks and this program answers, never the other way round, so either
of them can be stopped and started again at any time. Needs pyserial.

An update goes into the place of the older one of the two programs that the goggle holds. What was running before stays until the new one
has shown a picture for ten seconds, and is back by itself if that doesn't happen. A calibration can hold what may not be published (see
tools/calibration.py), and then such a file may not either.
"""
import argparse
import json
import pathlib
import random
import struct
import subprocess
import sys
import time
import zipfile
import zlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build  # noqa: E402

LOADER = 1                                                  # loader/wire.h, as everything down to RESULTS
PARTS = ["program_a", "program_b", "calibration", "design"]
FILES = {"program_a": "program_a.bin", "program_b": "program_b.bin", "calibration": "calibration.bin", "design": "fpga.bin"}
WORDS = {"program_a": "the program", "program_b": "the program", "calibration": "the calibration", "design": "the FPGA's design"}
MOST = {"program_a": build.PROGRAM, "program_b": build.PROGRAM, "calibration": 63 * 2048, "design": 0x600000}
BOARDS = {build.number("BOARD_A"): "board A", build.number("BENCH"): "the bench"}
PIECE, HELLO = 4096, 0
WAIT, UPDATE, BACK = range(3)
QUESTION, STATE, LABEL = struct.Struct("<5I"), struct.Struct("<2Ii4I64s64sI"), struct.Struct("<8I28sI")
ORDER = struct.Struct("<4I8I28s")
TRIES, PROVEN, UNWANTED = 5, 1 << 5, 1 << 6                 # drivers/place.h
RESULTS = ["nothing yet",
           "The update is in the goggle.",
           "called off",
           "This update is for another board.",
           "A part of this update is too large, or it has no program.",
           "This program needs a new calibration, and the update has none: make it again with --calibration.",
           "The goggle has no design for its FPGA yet, and the update has none: make it again with --fpga.",
           "The FPGA doesn't answer. Is the adapter's USB port strong enough?",
           "The FPGA loads its big design by itself. Its flash needs the first design (gateware/rtl/first) at its beginning, from the bench.",
           "The FPGA's flash doesn't answer.",
           "The FPGA's design didn't arrive as it was sent, or its flash is worn out. Try it once more.",
           "The calibration is damaged, or made for another program.",
           "The program didn't arrive as it was sent. Try it once more.",
           "The goggle goes back to the version before.",
           "There is no other version that the goggle could go back to."]
DONE, WENT_BACK = 1, 13
MARK = b"\0nod"
QUIET, BUSY = 5, 40                                         # seconds without a question, after which the user hears that nothing comes: before the first one, and
                                                            # later, when the goggle may be reading a large design back


# ---- the file ----

def picture(file):
    """The FPGA's design as Efinity writes it: a byte in each line, or as it is"""
    data = pathlib.Path(file).read_bytes()
    if pathlib.Path(file).suffix.lower() == ".hex":
        data = bytes(int(x, 16) for x in data.split())
    return data


def make(file, fpga=None, calibration=None, board="BOARD_A"):
    build.build(board)
    parts = {f"program_{p}": (build.OUT[board] / f"goggle_{p}.bin").read_bytes() for p in "ab"}
    parts["calibration"] = pathlib.Path(calibration).read_bytes() if calibration else b""
    parts["design"] = picture(fpga) if fpga else b""
    pack(file, build.version(), parts, board)


def pack(file, name, parts, board="BOARD_A"):
    if parts["calibration"] and struct.unpack_from("<4sI", parts["calibration"]) != (b"FNOD", build.layout()):
        sys.exit("this calibration is made for another program: make it again with tools/calibration.py")
    for p in PARTS:
        if len(parts[p]) > MOST[p]:
            sys.exit(f"{WORDS[p]} is too large: {len(parts[p]):,} bytes, and there is room for {MOST[p]:,}")
    about = {"board": build.number(board), "layout": build.layout(), "name": name, "made": time.strftime("%Y-%m-%d"),
             "parts": {p: {"bytes": len(parts[p]), "check": zlib.crc32(parts[p])} for p in PARTS}}
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("update.json", json.dumps(about, indent=1) + "\n")
        for p in PARTS:
            if parts[p]:
                z.writestr(FILES[p], parts[p])


def opened(file):
    with zipfile.ZipFile(file) as z:
        about = json.loads(z.read("update.json"))
        parts = {p: z.read(FILES[p]) if about["parts"][p]["bytes"] else b"" for p in PARTS}
    for p in PARTS:
        if (len(parts[p]), zlib.crc32(parts[p])) != (about["parts"][p]["bytes"], about["parts"][p]["check"]):
            sys.exit(f"{file} is damaged: {WORDS[p]} isn't what it was")
    return about, parts


def show(file):
    about, parts = opened(file)
    print(f"{about['name']}, made on {about['made']}, for {BOARDS.get(about['board'], 'another board')}")
    for p in PARTS[1:]:
        print(f"  {WORDS[p]:20s}{f'{len(parts[p]):,} bytes' if parts[p] else 'none: that in the goggle stays in use'}")


# ---- the goggle ----

def place(label, marks):
    """What the goggle says of one of its two places"""
    magic, number, size, _, _, slot, _, design, name, _ = LABEL.unpack(label)
    if not magic:
        return "empty"
    tries = sum(marks >> i & 1 for i in range(TRIES))
    trust = "called back" if marks & UNWANTED else "has shown a picture" if marks & PROVEN else "given up, because it never showed a picture" if tries == TRIES else f"on trial, {tries} of {TRIES} starts used"
    return f"{name.rstrip(bytes(1)).decode(errors='replace') or 'without a name'} (number {number}, {size:,} bytes, " + (f"the FPGA's design in slot {slot}, {design:,} bytes" if slot else "the FPGA's design from the bench") + f"): {trust}"


def tell(state):
    _, _, starts, _, _, *rest = state
    marks, labels = rest[:2], rest[2:4]
    for p in range(2):
        print(f"{'->' if starts == p else '  '} place {'AB'[p]}: {place(labels[p], marks[p])}")
    if starts < 0:
        print("   no program: the goggle doesn't start without an update")


class Goggle:
    """What stands behind the adapter's serial port. `order` is what it gets as an answer to its first question, and `parts` what it can ask for then"""

    def __init__(self, port, order=None, parts=None, bar=None):
        self.port, self.parts, self.bar = port, parts, bar
        self.number = random.randrange(1, 1 << 32)          # another one each time, so the same update can be sent again
        self.order = ORDER.pack(WAIT, *[0] * 11, b"") if order is None else order(self.number)
        self.came = b""
        self.patience = QUIET
        self.state = None
        port.write(bytes(PIECE + 64))                       # ends whatever a program before this one has left half said

    def question(self):
        """The next one, or None if nothing came for a while"""
        until = time.monotonic() + self.patience
        while time.monotonic() < until:
            at = self.came.find(MARK + b"q")
            if at >= 0 and len(self.came) >= at + 5 + 256:
                q, self.came = self.came[at + 5:at + 5 + 256], self.came[at + 5 + 256:]
                if zlib.crc32(q[:16]) == QUESTION.unpack_from(q)[4]:
                    self.patience = BUSY
                    return q
                continue
            self.came = self.came[-600:] + self.port.read(max(1, self.port.in_waiting))
        return None

    def answer(self, q, data):
        self.port.write(MARK + b"a" + struct.pack("<III", q[255], len(data), zlib.crc32(data, zlib.crc32(q[:16]))) + data)

    def serve(self, once=False):
        """Answers until the goggle has carried out the order (or, with `once`, has told how it is). Gives what came of it"""
        silent = False
        while True:
            q = self.question()
            if q is None:
                if not silent:
                    print("The goggle doesn't ask for anything. Is the adapter's plug at the end of the battery cable, in the pack's place? Then press a button on the goggle", flush=True)
                silent = True
                continue
            silent = False
            what, start, size, number, _ = QUESTION.unpack_from(q)
            if what == HELLO:
                known = zlib.crc32(q[32:32 + STATE.size - 4]) == STATE.unpack_from(q, 32)[-1]
                if known:
                    self.state = STATE.unpack_from(q, 32)
                    if once or self.state[3] == self.number:
                        self.answer(q, ORDER.pack(WAIT, *[0] * 11, b""))
                        return self.state[4]
                self.answer(q, self.order if known else ORDER.pack(WAIT, *[0] * 11, b""))        # the order only when it is clear that it can be followed
                continue
            data = b""
            if number == self.number and 0 < what <= len(PARTS) and start + size <= len(self.parts[PARTS[what - 1]]):
                data = self.parts[PARTS[what - 1]][start:start + size]
                if self.bar:
                    self.bar(PARTS[what - 1], start + size)
            self.answer(q, data)


class Bar:
    """One line for each part, while it is on its way"""

    def __init__(self, parts):
        self.parts, self.now, self.began = parts, None, 0

    def __call__(self, part, done):
        whole = len(self.parts[part])
        if part != self.now:
            self.now, self.began, self.first = part, time.monotonic(), done
        rate = (done - self.first) / max(time.monotonic() - self.began, 1e-3)
        left = f", {(whole - done) / rate:.0f} s left" if rate and done < whole else ""
        print(f"\r  {WORDS[part]}: {100 * done // whole} %{left}   ", end="\n" if done == whole else "", flush=True)


def connect():
    """The serial port of the first Pico"""
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        sys.exit("pyserial is missing: pip install pyserial")
    told = False
    while True:
        for p in list_ports.comports():
            if p.vid == 0x2E8A:                             # Raspberry Pi
                return serial.Serial(p.device, timeout=0.2)
        if not told:
            print("Waiting for the adapter: connect it to this computer")
        told = True
        time.sleep(0.5)


def first(port):
    """What is in the goggle before anything is changed"""
    print("Waiting for the goggle: take the pack off the battery cable and put the adapter's plug there")
    g = Goggle(port)
    g.serve(once=True)
    if g.state[0] != LOADER:
        sys.exit(f"The loader in this goggle speaks another language ({g.state[0]}) than this program ({LOADER}): take the tools/update.py that belongs to it")
    tell(g.state)
    return g.state


def send(file, port):
    about, parts = opened(file)
    state = first(port)
    if state[1] != about["board"]:
        sys.exit(f"This update is for {BOARDS.get(about['board'], 'another board')}, and this is {BOARDS.get(state[1], 'none that I know')}. Nothing was changed")
    print(f"Sending {about['name']}. The design takes a few minutes if the goggle doesn't have it already. Pulling the plug does no harm")
    sizes = [x for p in PARTS for x in (about["parts"][p]["bytes"], about["parts"][p]["check"])]
    g = Goggle(port, lambda n: ORDER.pack(UPDATE, n, about["board"], about["layout"], *sizes, about["name"].encode()[:27]), parts, Bar(parts))
    r = g.serve()
    print(RESULTS[r])
    tell(g.state)
    if r == DONE:
        print("Put the battery back and switch the goggle on. The new version stays once it has shown a picture for ten seconds. If it can't, the goggle\n"
              "goes back to the one before by itself, after five starts")
    return r != DONE


def back(port):
    first(port)
    g = Goggle(port, lambda n: ORDER.pack(BACK, n, *[0] * 10, b""))
    r = g.serve()
    print(RESULTS[r])
    tell(g.state)
    return r != WENT_BACK


def adapter(port):
    """Ends the program that runs there, if one does, and puts the one of this folder in its place"""
    port.write(bytes(PIECE + 64) + MARK + b"x")
    port.flush()
    time.sleep(0.5)
    name = port.port
    port.close()
    subprocess.run([sys.executable, "-m", "mpremote", "connect", name, "cp", str(HERE.parent / "adapter/main.py"), ":main.py", "+", "reset"], check=True)


def main(arguments=None, port=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["make", "show", "send", "state", "back", "adapter"])
    p.add_argument("file", nargs="?")
    p.add_argument("--fpga")
    p.add_argument("--calibration")
    p.add_argument("--bench", action="store_true")
    a = p.parse_args(arguments)
    if a.what in ("make", "show", "send") and not a.file:
        p.error(f"{a.what} needs the name of the file")
    if a.what == "make":
        make(a.file, a.fpga, a.calibration, "BENCH" if a.bench else "BOARD_A")
    if a.what in ("make", "show"):
        return show(a.file)
    port = port or connect()
    if a.what == "send":
        return send(a.file, port)
    if a.what == "state":
        first(port)
        return 0
    return back(port) if a.what == "back" else adapter(port)


if __name__ == "__main__":
    sys.exit(main())
