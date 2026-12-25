#!/usr/bin/env python3
"""Do the lists in this folder agree with the FPGA's design, with Efinix's pin table and with the boards as they are drawn? Then this writes
the tables of wires in docs/bench.md.

    python3 boards/pins.py            # checks, and writes the tables
    python3 boards/pins.py --check    # checks, and says whether the tables are up to date

kit.csv and board-a.csv say on which pin each port of the design lies, for the development kit and for board A; lanes.csv what the fast lanes
carry; clocks.csv where the clocks come in; wires.csv which wires the bench needs. kit-connectors.csv holds the kit's connectors P1 to P4, and
QSE1 to QSE3 of its FMC card (there J1 to J3), from tables 3 to 9 and 24 to 26 of
https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf and from the schematics of both.
"""
import csv
import pathlib
import re
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGE = ROOT / "docs/bench.md"

# Ports that end inside the FPGA: at Efinix's cores, at a clock generator, or as the switch of a pin that others pull at too
INSIDE = {"top": {"clk", "rst", "cam_valid", "cam_type", "cam_data", "scr_vs", "scr_hs", "scr_valid", "scr_px", "scl_low", "sda_low",
                  *(f"{bus}_{x}" for bus in ("ar", "aw") for x in ("valid", "ready", "addr")), "ar_len",
                  *(f"{bus}_{x}" for bus in ("r", "w", "b") for x in ("valid", "ready")), "r_last", "r_data", "w_data"},
          "first": {"clk", "pick", "enable", "go", "failed"}}
# What only the kit's own top has, and the nets of board A that lead there
KIT_ONLY = {"configured": ("output", {"CDONE"}), "powered": ("input", {"PWR_EN", "CRESET_N"}), "core_sync_dir": ("output", set())}
CLOCK_PINS = ("sck", "heat_clk")
# Where two pin headers of Efinix's cards lead: their pin -> the pin of the kit's connector
HEADERS = {"SPI card": ("P1", {"J1.1": 37, "J1.3": 39, "J1.5": 38, "J1.7": 32, "J1.9": 34, "J1.11": 40, "J3.2": 1, "J3.3": 5}),
           "expansion card": ("QSE2", {str(n): n for n in range(1, 41)})}
GROUND = (5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35, 36)     # of every QSE connector; 1 is 3.3 V and 3 is 5 V
# Board C's names for the FPGA's lines
BOARD_C = {"core_on": "HOST_PWR_EN", "core_sync": "HOST_EXT_SYNC", "core_sync_dir": "HOST_SYNC_DIR", "core_sin": "HOST_UART_RX",
           "core_sout": "HOST_UART_TX", "core_reset": "HOST_RESET_N", "heat_clk": "HOST_PCLK", "heat_vsync": "HOST_VSYNC",
           "heat_valid": "HOST_VALID", **{f"heat_data[{i}]": f"HOST_D{i}" for i in range(16)}}
# Where the wires end that lead to neither a card, a board of ours nor the microcontroller
ENDS = {"motion sensor": {"3V3": "+3V3", "GND": "GND", "CS": "IMU_SPI_CS_N", "SCK": "IMU_SPI_SCK", "SDI": "IMU_SPI_MOSI", "SDO": "IMU_SPI_MISO", "INT1": "IMU_INT1"},
        "front": {"button": "BTN1"}, "rear": {"button": "BTN2"}, "lower": {"button": "BTN3"}, "kit": {"J9.8": "CRESET_N"}}
# Where at least one wire has to end
NEEDED = {f"{place} {pin}" for place, pins in ENDS.items() for pin in pins} | {"microcontroller 3V3", "board C JP2.2", "adapter VBUS", "adapter GND"} | \
         {f"{eye} {what}" for eye in ("left", "right") for what in ("camera XMASTER", "camera XVS", "camera XHS", "camera GND", *(f"screen adapter {j}.{n}" for j in ("J4", "J5") for n in "123"),
                                                                   "screen adapter JP2.2")}
