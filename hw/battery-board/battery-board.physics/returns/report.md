# Return paths: battery-board

**✓ 21 places to look at: 9 crossings of a split, 2 crossings of a gap, 7 runs off the plane, 3 layer changes with no return path close by. No limit is set, so this is a list, not a failure**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

559 mm of track were screened, and 104.1 mm of it (19 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

22 layer changes need a return path (the nearest is 2.8 mm away at the median, 11.2 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-26 01:40 UTC (the board file has changed since).

| # | Net | Layer | It | No plane for (mm) | Way round (mm) | At (mm) |
|---|---|---|---|---|---|---|
| 1 | GAUGE_SCL | B.Cu | crosses a split: from GND on In2.Cu to +SYS on In2.Cu | 7.3 | – | 144.0, 99.9 |
| 2 | Net-(U2-VC2) | B.Cu | crosses a split: from CELL_NEG on In2.Cu to +SYS on In2.Cu | 2.3 | – | 128.8, 102.0 |
| 3 | /Cells and protection/GATE_CHG | B.Cu | crosses a split: from CELL_NEG on In2.Cu to +SYS on In2.Cu | 2.1 | – | 127.3, 102.1 |
| 4 | Net-(U2-VC1) | B.Cu | crosses a split: from +SYS on In2.Cu to GND on In2.Cu | 1.5 | – | 133.3, 102.4 |
| 5 | /Charger and output/REGN | B.Cu | crosses a split: from GND on In2.Cu to +SYS on In2.Cu | 0.3 | – | 141.2, 96.9 |
| 6 | Net-(U2-VC1) | B.Cu | crosses a split: from GND on In2.Cu to CELL_NEG on In2.Cu | 0.3 | – | 132.1, 106.2 |
| 7 | /Charger and output/REGN | B.Cu | crosses a split: from +SYS on In2.Cu to GND on In2.Cu | 0.2 | – | 149.1, 99.8 |
| 8 | GAUGE_SCL | B.Cu | crosses a split: from GND on In2.Cu to +SYS on In2.Cu | 0.2 | – | 148.3, 99.8 |
| 9 | Net-(U2-VC1) | B.Cu | crosses a split: from GND on In2.Cu to +SYS on In2.Cu | 0.2 | – | 136.2, 96.9 |
| 10 | +PACK | F.Cu | crosses a gap: over a gap in GND on In1.Cu | 2.7 | 3 | 124.9, 96.4 |
| 11 | VBUS | F.Cu | crosses a gap: over a gap in GND on In1.Cu | 2.2 | 2 | 143.1, 100.4 |
| 12 | Net-(U2-VC2) | B.Cu | runs off the plane: off the edge of +SYS on In2.Cu | 13.2 | – | 131.3, 93.2 |
| 13 | /Cells and protection/+FUSED | B.Cu | runs off the plane: off the edge of +SYS on In2.Cu | 5.9 | – | 123.5, 94.8 |
| 14 | +PACK | B.Cu | runs off the plane: off the edge of +SYS on In2.Cu | 5.1 | – | 133.0, 95.1 |
| 15 | /Cells and protection/FET_DRAIN | B.Cu | runs off the plane: with no plane near it | 4.5 | – | 128.2, 94.4 |
| 16 | +CELL | B.Cu | runs off the plane: with no plane near it | 3.1 | – | 115.6, 94.5 |
| 17 | /Cells and protection/GAUGE_PACK | B.Cu | runs off the plane: off the edge of +SYS on In2.Cu | 2.6 | – | 127.0, 102.2 |
| 18 | Net-(U1-BTST) | B.Cu | runs off the plane: with no plane near it | 2.4 | – | 127.7, 96.3 |
| 19 | Net-(J1-CC1) | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +SYS on the other, and the nearest part between them, C11, is 11.2 mm away | – | – | 137.8, 99.5 |
| 20 | /Cells and protection/GATE_DSG | In2.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +SYS on the other, and the nearest part between them, C6, is 8.6 mm away | – | – | 134.0, 99.5 |
| 21 | /Cells and protection/GAUGE_PACK | In2.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +SYS on the other, and the nearest part between them, C6, is 7.9 mm away | – | – | 133.3, 99.5 |

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In2.Cu

![In2.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In2_Cu.png)

*In2.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 232 | 17.4 |
| In2.Cu | In1.Cu, B.Cu | 61 | 7.5 |
| B.Cu | In2.Cu | 267 | 79.2 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 2 | 318 |
| In1.Cu | `GND` | 1 | 745 |
| In2.Cu | `+SYS` | 1 | 97 |
| In2.Cu | `CELL_NEG` | 1 | 88 |
| In2.Cu | `GND` | 1 | 400 |
| B.Cu | `GND` | 3 | 258 |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `5dc06d7f9e033810ca76c0cc5c6be0c16c18ddea68c55fca266e09544da46a9f` |
| Board commit | `1fa86563bc9d2153770c1fbd80580ad2315a0c35`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `5a8dc83c54030ab1…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns battery-board.kicad_pcb` |
| Run at | 2026-12-26 13:20:43 UTC |
