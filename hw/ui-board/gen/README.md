# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The method is board C's
([its notes](../../thermal-adapter/gen/README.md) say how to set up KiCad), and `mklib.py` uses board C's helpers.

| Script | Writes |
|---|---|
| `mklib.py` | The 6-way Molex Pico-EZmate footprint with a stand-in model, and the M1.6 hole with pads, in `hw/lib` |
| `gen_sch.py` | Both sheets, the root sheet's symbols and `frontpages.json` |
| `layout.py build WORK` | `ui-board.kicad_pcb`: outline, placement, supply copper, ground vias; and `WORK/route.in` |
| [board D's `route.cpp`](../../display-board/gen/route.cpp) | A small maze router for the logic nets: reads `route.in`, writes `route.out` |
| `layout.py finish WORK` | Adds the routes and fills the zones |

```bash
python3 hw/ui-board/gen/gen_sch.py
python3 hw/tools/frontpages.py hw/ui-board
python3 hw/ui-board/gen/layout.py build /tmp/work
g++ -O2 -o /tmp/work/route hw/display-board/gen/route.cpp
/tmp/work/route 8 1.2 20 < /tmp/work/route.in > /tmp/work/route.out     # under a minute; ends with "0 open, 0 clashes"
python3 hw/ui-board/gen/layout.py finish /tmp/work
python3 hw/tools/frontpages.py hw/ui-board                        # the cover's board views
kicad-physics all hw/ui-board/ui-board.kicad_pcb                  # from the kicad-loop-inductance repository
```

The supply and LED copper is drawn by `layout.py`; the router only does the 19 logic nets. If a change leaves it with
clashes, try other settings first, for example `route 20 1.3 30`. It may use L2, the battery plane, at three times
the price, and never L3, the ground plane.
