#!/usr/bin/env python3
"""The settings of U2, the chip that protects, balances and measures the battery's cells (TI BQ28Z610-R1). settings.csv lists them with their
reasons. This program checks the list against the board, and brings it into the chip from a Raspberry Pi over three wires. Python alone is enough.

    python3 gauge.py            # no chip needed: does the list fit this board's resistors, its fuse and the cells?
    python3 gauge.py write      # writes what differs, reads all of it back, and only then switches the pack on
    python3 gauge.py calibrate --volts 3.712 3.709 --celsius 21.5     # what a meter shows from W3 to W2 and from W2 to W1, and the air beside TH1
    python3 gauge.py show       # what the chip measures, and what it says about itself
    python3 gauge.py compare    # reads only
    python3 gauge.py clear      # after a fault that keeps the pack off for good: a cell above 4.5 V, or two pairs 0.5 V apart

Wires: the Raspberry Pi's pin 3 (SDA) to TP6, pin 5 (SCL) to TP5, pin 6 (ground) to TP7. "sudo raspi-config" switches I2C on.
The chip sleeps until it has seen a charger: once the cells, or a supply in their place, are connected, plug 5 V into the USB-C socket.

Addresses, types and commands: TI SLUUC81, https://www.ti.com/lit/ug/sluuc81/sluuc81.pdf, chapters 11 to 14 and appendix A.
trial.py runs all of it on a simulated chip.
"""
import argparse
import csv
import ctypes
import fcntl
import os
import pathlib
import re
import struct
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
DEVICE, TRIES = 0x55, 25
FORMATS = {"I1": "b", "U1": "B", "H1": "B", "I2": "<h", "U2": "<H", "H2": "<H", "F4": "<f"}
CELL_GAIN, CC_GAIN, CAPACITY_GAIN, TEMPERATURE_OFFSET, SWITCHES_ON = 0x4000, 0x4006, 0x400A, 0x4015, 0x43C0      # settings with a part of their own
CHEMISTRY, FORGET_FAULTS, RESET, FAULTS, FAULTS_FOR_GOOD, STATE, VOLTAGES = 0x0006, 0x0029, 0x0041, 0x0051, 0x0053, 0x0054, 0x0071
FAULT = {0: "a cell is empty", 1: "a cell above 4.25 V", 2: "too much current from the charger", 4: "more than 4 A", 6: "more than 6.5 A",
         8: "short circuit while charging", 10: "short circuit", 12: "too hot to charge", 13: "too hot", 26: "too cold to charge", 27: "too cold"}
FAULT_FOR_GOOD = {1: "a cell was above 4.5 V", 11: "the two pairs differed by 0.5 V at rest", 12: "the two pairs differed by 0.5 V at rest"}
AMPERE_HOURS = 298261.6178                                      # the capacity gain for a CC gain of 1
# Molicel's INR21700-P50B: https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf . Its maker stops a charge at 70 C and a discharge
# at 80 C, measured on the cell
FULL, MOST, EMPTY, HOURS, SIDE_BY_SIDE, CHARGED, USED = 4.2, 4.25, 2.5, 5.0, 2, (-20, 70), (-40, 80)
MELTS = 5.566                                                   # A2s, F1: https://www.digikey.com/en/products/result?keywords=0451005.MRL
SHORT = 140                                                     # A, in a dead short circuit (../battery-board.spice.toml)


class Trouble(Exception):
    pass


class Setting:
    def __init__(self, row):
        self.address, self.format, self.name, self.unit = int(row["address"], 16), FORMATS[row["type"]], row["name"], row["unit"]
        self.bits, self.start_only, self.size = row["type"][0] == "H", row["start_only"] == "yes", struct.calcsize(FORMATS[row["type"]])
        number = float if row["type"] == "F4" else lambda text: int(text, 0)
        self.ti, self.ours = number(row["ti"]), number(row["ours"])

    def pack(self, value):
        return struct.pack(self.format, value)

    def unpack(self, data):
        return struct.unpack(self.format, data)[0]

    def same(self, a, b):
        return self.pack(a) == self.pack(b)

    def say(self, value):
        return f"0x{value:0{2 * self.size}X}" if self.bits else f"{value:g} {self.unit}".strip()

    def __str__(self):
        return f"0x{self.address:04X} {self.name}"


