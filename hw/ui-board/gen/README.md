# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The method is board C's
([its notes](../../thermal-adapter/gen/README.md) say how to set up KiCad), and `mklib.py` uses board C's helpers.

| Script | Writes |
|---|---|
| `mklib.py` | The two Molex Pico-EZmate footprints and stand-in models in `hw/lib` |
| `gen_sch.py` | Both sheets, the root sheet's symbols and `frontpages.json` |
| `layout.py build WORK` | `ui-board.kicad_pcb`: outline, placement, supply copper, ground vias; and `WORK/route.in` |
| `route.cpp` | A small maze router for the logic nets: reads `route.in`, writes `route.out` |
| `layout.py finish WORK` | Adds the routes and fills the zones |

```bash
python3 hw/ui-board/gen/gen_sch.py
python3 hw/tools/frontpages.py hw/ui-board
python3 hw/ui-board/gen/layout.py build /tmp/work
```

**State on 2026-12-22: the committed board stops after `build`.** In the 52 x 7.8 mm outline neither Freerouting
1.9.0 (30 connections left open after 10 passes) nor `route.cpp` (5 of 20 nets blocked, the rest still in conflict) closes the routing. The tight
places are the way out of J1, between the battery copper and the keep-outs under SW2, and the band beside the
converters. More depth, or J1 moved from under SW2, would open it. Routing resumes once the outline is final.
