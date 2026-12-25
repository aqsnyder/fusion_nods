#!/usr/bin/env python3
"""Runs gauge.py on a simulated chip that follows TI's manual: as TI delivers it, and with faulty wires and chips. Takes a second.

    python3 trial.py
"""
import contextlib
import io
import random
import struct
import sys

import gauge

VOLTS, AMPERES, CELSIUS = (3.712, 3.709), -1.02, 21.5           # what there is. What the chip makes of it is a little wrong


class Simulated:
    """What the bus shows of the chip (SLUUC81, 12.1.28 to 12.1.31 and 12.2.45)"""

    def __init__(self, settings, moved=0):
        self.chance, self.now, self.deaf, self.starts = random.Random(5), 0.0, 0.0, -9.0
        self.memory = bytearray(self.chance.randbytes(0x2000))
        for s in settings:
            self.put(s, s.ti, moved)
        self.asked, self.block, self.written, self.running, self.fault, self.transfers = 0, b"", [], 0, 0, 0
        self.missing = self.sealed = False
        self.unheard = self.garbled = self.spoilt = 0           # every n-th transfer, answer or block of ours
        self.stubborn = None                                    # an address that keeps what it holds

    def put(self, setting, value, moved=0):
        at = setting.address - 0x4000 + moved
        self.memory[at:at + setting.size] = setting.pack(value)

    def get(self, address, format):
        return struct.unpack_from(format, self.memory, address - 0x4000)[0]

    def wait(self, seconds):
        self.now += seconds

    def garble(self, data):
        data = bytearray(data)
        data[self.chance.randrange(len(data))] ^= 1 << self.chance.randrange(8)
        return bytes(data)

    def transfer(self, out, count=0):
        self.transfers += 1
        if self.missing or self.now < self.deaf or self.unheard and self.transfers % self.unheard == 0:
            raise OSError(121, "Remote I/O error")
        register, data = out[0], out[1:]
        if data and register != 0x00 and self.spoilt and self.transfers % self.spoilt == 0:
            data = self.garble(data)
        if register in (0x00, 0x3E) and len(data) == 2:
            self.asked = int.from_bytes(data, "little")
            if self.asked == 0x0041:
                self.deaf, self.starts, self.running = self.now + 0.3, self.now, self.get(0x43C0, "<H")
            elif self.asked == 0x0029:
                self.fault = 0
        elif register == 0x3E and data:
            self.block = data
        elif register == 0x60 and data == bytes((255 - sum(self.block) % 256, len(self.block) + 2)):
            self.store(int.from_bytes(self.block[:2], "little"), self.block[2:])
        return self.read(register, count)

    def store(self, address, data):
        self.written.append(address)
        self.deaf = self.now + 0.08                             # erasing takes up to 40 ms a page
        if address != self.stubborn and not self.sealed:
            self.memory[address - 0x4000:address - 0x4000 + len(data)] = data

    def read(self, register, count):
        if register == 0x3E and count:
            if 0x4000 <= self.asked < 0x6000:
                data = self.memory[self.asked - 0x4000:][:32]
            else:
                data = {0x0006: b"\x10\x12", 0x0051: bytes(4), 0x0053: struct.pack("<I", self.fault), 0x0054: struct.pack("<I", self.state()),
                        0x0071: struct.pack("<6H4h", *(round(v * 1e3) for v in self.volts()), 0, 0, 7421, 7420, 0, 0, 0, 0)}.get(self.asked, bytes(4))
            answer = struct.pack("<H", self.asked) + data
            answer = answer.ljust(34, b"\0") + bytes((255 - sum(answer) % 256, len(answer) + 2))
            self.asked += 32 if self.asked >= 0x4000 else 0     # so that the next answer goes on from there
            return self.garble(answer[:count]) if self.garbled and self.transfers % self.garbled == 0 else answer[:count]
        words = {0x06: round((CELSIUS + 3.2 + self.get(0x4015, "b") / 10 + 273.15) * 10), 0x0C: round(AMPERES * 985 * self.get(0x4006, "<f") / 1.19474) & 0xFFFF,
                 0x10: 5120, 0x12: 9870, 0x2C: 52}
        return struct.pack("<H", words.get(register, 0))[:count]

    def volts(self):
        return [v * 1.009 * self.get(0x4000, "<h") / 12101 for v in VOLTS]

    def state(self):
        on = self.running >> 4 & 1 and not self.fault
        return (6 if on else 0) | (3 if self.sealed else 1) << 8 | (self.now < self.starts + 1.4) << 24


def run(chip, *words):
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = gauge.main(list(words), lambda number: chip)
    return code, said.getvalue()