def listed():
    with open(HERE / "settings.csv", newline="", encoding="utf-8") as f:
        return [Setting(row) for row in csv.DictReader(f)]


# --- the list against the board ---

def ohms(text):
    """5k76, 909R, 3m or 5A as a number"""
    whole, unit, rest = re.fullmatch(r"(\d+)([RkMmA])(\d*)", text).groups()
    return float(f"{whole}.{rest or 0}") * {"R": 1, "A": 1, "k": 1e3, "M": 1e6, "m": 1e-3}[unit]


def parts():
    text = "".join((HERE.parent / f"{sheet}.kicad_sch").read_text(encoding="utf-8") for sheet in ("charger", "cells"))
    return {name: ohms(value) for name, value in re.findall(r'\(property "Reference" "([RF]\d+)".*?\(property "Value" "(\w+)', text, re.S)}


def check(settings):
    """Everything has to stop in its turn: first the charger, the output or the goggle, then this chip, and the fuse last"""
    part, bad = parts(), []

    def at(name):
        return next(s.ours for s in settings if s.name.endswith(": " + name))

    def note(well, what, text):
        print(f"{'  ' if well else '! '}{what}: {text}")
        if not well:
            bad.append(what)

    def order(what, unit, *steps):
        """The steps in the order in which they have to come, each with who acts there"""
        note(all(a[0] <= b[0] for a, b in zip(steps, steps[1:])), what, ", ".join(f"{who} {value:.4g}" for value, who in steps) + f" {unit}")

    def equal(what, a, b):
        note(abs(a / b - 1) < 0.002, what, f"{a:.5g}, wanted {b:.5g}")

    def bits(name, *on, off=()):
        note(all(at(name) >> n & 1 for n in on) and not any(at(name) >> n & 1 for n in off), name, f"0x{at(name):02X}")

    charge, limit, opens = part["R3"] / 3810, 2000 / part["R10"] + 0.04, 1.1 * (1 + part["R8"] / part["R9"]) / 2
    for name in ("COV: Threshold {} Temp", "COV: Recovery {} Temp", "{} Temp Charging: Voltage"):
        four = sorted(at(name.format(where)) for where in ("Low", "Standard", "High", "Rec"))
        note(four[0] == four[3], name.format("the same at any"), f"{four[0]} to {four[3]} mV")
    equal("a full cell, V", at("Standard Temp Charging: Voltage") / 1e3, FULL)
    order("a cell's highest voltage", "V", (at("COV: Recovery Standard Temp") / 1e3, "again"), (FULL * 1.005, "charger"),
          (at("COV: Threshold Standard Temp") / 1e3, "this chip"), (MOST, "cell"), (at("SOV: Threshold") / 1e3, "for good"))
    order("a cell's lowest voltage", "V", (at("Shutdown Voltage") / 1e3, "asleep"), (EMPTY, "cell"), (at("CUV: Threshold") / 1e3, "this chip"), (opens, "U3"),
          (at("CUV: Recovery") / 1e3, "again"), (at("Term Voltage") / 2e3, "goggle"))
    order("current out", "A", (limit * 1.09, "U3"), (-at("OCD: Threshold") / 1e3, "this chip"), (part["F1"], "F1"))
    order("current in", "A", (charge * 1.1, "charger"), (at("OCC: Threshold") / 1e3, "this chip"))
    order("end of a charge", "mA", (charge * 100, "charger"), (at("Charge Term Taper Current"), "this chip"))
    order("too hot to charge", "C", (at("OTC: Recovery") / 10, "again"), (60, "charger"), (at("T4 Temp"), "T4"), (at("OTC: Threshold") / 10, "this chip"), (CHARGED[1], "cell"))
    order("too cold to charge", "C", (CHARGED[0], "cell"), (at("UTC: Threshold") / 10, "this chip"), (at("UTC: Recovery") / 10, "again"), (0, "charger"))
    order("too hot", "C", (60, "in use"), (at("OTD: Recovery") / 10, "again"), (at("OTD: Threshold") / 10, "this chip"), (USED[1], "cell"))
    # The fast limits: amperes, and the longest time until the transistors are open. The chip may take 160 us to notice, its delays are right to 10 %, and
    # the gates need 30 us
    bits("AFE Protection Control", 4, 5, 6, off=(0, 1, 7))
    fast = [(8.3 + 2.78 * (at("AOLD: Threshold") & 15), (1 + 2 * (at("AOLD: Threshold") >> 4)) * 1e-3)]
    fast += [(22.2 + 11.1 * (at(f"ASCD: Threshold {n}") & 7), (at(f"ASCD: Threshold {n}") >> 4) * step) for n, step in ((1, 61e-6), (2, 30.5e-6))]
    fast = [(millivolts * 1e-3 / part["R24"], delay * 1.1 + 190e-6) for millivolts, delay in fast]
    order("more than U3 lets through", "A", (-at("OCD: Threshold") / 1e3, "after 6 s"), *((amperes, f"after {delay * 1e3:.2g} ms") for amperes, delay in fast))
    for (_, delay), most in zip(fast, (fast[1][0], fast[2][0], SHORT)):
        order(f"a short circuit of up to {most:.0f} A", "A2s", (most ** 2 * delay, "this chip"), (MELTS, "F1"))
    equal("amperes for each count, times R24", at("CC Gain") * part["R24"], 3.58422e-3)
    equal("ampere-hours for each count", at("Capacity Gain"), at("CC Gain") * AMPERE_HOURS)
    equal("capacity, mAh", at("Design Capacity mAh"), HOURS * SIDE_BY_SIDE * 1e3)
    equal("what the pack begins with, mAh", at("Qmax Pack"), at("Design Capacity mAh"))
    equal("energy, 0.01 Wh", at("Design Capacity cWh"), at("Design Capacity mAh") * at("Design Voltage") * 1e-4)
    for n, extra in ((1, 0), (2, part["R20"])):
        equal(f"seconds to balance 1 mAh of pair {n}", at(f"Bal Time/mAh Cell {n}"), 3.6 / (0.6875 * 3.7 / (part["R21"] + extra + 150)))
        equal(f"what pair {n} begins with, mAh", at(f"Qmax Cell {n}"), at("Design Capacity mAh"))
    bits("Mfg Status Init", 3, 4, 5, 6)
    bits("FET Options", 2, 6, off=(5,))
    bits("Enabled Protections A", 0, 1, 2, 4)
    bits("Enabled Protections B", 4, 5)
    bits("Enabled Protections D", 2, off=(3,))
    bits("Enabled PF A", 1)
    bits("Enabled PF B", 3)
    bits("Temperature Enable", 1, off=(0,))
    bits("DA Configuration", 0, 4)
    bits("Balancing Configuration", 0)
    bits("I2C Configuration", off=(0,))
    bits("Power Config", off=(0,))
    bits("Load Mode", 0)
    taken = [a for s in settings for a in range(s.address, s.address + s.size)]
    note(len(taken) == len(set(taken)), "settings", f"{len(settings)}, {sum(not s.same(s.ti, s.ours) for s in settings)} of them not as TI delivers the chip")
    if bad:
        raise Trouble("Not in order: " + "; ".join(bad))


