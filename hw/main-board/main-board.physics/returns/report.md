# Return paths: main-board

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

4,392 mm of track were screened, and 203.6 mm of it (5 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

242 layer changes need a return path (the nearest is 0.9 mm away at the median, 3.1 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-23 09:42 UTC (the board file has changed since).

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In2.Cu

![In2.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In2_Cu.png)

*In2.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In4.Cu

![In4.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In4_Cu.png)

*In4.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In7.Cu

![In7.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In7_Cu.png)

*In7.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## In9.Cu

![In9.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_In9_Cu.png)

*In9.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 504 | 32.3 |
| In2.Cu | In1.Cu, In3.Cu | 760 | 33.6 |
| In4.Cu | In3.Cu, In5.Cu | 886 | 39.1 |
| In7.Cu | In6.Cu, In8.Cu | 914 | 32.9 |
| In9.Cu | In8.Cu, In10.Cu | 692 | 26.0 |
| B.Cu | In10.Cu | 637 | 39.7 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 5 | 750 |
| In1.Cu | `GND` | 1 | 1,691 |
| In3.Cu | `GND` | 1 | 1,691 |
| In5.Cu | `+1V1` | 1 | 130 |
| In5.Cu | `+1V8` | 2 | 261 |
| In5.Cu | `+3V3` | 2 | 122 |
| In5.Cu | `+3V8` | 1 | 182 |
| In5.Cu | `+5V3` | 1 | 223 |
| In6.Cu | `+0V95` | 2 | 135 |
| In6.Cu | `+1V1` | 1 | 100 |
| In6.Cu | `+1V8` | 1 | 55 |
| In6.Cu | `+3V3` | 1 | 117 |
| In6.Cu | `+3V3_CORE` | 1 | 96 |
| In6.Cu | `VBAT` | 1 | 405 |
| In6.Cu | `VBUS` | 1 | 116 |
| In6.Cu | `VIN_SYS` | 1 | 86 |
| In8.Cu | `GND` | 1 | 1,691 |
| In10.Cu | `GND` | 1 | 1,691 |
| B.Cu | `GND` | 2 | 901 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7314b9704248a8b58d5aad09cf3a13ced899701ac308bfc0b23d027da2a06268` |
| Board commit | `ae41169d7074924dce0b7ce9366424c397e4a867`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `661a2b099170fcce…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-23 14:17:49 UTC |
