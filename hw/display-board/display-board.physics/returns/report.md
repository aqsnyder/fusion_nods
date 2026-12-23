# Return paths: display-board

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

298 mm of track were screened, and 24.2 mm of it (8 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

40 layer changes need a return path (the nearest is 1.7 mm away at the median, 3.5 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-22 14:27 UTC (the board file has changed since).

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 84 | 12.2 |
| B.Cu | In2.Cu | 214 | 12.0 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 1 | 54 |
| In1.Cu | `GND` | 1 | 830 |
| In2.Cu | `+5V` | 1 | 394 |
| In2.Cu | `GND` | 1 | 344 |
| B.Cu | `GND` | 3 | 364 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `4ff7aeca606ae4d4dce7c35c06a18e1bea9c2742a8ec15dd7a52d4fcc607c4d8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all hw/display-board/display-board.kicad_pcb` |
| Run at | 2026-12-23 09:09:50 UTC |
