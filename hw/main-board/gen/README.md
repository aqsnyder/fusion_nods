# How this board is generated

The library parts, schematic sheets and layout of the main board are written by the scripts in this folder. Edit the
scripts and run them again; a change made in KiCad's editors is overwritten by the next run.

| File | What it holds |
|---|---|
| `design.py` | **Every part and the net on each of its pins.** The place to change a connection. `python3 design.py` lists nets with a single pin |
| `ti180_j484.csv`, `lpddr4_200ball.csv` | The balls of the two BGAs: Efinix's pin table, and the 200-ball LPDDR4 pattern |
| `assign.py` -> `assign.json` | Which FPGA ball each swappable signal takes: data bits inside a byte, camera and screen lanes, slow lines. Chosen so that the least crosses. Needs numpy and scipy |
| `assign_core.py` | The thermal core's pins on J8 |
| `mklib.py` | The parts KiCad has not got, into `hw/lib`. |
| `gen_sch.py` | The schematic sheets, and `frontpages.json` |
| `place.py` | Where the big parts and connectors sit, and where each ball and contact is |
| `layout.py` | Finds a place for every small part (`place`, result in `placed.json`), and runs the steps below |
| `routing.py` | The router's input, and the copper made from its answer |
| `route.cpp` | The router: negotiated congestion on a 0.05 mm grid, pairs as one fat line |
| `relax.py` | Moves the routed lines apart where they are a few hundredths of a millimetre too close |
| `widen.py` | After the router: the pairs' lines, 0.08 mm wide as the router draws them, become 0.09 mm wide outside the ball fields of U1 and U2, and the two lines of a pair move apart to 0.17 mm inside and 0.13 mm outside where there is room (100 ohm on the layers of [`stackups.py`](../../tools/stackups.py)) |
| `planes.py` | Ground planes, supply planes, copper round the converters |
| `shared.py` | Loads the drawing and layout helpers of `hw/thermal-adapter/gen` and points them at this board |

## Running them

KiCad 10 with its Python module is needed (the `kicad/kicad:10.0-full` container works), and a C++ compiler. From the
repository root:

```bash
G=hw/main-board/gen; W=/tmp/work; mkdir -p $W
python3 $G/mklib.py                                   # only after a part changed
python3 $G/gen_sch.py && python3 hw/tools/frontpages.py hw/main-board
g++ -O3 -march=native -fopenmp -o $W/route $G/route.cpp

python3 $G/layout.py place                            # only after parts or places changed, about a minute
python3 $G/layout.py build $W
$W/route 120 900 $W/state < $W/route.in > $W/route.out              # up to 15 minutes on four cores; again with the same state file to go on
python3 $G/layout.py power $W
$W/route 120 900 $W/pp1 < $W/power.in > $W/power.out                # with a state file of its own
python3 $G/layout.py finish $W                        # also evens out spacings (relax.py), drops vias nothing needs, marks vias filled
python3 hw/tools/frontpages.py hw/main-board          # the cover's board views
```

## After a small change

`layout.py place keep` leaves every part where `placed.json` has it and looks for a new place only for those that no longer fit. The
router keeps every net whose ends did not move when it gets the old state file. Put the last run's `power.out` into the work folder before
`build` as well: then no signal changes layer in the way of a supply line, and the supplies stay as they are too.
