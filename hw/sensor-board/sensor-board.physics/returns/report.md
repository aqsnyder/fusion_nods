# Return paths: sensor-board

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

282 mm of track were screened, and 44.2 mm of it (16 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

35 layer changes need a return path (the nearest is 1.3 mm away at the median, 2.7 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-25 12:58 UTC (the board file has changed since).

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
| F.Cu | In1.Cu | 63 | 15.5 |
| In3.Cu | In2.Cu, In4.Cu | 115 | 12.2 |
| B.Cu | In4.Cu | 104 | 16.5 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 2 | 188 |
| In1.Cu | `GND` | 1 | 474 |
| In2.Cu | `+1V8` | 2 | 255 |
| In2.Cu | `+3.3VA` | 1 | 71 |
| In2.Cu | `GND` | 1 | 86 |
| In3.Cu | `+1V1` | 1 | 239 |
| In3.Cu | `+3V8` | 1 | 56 |
| In4.Cu | `GND` | 1 | 474 |
| B.Cu | `GND` | 3 | 252 |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `8d1f588fda0107d4901ae8170fa54ed860e4f6ffa813a562b1c0db5e91830b1f` |
| Board commit | `620a6a601a4806588c2efbff044f4f56b1a8e997`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns sensor-board.kicad_pcb` |
| Run at | 2026-12-25 13:05:00 UTC |
