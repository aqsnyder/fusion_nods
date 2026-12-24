# How this board is generated

The thermal adapter's library parts, schematic sheets and board are written by the scripts in this folder, so
that a pin swap or a moved part is a one-line change that can be reviewed. Edit the scripts and run them again.
A change made in KiCad's editors is overwritten by the next run.

| Script | Writes |
|---|---|
| `design.py` | Nothing. The pin tables: the Boson connector, the buffer channels, the host connector and the Ti180 pins. `python3 design.py` checks them against each other |
| `mklib.py` | The parts that are not in KiCad's libraries, into `hw/lib` (symbols, footprints, stand-in 3D models) |
| `gen_sch.py`, `sheets2.py` | `power.kicad_sch`, `boson.kicad_sch`, `host.kicad_sch`, the sheet symbols on the root sheet, `frontpages.json` |
| `layout.py`, `routes.txt` | `thermal-adapter.kicad_pcb` |

`board-template.kicad_pcb` is the empty board as kicad-project-template's `new-board` made it. `layout.py`
starts from it each time.

## Running them

KiCad 10 with its Python module is needed. The `kicad/kicad:10.0-full` container works, with the repository
mounted and KiCad's global library tables copied from `/usr/share/kicad/template` into
`~/.config/kicad/10.0/`. From the repository root:

```bash
python3 hw/thermal-adapter/gen/mklib.py                      # only after a part changed
python3 hw/thermal-adapter/gen/gen_sch.py
python3 hw/thermal-adapter/gen/layout.py draw
python3 hw/tools/frontpages.py hw/thermal-adapter            # the cover and its views of the board
```

`layout.py draw` places the parts, pours the planes, draws the supply copper and the USB pair, and takes the signal
tracks from `routes.txt`. It needs no autorouter and gives the same board every time.

Then the checks the `hardware` workflow runs:

```bash
kicad-cli sch erc --severity-error --exit-code-violations hw/thermal-adapter/thermal-adapter.kicad_sch
kicad-cli pcb drc --severity-error --schematic-parity --exit-code-violations hw/thermal-adapter/thermal-adapter.kicad_pcb
python3 hw/fab.py verify --all && python3 hw/fab.py check --all
```

and the tools that every board goes through, listed in [`hw/README.md`](../../README.md#every-board-goes-through-every-tool).

## The signal tracks: `routes.txt`

One line per track or via: net, layer (`F`, `B` or `via`), width (or via and hole diameter), then the points in millimetres
from the centre of J1. A track that has to move is a line to edit. The list came out of an autorouter on 2026-12-15.
On 2026-12-22 VBUS, USB_VBUS and FAULT were drawn again by hand to make room for the USB pair, and seven tracks at J1
because Hirose wants no other copper under the connector's contacts. On 2026-12-24 J2 was turned round (Q-29) and the 28
tracks to it were laid anew, most of them by the autorouter and the 5 V by hand. `check_contacts` in `layout.py` stops the script when
a track or via of another net lies there.

After parts have moved, let the autorouter make a new list:

```bash
python3 hw/thermal-adapter/gen/layout.py build  /tmp/work
java -jar freerouting-1.9.0.jar -de /tmp/work/board.dsn -do /tmp/work/board.ses -mp 40 -da
python3 hw/thermal-adapter/gen/layout.py finish /tmp/work    # writes routes.txt, then draws the board
```

[Freerouting](https://github.com/freerouting/freerouting) 1.9.0 runs on Java 17 or newer. It wants a display: on a
machine without one, start it with `xvfb-run -a java -jar ...`. `-da` turns its usage reporting off. Version 2.1.0 did
not stop at the pass limit here and never wrote its result, so 1.9.0 is the one to use. The same input gives the same
routes.

With the beginnings of net names behind it, such as `build /tmp/work HOST_` and the same behind `finish`, only those nets are
given to the autorouter; every other track stays as `routes.txt` has it.

`layout.py build` writes the autorouter's input with the inner planes only. `layout.py finish` reads the routes back, gives
each ground or supply pad that is not yet on its plane a via beside it and trims the escape stubs the autorouter did not
use.

## What to change where

- A core signal on another buffer channel or host pin: `_LEFT_TO_RIGHT` and `HOST` in `design.py`. The lists
  run left to right as seen from the top, so that nothing crosses between J1, the buffers and J2.
- A part's place: `PLACE` in `layout.py`, in millimetres from the centre of J1. `FACE` turns a two-pin part
  so that a named pad points north, south, east or west.
- A supply plane's outline: `PLANES`. A hand-drawn track: `TRACKS`. A via beside a pad: `PAD_VIAS`.
- The USB pair's way: `USB_PAIR`, its width and gap `USB_W` and `USB_GAP` (0.28 and 0.2 mm are 90 ohm on this stack-up).
- Silkscreen text and where a reference is printed: `silkscreen()` and `REFS`.
