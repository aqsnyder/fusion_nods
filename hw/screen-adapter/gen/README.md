# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The helpers and the router are board D's, board F's and board C's
(`hw/display-board/gen`, `hw/ui-board/gen`, `hw/thermal-adapter/gen`; [board C's notes](../../thermal-adapter/gen/README.md) say how to
set up KiCad). Every part was in `hw/lib` or in KiCad's own libraries already.

| Script | Writes |
|---|---|
| `design.py` | Nothing. It holds the pins of the kit's connectors and of the screen's cable, and checks them against the FPGA's pin list; run it to print the table in the board's README |
| `gen_sch.py` | The two sheets, the root sheet's symbols and `frontpages.json` |
| `layout.py build WORK` | `screen-adapter.kicad_pcb`: outline, placement, DSI pairs, supply, the slow lines to the cable; and `WORK/route.in` |
| `routes.txt` | The router's result for this revision: switches, pull resistors, test points |
| `layout.py finish WORK` | Adds the routes and fills the zones |

```bash
python3 hw/screen-adapter/gen/gen_sch.py
python3 hw/screen-adapter/gen/layout.py build /tmp/work
cp hw/screen-adapter/gen/routes.txt /tmp/work/route.out           # the routes of revision 0.1
python3 hw/screen-adapter/gen/layout.py finish /tmp/work
python3 hw/tools/frontpages.py hw/screen-adapter                  # page titles and the cover's board views
kicad-physics all hw/screen-adapter/screen-adapter.kicad_pcb
```

As long as no part and no hand-drawn track moves, `routes.txt` fits. After such a move, route again:

```bash
g++ -O2 -o /tmp/work/route hw/display-board/gen/route.cpp
/tmp/work/route 20 1.3 30 < /tmp/work/route.in > /tmp/work/route.out     # seconds; must end with "0 open, 0 clashes"
```

How the pairs run: port A leaves the kit's connector on its inner side, changes to the front at once and goes up between the parts. Port B
leaves on the outer side, runs on the back and comes up just before the cable's connector. Every track has one via. The shell of the
cable's connector stands on pads in front of its contacts. Four tracks pass between two of them where the fields are narrowest: there they
are 0.127 mm wide instead of 0.15 mm, for 1.2 mm.