def as_listed(chip, settings):
    return all(chip.get(s.address, s.format) == s.unpack(s.pack(s.ours)) for s in settings)


def main():
    settings, bad = gauge.listed(), []
    changed = {s.address for s in settings if not s.same(s.ti, s.ours)}

    def case(what, well):
        print(f"{'  ' if well else '! '}{what}")
        if not well:
            bad.append(what)

    def written(chip):
        """A chip after our list has been written into it"""
        code, said = run(chip, "write")
        return code == 0 and as_listed(chip, settings) and "discharge on" in said and chip.written[-1] == gauge.SWITCHES_ON

    code, _ = run(None, "check")
    case("the list fits the board", code == 0)
    for name, value in (("OCD: Threshold", -6000), ("AOLD: Threshold", 0xF4), ("ASCD: Threshold 1", 0xF7), ("ASCD: Threshold 2", 0xE7), ("CC Gain", 3.58422), ("CUV: Threshold", 2700),
                        ("COV: Threshold High Temp", 4300), ("OTD: Threshold", 600), ("FET Options", 0x20), ("Enabled Protections D", 0x0C), ("T4 Temp", 55), ("Design Capacity mAh", 4400)):
        wrong = gauge.listed()
        next(s for s in wrong if s.name.endswith(": " + name)).ours = value
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                gauge.check(wrong)
            case(f"{name} = {value} isn't noticed", False)
        except gauge.Trouble:
            pass
    case("TI's own example for a block, SLUUC81 9.5: checksum 0A", gauge.checksum(bytes.fromhex("3500 23016745 AB89EFCD")) == 0x0A)

    new = Simulated(settings)
    code, said = run(new, "compare")
    case("a new chip: compare names what is missing, and writes nothing", code == 1 and said.count("instead of") == len(changed) and not new.written)
    case("a new chip: written, read back, the transistors last", written(new) and set(new.written) == changed)
    before = len(new.written)
    case("again: nothing left to write", run(new, "write")[0] == 0 and run(new, "compare")[0] == 0 and len(new.written) == before)

    code, said = run(new, "calibrate", "--volts", "3.712", "3.709", "--celsius", "21.5", "--amperes", "1.02")
    case("calibrated: 3.712 and 3.709 V, 1.02 A, 21.5 C", code == 0 and "3.712 V and 3.709 V" in said and "1.020 A" in said and "21.5 C" in said)
    before = len(new.written)
    code, said = run(new, "calibrate", "--volts", "3.172", "3.709")
    case("a meter misread by half a volt: refused", code == 1 and "voltage" in said and len(new.written) == before)
    qmax = next(s for s in settings if s.name.endswith("Qmax Cell 1"))
    new.put(qmax, 9712)
    case("what was calibrated and what the chip has learnt stays", run(new, "write")[0] == 0 and len(new.written) == before and new.get(qmax.address, "<h") == 9712)
    new.put(next(s for s in settings if s.address == 0x46CF), -6000)
    code, said = run(new, "compare")
    case("one value lost: compare names it, write puts it back", code == 1 and said.count("instead of") == 1 and "OCD" in said and run(new, "write")[0] == 0 and new.written[before:] == [0x46CF])
    new.fault = 1 << 1
    _, said = run(new, "show")
    case("off for good after a cell above 4.5 V, until clear", "above 4.5 V, for good" in said and "discharge off" in said and "discharge on" in run(new, "clear")[1])

    for what, faults in (("every seventh transfer unheard", {"unheard": 7}), ("every fifth answer with a wrong bit", {"garbled": 5}), ("every ninth of our blocks with a wrong bit", {"spoilt": 9}),
                         ("all three", {"unheard": 13, "garbled": 11, "spoilt": 17})):
        chip = Simulated(settings)
        vars(chip).update(faults)
        case(f"{what}: written all the same", written(chip))

    chip = Simulated(settings, moved=2)
    code, said = run(chip, "write")
    case("another version of the chip's program, everything two addresses further: refused", code == 1 and "neither" in said and not chip.written)
    chip = Simulated(settings)
    chip.sealed = True
    code, said = run(chip, "write")
    case("a sealed chip: said, nothing written", code == 1 and "sealed" in said and not chip.written)
    chip = Simulated(settings)
    chip.stubborn = 0x4006
    code, said = run(chip, "write")
    case("a value that isn't taken: named, and the pack stays off", code == 1 and "CC Gain" in said and gauge.SWITCHES_ON not in chip.written)
    chip = Simulated(settings)
    chip.missing = True
    code, said = run(chip, "show")
    case("no chip, or a sleeping one: said", code == 1 and "doesn't answer" in said)
    print(f"{len(bad)} faults")
    return len(bad) > 0


if __name__ == "__main__":
    sys.exit(main())
