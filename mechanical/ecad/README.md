# MCAD to ECAD handoff

One set of files per board, exported from a named Onshape version:

| File | What it holds |
|---|---|
| `<board>_outline.dxf` | Board outline and cut-outs |
| `<board>_interface.json` | Onshape version id, origin, mounting holes, connector positions and orientations, keep-outs, height limits each side |

The board session applies these to the KiCad board before placement. After layout, the board's STEP is checked
in Onshape and both version ids (Onshape version, board git commit) are recorded here.

| Board | Files | Outline | From |
|---|---|---|---|
| A, main | `main-board_*` | 64 x 42 mm, 80 mm wide at two ears | v0.2.1 parts |
| B, low-light sensor | `sensor-board_*` | 27 x 27 mm | v0.2.1 parts |
| C, final form | `thermal-board_*` | 21 x 20 mm | v0.2.1 parts |
| D, display | `display-board_*` | 27 x 27 mm | v0.2.1 parts |
| E, battery | `battery-board_*` | 56 x 15 mm | v0.2.1 parts |
| F, buttons | `ui-board_*` | 52 x 8 mm | v0.2.1 parts |

These are for a first placement, not fabrication outlines: corner radii are missing, and holes and heights follow the
model until the housings are frozen. They are written by `mechanical/onshape/boards.py`; don't edit them by hand. The bench
version of board C in `hw/thermal-adapter/` (51.5 x 46 mm) keeps its own outline and is not covered here.