# What the microcontroller has no wire for: its board has a socket, keys and a header of its own, a computer loads the FPGA, there are no infrared lights,
# and the bench's program doesn't ask about supplies
WITHOUT = {"MCU_NRST", "MCU_BOOT0", "MCU_SWDIO", "MCU_SWCLK", "USB_MCU_N", "USB_MCU_P", "USB_SEL", "JTAG_TMS", "JTAG_TCK", "JTAG_TDO", "JTAG_TDI",
           "FLOOD_LEVEL", "SPOT_LEVEL", "ILLUM_ARM", "MUX_ST", "SYS_PG", "VBUS_SENSE"}
bad = []


def ok(right, *what):
    if not right:
        bad.append(" ".join(str(w) for w in what))


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ports(design):
    """The ports of a design, bit by bit, and whether each is an input or an output"""
    text = re.sub(r"//.*", "", (ROOT / f"gateware/rtl/{design}/{design}.sv").read_text(encoding="utf-8"))
    out, way, bits = {}, None, 1
    for part in re.search(r"\bmodule\b.*?\((.*?)\);", text, re.S)[1].split(","):
        first, name = re.fullmatch(r"\s*(?:(\w+ +logic[^a-z]*))?(\w+)\s*", part).groups()
        if first:
            way, size = first.split()[0], re.search(r"\[(\d+):0\]", first)
            bits = int(size[1]) + 1 if size else 0
        if name not in INSIDE[design]:
            out |= {f"{name}[{i}]": way for i in range(bits)} if bits else {name: way}
    return out


def pads(board, ref):
    """The net on each pad of one part, from the board as it is drawn"""
    for part in re.split(r"\n\t\(footprint ", (ROOT / f"hw/{board}/{board}.kicad_pcb").read_text(encoding="utf-8")):
        if f'(property "Reference" "{ref}"' in part:
            found = re.findall(r'\n\t\t\(pad "([^"]+)"(.*?)\n\t\t\)', part.split("\n\t)\n")[0], re.S)
            return {name: (re.search(r'\(net "([^"]*)"\)', text) or ("", ""))[1].split("/")[-1] for name, text in found}
    raise SystemExit(f"{board} has no {ref}")


BALLS = {r["ball"]: (r["name"], r["bank"].replace("BANK", "")) for r in rows(ROOT / "hw/main-board/gen/ti180_j484.csv")}
BALL = {name: ball for ball, (name, _) in BALLS.items()}
KIT = {f"{r['connector']}.{r['pin']}": r for r in rows(HERE / "kit-connectors.csv")}
LISTS = {b: {r["port"]: r for r in rows(HERE / f"{b}.csv")} for b in ("kit", "board-a")}
CLOCKS, LANES, WIRES = (rows(HERE / f"{name}.csv") for name in ("clocks", "lanes", "wires"))
WAYS = ports("top") | ports("first") | {p: way for p, (way, _) in KIT_ONLY.items()}


def pins(board, fpga):
    """One list: every port once, on a pin that exists, that no other uses, with the right level, and that leads where the list says"""
    listed, taken = LISTS[board], {r["ball"]: r["feeds"] for r in CLOCKS if r["board"] == board}
    ok(len(rows(HERE / f"{board}.csv")) == len(listed), board, "names a port twice")
    expected = set(WAYS) - (set() if board == "kit" else set(KIT_ONLY))
    ok(set(listed) == expected, board, "lacks or has too much:", sorted(set(listed) ^ expected))
    for port, r in listed.items():
        if not r["ball"]:
            ok(r["note"] and not any(r[k] for k in ("leads_to", "fpga_pin", "bank", "volts")), board, port, "has no pin, but no reason or half an entry")
            continue
        name, bank = BALLS[r["ball"]]
        ok((r["fpga_pin"], r["bank"]) == (name, bank), board, port, "is not", name, "of bank", bank)
        ok(r["volts"] == ("3.3" if bank in ("BL", "BR", "TL", "TR") else "1.8"), board, port, "has another voltage")
        ok(r["ball"] not in taken, board, port, "shares ball", r["ball"], "with", taken.get(r["ball"]))
        ok(port not in CLOCK_PINS or "_CLK" in name, board, port, "needs a clock pin")
        taken[r["ball"]] = port
        if board == "board-a":
            ok(fpga[r["ball"]] == r["leads_to"], port, "leads to", fpga[r["ball"]], "on board A")
        elif r["leads_to"] in KIT:
            there = KIT[r["leads_to"]]
            ok(there["ball"] == r["ball"], "kit:", port, "is not on", r["leads_to"])
            ok(not there["resistor_left_out"], "kit:", r["leads_to"], "is not joined to the FPGA as the kit is sold")
        else:
            ok(r["leads_to"] in ("flash", "LED6", "LED7"), "kit:", port, "leads to an unknown", r["leads_to"])


