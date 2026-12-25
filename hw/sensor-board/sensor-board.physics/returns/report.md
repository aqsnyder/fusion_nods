# Return paths: sensor-board

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

266 mm of track were screened, and 41.6 mm of it (16 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

37 layer changes need a return path (the nearest is 1.3 mm away at the median, 3.1 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-23 09:50 UTC (the board file has changed since).

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In3.Cu

![In3.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In3_Cu.png)

*In3.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 72 | 16.3 |
| In3.Cu | In2.Cu, In4.Cu | 91 | 8.9 |
| B.Cu | In4.Cu | 102 | 16.4 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 2 | 142 |
| In1.Cu | `GND` | 1 | 476 |
| In2.Cu | `+1V8` | 2 | 255 |
| In2.Cu | `+3.3VA` | 1 | 71 |
| In2.Cu | `GND` | 1 | 88 |
| In3.Cu | `+1V1` | 1 | 234 |
| In3.Cu | `+3V8` | 1 | 56 |
| In3.Cu | `GND` | 1 | 53 |
| In4.Cu | `GND` | 1 | 476 |
| B.Cu | `GND` | 3 | 254 |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `d4b46a5b0871ed06d7419e8d568d4bbf91a25ec5378271ad4dabe710b22675a5` |
| Board commit | `b8ff9b3860dace7e258145ea2514a4277fadf3b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns sensor-board.kicad_pcb` |
| Run at | 2026-12-25 05:38:02 UTC |