# --- the chip ---

class Message(ctypes.Structure):                                # Linux's struct i2c_msg
    _fields_ = [("address", ctypes.c_uint16), ("flags", ctypes.c_uint16), ("length", ctypes.c_uint16), ("data", ctypes.POINTER(ctypes.c_uint8))]


class Messages(ctypes.Structure):                               # and its struct i2c_rdwr_ioctl_data
    _fields_ = [("messages", ctypes.POINTER(Message)), ("count", ctypes.c_uint32)]


class Bus:
    """One of the computer's I2C buses, by the kernel's own call, so that nothing has to be installed"""
    wait = staticmethod(time.sleep)

    def __init__(self, number):
        self.file = os.open(f"/dev/i2c-{number}", os.O_RDWR)

    def transfer(self, out, count=0):
        """Sends some bytes, and reads `count` in the same breath"""
        send, back = (ctypes.c_uint8 * len(out))(*out), (ctypes.c_uint8 * count)()
        both = (Message * 2)(Message(DEVICE, 0, len(out), send), Message(DEVICE, 1, count, back))
        fcntl.ioctl(self.file, 0x0707, Messages(both, 2 if count else 1))
        return bytes(back)


def checksum(data):
    return ~sum(data) & 255


class Chip:
    def __init__(self, bus):
        self.bus = bus

    def transfer(self, out, count=0):
        """While the chip writes into its memory it doesn't answer. Then once more"""
        for _ in range(TRIES):
            try:
                return self.bus.transfer(bytes(out), count)
            except OSError:
                self.bus.wait(0.02)
        raise Trouble("The gauge doesn't answer. Are the wires right, SDA to TP6, SCL to TP5? Has it seen a charger since the cells were connected?")

    def word(self, register, format="<H"):
        return struct.unpack(format, self.transfer([register], 2))[0]

    def command(self, number):
        self.transfer([0x00, number & 255, number >> 8])

    def block(self, number, count):
        """The answer to a question, or what stands in the chip's memory from an address on"""
        for _ in range(TRIES):
            self.transfer([0x3E, number & 255, number >> 8])
            self.bus.wait(0.01)
            got = self.transfer([0x3E], 36)
            length = got[35]
            if got[0] | got[1] << 8 == number and count + 4 <= length <= 36 and got[34] == checksum(got[:length - 2]):
                return got[2:2 + count]
        raise Trouble(f"The gauge's answer to 0x{number:04X} is garbled")

    def flags(self, number):
        return int.from_bytes(self.block(number, 4), "little")

    def measured(self):
        """Volts of both pairs, amperes into the cells, degrees Celsius"""
        first, second = struct.unpack("<HH", self.block(VOLTAGES, 4))
        return first * 1e-3, second * 1e-3, self.word(0x0C, "<h") * 1e-3, self.word(0x06) * 0.1 - 273.15

    def read(self, settings):
        memory = {}
        for s in sorted(settings, key=lambda s: s.address):
            if any(a not in memory for a in range(s.address, s.address + s.size)):
                memory |= dict(enumerate(self.block(s.address, 32), s.address))
        return {s: s.unpack(bytes(memory[a] for a in range(s.address, s.address + s.size))) for s in settings}

    def store(self, setting, value):
        block = struct.pack("<H", setting.address) + setting.pack(value)
        self.transfer(b"\x3E" + block)
        self.transfer(bytes((0x60, checksum(block), len(block) + 2)))
        self.bus.wait(0.1)

    def restart(self):
        self.command(RESET)
        self.bus.wait(1)
        for _ in range(TRIES):
            if not self.flags(STATE) >> 24 & 1:                 # it is still measuring for the first time
                return
            self.bus.wait(0.2)
        raise Trouble("The gauge has restarted but doesn't get ready")