def connectors():
    """The kit's own list against Efinix's pin table. Which pin of a connector it is, the adapters' boards say further down, as far as they reach"""
    names = [f"{c}.{n}" for c in ("P1", "P2", "P3", "P4", "QSE1", "QSE2", "QSE3") for n in range(2, 41) if n != 3 and n not in GROUND]
    ok([f"{r['connector']}.{r['pin']}" for r in rows(HERE / "kit-connectors.csv")] == names, "kit-connectors is not complete or not in order")
    for n, r in KIT.items():
        ok(BALLS[r["ball"]] == (r["fpga_pin"], r["bank"]), n, "is", *BALLS[r["ball"]])
    joined = [r["ball"] for r in KIT.values() if not r["resistor_left_out"]]
    ok(len(set(joined)) == len(joined), "kit-connectors has a ball on two connectors")
    left_out = [r["resistor_left_out"] for r in KIT.values() if r["resistor_left_out"]]
    ok(len(set(left_out)) == len(left_out), "kit-connectors has a resistor on two pins")
    slow = {"P1.38", "P1.40"} | {f"{c}.{n}" for c in ("P3", "P4") for n in (32, 34, 37, 38, 39, 40)}        # page 8 of the kit's schematics
    ok({n for n, r in KIT.items() if r["resistor_left_out"]} == slow, "kit-connectors has a resistor on another pin than the schematics")


def clocks(fpga):
    for board in LISTS:
        ok(sorted(r["feeds"] for r in CLOCKS if r["board"] == board) == ["MIPI0_TX", "MIPI1_TX", "MIPI2_TX", "MIPI3_TX", "PLL_TL0", "PLL_TL2"],
           board, "lacks a clock or has one twice")
    for r in CLOCKS:
        times = re.match(r"x (\d+) = ([\d,]+) MHz", r["makes"])
        if times:
            fast = float(r["mhz"]) * int(times[1])
            ok(fast == float(times[2].replace(",", "")) == 1188, r["board"], "makes", fast, "MHz")
            ok(all(abs(fast / int(by) - float(mhz)) < 0.01 for by, mhz in re.findall(r"/ (\d+) = [^(]*\(([\d.]+)\)", r["makes"])), r["board"], "divides wrongly")
        ok(BALLS[r["ball"]] == (r["fpga_pin"], r["bank"]), r["board"], "clock at", r["ball"], "is", BALLS[r["ball"]])
        ok(r["board"] == "kit" or fpga[r["ball"]].startswith("REFCLK"), "board A has no clock at", r["ball"])


