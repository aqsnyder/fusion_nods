# Return paths: camera-flex

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

425 mm of track were screened, and 16.8 mm of it (4 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

0 layer changes need a return path. That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | B.Cu | 425 | 16.8 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| B.Cu | `GND` | 1 | 222 |

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `05b07dde121e2ff4a40eb3bf2e97bf50618da7bbc46f02be3a0e0341a53af67c` |
| Board commit | `3a731e3703757f8807afc8f12517e0d3bd2a677a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all camera-flex.kicad_pcb` |
| Run at | 2026-12-22 13:25:57 UTC |