def differing(chip, settings):
    """What isn't as listed. Where the list only gives a start, anything will do but what TI put there"""
    now = chip.read(settings)
    return {s: now[s] for s in settings if not s.same(now[s], s.ours) and (s.same(now[s], s.ti) or not s.start_only)}


def compare(chip, settings):
    wrong = differing(chip, settings)
    for s, value in wrong.items():
        print(f"! {s}: {s.say(value)} instead of {s.say(s.ours)}")
    print(f"{len(settings) - len(wrong)} of {len(settings)} settings are as listed")
    return not wrong


def settle(chip, settings):
    """Writes what differs until nothing does"""
    for _ in range(8):
        wrong = differing(chip, settings)
        if not wrong:
            return
        for s in wrong:
            chip.store(s, s.ours)
    raise Trouble("Not taken: " + "; ".join(map(str, wrong)) + ". So the pack was not switched on")


def write(chip, settings):
    if chip.flags(STATE) >> 8 & 3 == 3:
        raise Trouble("The gauge is sealed and takes no settings. Its two keys open it: TI SLUUC81, 9.5")
    now = chip.read(settings)
    strange = [s for s in settings if not s.start_only and not s.same(now[s], s.ti) and not s.same(now[s], s.ours)]
    if len(strange) > len(settings) // 5:
        raise Trouble(f"{len(strange)} of {len(settings)} places hold neither TI's value nor ours: another chip, or another version of its program? Nothing was written")
    settle(chip, [s for s in settings if s.address != SWITCHES_ON])
    settle(chip, [s for s in settings if s.address == SWITCHES_ON])
    chip.restart()
    if not compare(chip, settings):
        raise Trouble("After its restart the gauge holds something else than was written")