def lanes(fpga):
    """From the FPGA's ball through connector and cable to the screen or camera board: what is on each lane, and is it turned over?"""
    screen, adapter, out = pads("display-board", "J1"), pads("screen-adapter", "J1"), pads("screen-adapter", "J2")
    camera, flex = pads("sensor-board", "J1"), [pads("camera-flex", j) for j in ("J1", "J2")]
    ok(all(net == flex[1][str(40 - int(n))] for n, net in flex[0].items() if n.isdigit()), "the camera flex does not lead from contact n to 40 - n")
    links = sorted(f"{eye} {what}" for eye in ("left", "right") for what in ("camera", "screen A", "screen B"))
    for board in LISTS:
        ok(sorted(r["link"] for r in LANES if r["board"] == board) == links, board, "lacks a link or has one twice")
    for r in LANES:
        ok(sorted(r[f"lane_{k}"] for k in range(5)) == ["CLK", "D0", "D1", "D2", "D3"], r["board"], r["link"], "lacks a lane or has one twice")
        for lane, half in ((k, h) for k in range(5) for h in "PN"):
            block, way = r["block"].split("_")
            ball = BALL[f"{block}_{way}D{half}{lane}"]
            wanted = r[f"lane_{lane}"] + "_" + (half if r["turned"] == "no" else "NP"["PN".index(half)])
            where = f"{r['board']}, {r['link']}, lane {lane}{half}:"
            if r["board"] == "kit":
                pin = next((n for n, k in KIT.items() if k["ball"] == ball and not k["resistor_left_out"]), "nowhere")
                ok(pin.split(".")[0] == r["leads_to"], where, "is on", pin)
                if way == "RX" or pin == "nowhere":                 # Efinix's camera card: the order is from its schematic
                    continue
                net = adapter[pin.split(".")[1]]
                contacts = [n for n, x in out.items() if x == net]
            else:
                net = fpga[ball]
                contacts = [n for n, x in pads("main-board", r["leads_to"]).items() if x == net]
            ok(len(contacts) == 1, where, "is on contacts", contacts)
            # Contact n of the flex is 40 - n on the camera board, that of the cable 31 - n on the screen board
            there, most, name = (camera, 40, "CSI") if way == "RX" else (screen, 31, f"DSI_{r['link'][-1]}")
            for n in contacts:
                net = there[str(most - int(n))]
                ok(net == f"{name}_{wanted}", where, "reaches", net)


def core():
    j2 = pads("thermal-adapter", "J2")
    for port, net in BOARD_C.items():
        at = LISTS["kit"][port]["leads_to"].split(".")
        ok(at[0] == "QSE1" and j2[at[1]] == net, "kit:", port, "is not at board C's", net)


