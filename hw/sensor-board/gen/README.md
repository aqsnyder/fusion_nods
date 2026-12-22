# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The method is board C's
([its notes](../../thermal-adapter/gen/README.md) say how to set up KiCad), and `shared.py` loads board C's helpers.

| Script | Holds or writes |
|---|---|
| `imx585.py` | The sensor's pins and the flex's pins, one table each. Run it to check them |
| `mklib.py` | The sensor's symbol and footprint, the X2SON LDO footprint and the stand-in bodies, in `hw/lib` |
| `gen_sch.py` | The three sheets, the root sheet's symbols and `frontpages.json` |
| `layout.py build WORK` | `sensor-board.kicad_pcb`: outline, placement, planes, camera pairs, supplies; and `WORK/route.in` |
| `route.cpp` | Board F's maze router, with keep-outs that vias may cross. Reads `route.in`, writes `route.out` |
| `layout.py finish WORK` | Adds the routes and plane vias, fills the zones |

```bash
python3 hw/sensor-board/gen/gen_sch.py
python3 hw/tools/frontpages.py hw/sensor-board
python3 hw/sensor-board/gen/layout.py build /tmp/work
g++ -O2 -o /tmp/work/route hw/sensor-board/gen/route.cpp
/tmp/work/route < /tmp/work/route.in > /tmp/work/route.out        # seconds; its last line counts open nets and clashes
python3 hw/sensor-board/gen/layout.py finish /tmp/work
python3 hw/tools/frontpages.py hw/sensor-board                    # the cover's board views
```

Checks beyond ERC and DRC:

```bash
kicad-physics all hw/sensor-board/sensor-board.kicad_pcb          # supplies, pairs, buck loop, heat
kicad-spice run hw/sensor-board/sensor-board.kicad_sch            # supply order; see kicad-spice's README
```

After any change to the board, run these as well and commit what they write with it:

```bash
kicad-assembly hw/sensor-board                                    # assembly/
kicad-order-sheet                                                 # order/ of the whole goggle: three of this board, one without the sensor
kicad-macrofab-bom HEAD --project-dir hw/sensor-board --out ../fab/sensor-board/bom       # a trial: after the commit
kicad-fab-export   HEAD --project-dir hw/sensor-board --out ../fab/sensor-board --fab auto
```

Commit the study records without their `report.html`, which holds the same again and is large. The buck's loop is in
`sensor-board.physics.toml`, so there is no `sensor-board.loops.toml`. The regulator models in `spice-models/` are our own simple ones, not TI's.
