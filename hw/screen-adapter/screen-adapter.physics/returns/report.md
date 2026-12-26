# Return paths: screen-adapter

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

502 mm of track were screened, and 42.4 mm of it (8 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

37 layer changes need a return path (the nearest is 0.8 mm away at the median, 3.2 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-26 08:55 UTC (the board file has changed since).

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 312 | 23.2 |
| B.Cu | In2.Cu | 190 | 19.2 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 1 | 540 |
| In1.Cu | `GND` | 1 | 845 |
| In2.Cu | `GND` | 1 | 845 |
| B.Cu | `GND` | 1 | 696 |

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `d13fe00b6627ddf84bb0bb7946c6b244bab29a4e2c6914fa112f0d3ae9d6756c` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all screen-adapter.kicad_pcb` |
| Run at | 2026-12-26 10:20:32 UTC |

## Reader notes

- not read: 1 copper shapes drawn inside footprints
