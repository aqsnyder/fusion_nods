# MCAD to ECAD handoff

One pair of files per board, read out of the Onshape model by `mechanical/onshape/boards.py`. Don't edit them by hand.

| File | What it holds |
|---|---|
| `<board>_outline.dxf` | The exact outline (layer `Edge.Cuts`) and the screw holes (layer `Holes`), in millimetres |
| `<board>_interface.json` | Which side it is seen from, origin, holes, height limits on each side, and the places that the model keeps for the large parts and connectors |
| `edges.json` | How much room the goggle leaves outside each straight edge of every board, up to 2 mm. Written by `fit.py edges`; [`hw/tools/tabs.py`](../../hw/tools/tabs.py) goes by it when it says where a fab's frame may hold a board |

| Board | Files | Outline | Holes |
|---|---|---|---|
| A, main | `main-board_*` | 92.4 x 24.0 mm, 1.6 mm thick | 6 x 2.2 mm |
| B, low-light sensor | `sensor-board_*` | 23.4 x 23.4 mm, 1.2 mm | 4 x 1.7 mm |
| D, display | `display-board_*` | 33.4 x 34.1 mm, 0.8 mm | 4 x 1.7 mm |
| E, battery | `battery-board_*` | 56.0 x 15.2 mm, 1.2 mm | 2 x 2.2 mm |
| F, buttons and light drivers | `ui-board_*` | 25.6 x 23.1 mm, 1.0 mm | 4 x 1.7 mm |

Coordinates are the board's own, seen from its top side, with y up: in KiCad, which counts y downwards, flip the sign of y.
A board that needs more room changes the model first, and then both files. After layout, the board's STEP goes back into
Onshape for a fit check.

Board C has two forms. The bench adapter in `hw/thermal-adapter/` (51.5 x 46 mm) keeps its own outline. In the goggle, board C
is a flex between the thermal core and board A.