def wires(mcu):
    """Every wire has the same signal at both ends, and every pin that comes out on a header has its wire"""
    net = {p: {r["leads_to"]} for p, r in LISTS["board-a"].items()} | {p: nets for p, (_, nets) in KIT_ONLY.items()}
    kit = {r["leads_to"]: p for p, r in LISTS["kit"].items()}
    parts = {j: pads("screen-adapter", j) for j in ("J4", "J5", "JP2")} | {"board C": pads("thermal-adapter", "JP2")}
    pico = dict(re.findall(r"\b(sda|scl)=Pin\((\d+)\)", (ROOT / "firmware/adapter/main.py").read_text(encoding="utf-8")))
    grounded = {"VBAT_SENSE", "LED_TEMP"}                           # what reads as "no battery" and as "no thermistor"
    used = []
    for w in WIRES:
        signal, plain = w["signal"], re.sub("_[LR]_", "_", w["signal"])
        volts = "0" if "GND" in (signal, w["to"].split()[-1]) else {"adapter VBUS": "4.7", "kit J9.8": "1.8"}.get(w["to"], "3.3")
        for end in (w["from"], w["to"]):
            place, pin = end.rsplit(" ", 1)
            where = f"wires: {end} is not {signal}"
            if place in HEADERS:
                connector, table = HEADERS[place]
                port = kit.get(f"{connector}.{table[pin]}")
                if port:
                    used.append(port)
                    ok(signal in net[port], where, "but", port)
                    volts = LISTS["kit"][port]["volts"]
                    if "microcontroller" in w["to"] and volts != "3.3":
                        ok(WAYS[port] == "input" or signal == "CDONE", "wires: the microcontroller needs 3.3 V to read", signal)
                        ok(WAYS[port] == "output" or "kΩ in the wire" in w["note"] or signal == "CRESET_N", "wires: 3.3 V without a divider at", end)
                else:
                    ok(signal == {1: "+3V3", **dict.fromkeys(GROUND, "GND")}.get(table[pin]), where)
            elif place == "microcontroller":
                ok(pin == {"GND": "GND", "+3V3": "3V3"}.get(signal) or mcu.get(pin) == signal or (pin == "GND" and signal in grounded), where)
            elif place == "adapter":
                ok({"GND": "GND", "VBUS": "VBAT_SENSE", f"GP{pico['sda']}": "GAUGE_SDA", f"GP{pico['scl']}": "GAUGE_SCL"}.get(pin) == signal, where)
            elif "adapter" in place or place == "board C":
                ref, n = pin.split(".")
                there = parts[place if place == "board C" else ref][n]
                ok(there == {"POD_PWR": "SCREEN_ON"}.get(plain, plain), where, "but", there)
            elif place.endswith("camera"):
                ok(signal == "GND" == pin or signal.endswith({"XMASTER": "_EN"}.get(pin, "_" + pin)), where)
            else:
                ok(ENDS.get(place, {}).get(pin) == signal, where)
            ok(not re.match("left|right", place) or signal == "GND" or f"_{place[0].upper()}_" in signal, where)
        ok(w["volts"] == volts, "wires:", signal, "at", w["to"], "is not at", w["volts"], "V")
    on_headers = {p for p, r in LISTS["kit"].items() if r["leads_to"].startswith(tuple(c + "." for c, _ in HEADERS.values()))}
    ok(sorted(used) == sorted([*on_headers, "powered"]), "wires: without one, or with two:", sorted(on_headers ^ set(used)) or used)      # that one has two
    ends = [(w["from"], w["to"]) for w in WIRES]
    ok(len(ends) == len(set(ends)), "wires: one is listed twice")
    ok(NEEDED <= {to for _, to in ends}, "wires: none leads to", sorted(NEEDED - {to for _, to in ends}))
    ok(grounded == {w["signal"] for w in WIRES if w["to"] == "microcontroller GND"} - {"GND"}, "wires: to the microcontroller's own ground belong", sorted(grounded))
    at = {mcu.get(end.split()[-1]) for pair in ends for end in pair if end.startswith("microcontroller")} - {None}
    ok(at == set(mcu.values()) - WITHOUT, "wires: the microcontroller lacks", sorted(set(mcu.values()) - WITHOUT - at))


def tables():
    out = []
    for number, group in enumerate(dict.fromkeys(w["group"] for w in WIRES), 1):
        out += [f"**{number}. {group}**", "", "| Signal | From | To | Volts | |", "|---|---|---|---|---|"]
        out += [f"| `{w['signal']}` | {w['from']} | {w['to']} | {w['volts']} | {w['note']} |" for w in WIRES if w["group"] == group] + [""]
    return "\n".join(out)


def main():
    fpga = pads("main-board", "U1")
    for name in LISTS:
        pins(name, fpga)
    connectors()
    clocks(fpga)
    lanes(fpga)
    core()
    wires(runpy.run_path(str(ROOT / "hw/main-board/gen/design.py"))["MCU"])
    text = PAGE.read_text(encoding="utf-8")
    begin, end = "<!-- wires: made by gateware/boards/pins.py -->\n\n", "<!-- end of the wires -->"
    head, rest = text.split(begin)
    new = head + begin + tables() + end + rest.split(end)[1]
    if "--check" in sys.argv:
        ok(new == text, "docs/bench.md is older than wires.csv: run boards/pins.py")
    elif not bad:
        PAGE.write_text(new, encoding="utf-8")
    print("\n".join(bad) or f"{sum(bool(r['ball']) for r in LISTS['kit'].values())} pins of the kit, "
          f"{sum(bool(r['ball']) for r in LISTS['board-a'].values())} of board A, {len(LANES)} links and {len(WIRES)} wires agree")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
