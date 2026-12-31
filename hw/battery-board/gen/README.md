# How this board is generated

The battery board's library parts, schematic sheets and board are written by the scripts in this folder, so
that a pin swap or a moved part is a one-line change that can be reviewed. Edit the scripts and run them again.
A change made in KiCad's editors is overwritten by the next run.

| Script | Writes |
|---|---|
| `shared.py` | Nothing. Loads board C's drawing helpers from `hw/thermal-adapter/gen`, which both boards use |
| `mklib.py` | The parts that are not in KiCad's libraries, into `hw/lib` (symbols, footprints, stand-in 3D models) |
| `gen_sch.py` | `cells.kicad_sch`, `charger.kicad_sch`, the sheet symbols on the root sheet, `frontpages.json` |
| `layout.py` | `battery-board.kicad_pcb` |
| `routes.ses` | Nothing. The router's last result: `finish` takes it when the work folder holds none, so `build` and `finish` alone make the committed board again. On 2026-12-26 its wires were kept while parts moved: seven are out of it and drawn in `TRACKS` instead, and three have new ends. A fresh run of the router joins everything too, but takes the USB pair through more vias |

`board-template.kicad_pcb` is the empty board as kicad-project-template's `new-board` made it. `layout.py` starts
from it each time.

## Running them

The tools are set up as [board C's page](../../thermal-adapter/gen/README.md) describes. From the repository root:

```bash
python3 hw/battery-board/gen/mklib.py                      # only after a part changed
python3 hw/battery-board/gen/gen_sch.py
python3 hw/tools/frontpages.py hw/battery-board

python3 hw/battery-board/gen/layout.py build  /tmp/work
# only after a change to the layout; without a screen, put `xvfb-run -a` in front
java -jar freerouting-1.9.0.jar -de /tmp/work/board.dsn -do /tmp/work/board.ses -mp 25 -da
python3 hw/battery-board/gen/layout.py finish /tmp/work
python3 hw/tools/frontpages.py hw/battery-board            # the cover's board views
```

`finish` copies a new `board.ses` to `routes.ses`: commit it with the board.

Then ERC, DRC and `hw/fab.py` as for board C, and the simulations. They read
`battery-board.physics.toml` and `battery-board.pads.toml`:

```bash
kicad-physics loops   hw/battery-board/battery-board.kicad_pcb
kicad-physics rails   hw/battery-board/battery-board.kicad_pcb
kicad-physics thermal hw/battery-board/battery-board.kicad_pcb
python3 hw/tools/padheat.py hw/battery-board               # with the soft pad under the charger
```

The supply copper, the switching loops, the current-sense taps and the gauge's gate lines are placed by
`layout.py`. The router only draws the remaining signals.