def calibrate(chip, settings, volts, celsius, amperes):
    """Brings what the chip measures to what a meter shows"""
    at, (first, second, current, degrees), new = {s.address: s for s in settings}, chip.measured(), {}
    now = chip.read(at.values())

    def correct(what, address, ratio, most):
        if abs(ratio - 1) > most:
            raise Trouble(f"{what}: the chip is {ratio - 1:+.1%} from the meter, more than it can be. Nothing was changed")
        return now[at[address]] * ratio

    if volts:
        new[CELL_GAIN] = round(correct("voltage", CELL_GAIN, (volts[0] / first + volts[1] / second) / 2, 0.025))
    if amperes:
        new[CC_GAIN] = correct("current", CC_GAIN, amperes / max(abs(current), 1e-3), 0.05)
        new[CAPACITY_GAIN] = new[CC_GAIN] * AMPERE_HOURS
    if celsius is not None:
        new[TEMPERATURE_OFFSET] = round(now[at[TEMPERATURE_OFFSET]] + (celsius - degrees) * 10)
        if abs(new[TEMPERATURE_OFFSET]) > 100:
            raise Trouble(f"temperature: the chip is {degrees - celsius:+.1f} C from the thermometer, more than it can be. Nothing was changed")
    for address, value in new.items():
        for _ in range(3):
            if not at[address].same(chip.read([at[address]])[at[address]], value):
                chip.store(at[address], value)
        print(f"{at[address]}: {at[address].say(chip.read([at[address]])[at[address]])}")
    chip.bus.wait(2)


def show(chip, settings):
    state, faults, for_good, chemistry = chip.flags(STATE), chip.flags(FAULTS), chip.flags(FAULTS_FOR_GOOD), int.from_bytes(chip.block(CHEMISTRY, 2), "little")
    first, second, amperes, degrees = chip.measured()
    said = [FAULT.get(n, f"fault {n}") for n in range(32) if faults >> n & 1] + [FAULT_FOR_GOOD.get(n, f"fault {n}") + ", for good" for n in range(32) if for_good >> n & 1]
    print(f"cells        {first:.3f} V and {second:.3f} V" + (f": {abs(first - second) * 1e3:.0f} mV apart!" if abs(first - second) > 0.05 else ""))
    print(f"current      {abs(amperes):.3f} A" + (" into the cells" if amperes > 0 else " out of the cells" if amperes < 0 else ""))
    print(f"temperature  {degrees:.1f} C")
    print(f"left         {chip.word(0x10) * 1e-3:.2f} of {chip.word(0x12) * 1e-3:.2f} Ah, {chip.word(0x2C)} %")
    print(f"transistors  charge {'on' if state >> 2 & 1 else 'off'}, discharge {'on' if state >> 1 & 1 else 'off'}")
    print(f"faults       {'; '.join(said) or 'none'}")
    print(f"chemistry    {chemistry:04X}" + (": as TI delivers it, for cells of lithium cobalt oxide. Hours and per cent are wrong until ours is in (../README.md)" if chemistry == 0x1210 else ""))
    gain = next(s for s in settings if s.address == CELL_GAIN)
    if gain.same(chip.read([gain])[gain], gain.ti):
        print("calibration  not done: its volts may be 1.4 % wrong. See calibrate")


def main(argv=None, bus=Bus):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", nargs="?", default="check", choices=("check", "write", "calibrate", "show", "compare", "clear"))
    parser.add_argument("--volts", type=float, nargs=2, metavar=("W3-W2", "W2-W1"), help="calibrate: the two pairs of cells, by a meter")
    parser.add_argument("--celsius", type=float, help="calibrate: the temperature beside TH1, after an hour in the same room")
    parser.add_argument("--amperes", type=float, help="calibrate: a steady current of 1 A or more, by a meter")
    parser.add_argument("--bus", type=int, default=1, help="number of the I2C bus")
    given, settings, well = parser.parse_args(argv), listed(), True
    try:
        if given.what == "check":
            check(settings)
            return 0
        chip = Chip(bus(given.bus))
        if given.what == "write":
            write(chip, settings)
        elif given.what == "calibrate":
            calibrate(chip, settings, given.volts, given.celsius, given.amperes)
        elif given.what == "compare":
            well = compare(chip, settings)
        elif given.what == "clear":
            show(chip, settings)
            chip.command(FORGET_FAULTS)
            chip.restart()
        if given.what != "compare":
            show(chip, settings)
        return 0 if well else 1
    except (Trouble, OSError) as e:
        print(f"! {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
