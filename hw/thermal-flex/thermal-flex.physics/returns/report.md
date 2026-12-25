# Return paths: thermal-flex

**✓ 7 places to look at: 5 crossings of a gap, 2 runs off the plane; 7 accepted. Within the limit of 0**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

864 mm of track were screened, and 42.7 mm of it (5 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

0 layer changes need a return path. That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-25 20:44 UTC (the board file has changed since).

| # | Net | Layer | It | No plane for (mm) | Way round (mm) | At (mm) |
|---|---|---|---|---|---|---|
| 1 | CORE_RESET_N | F.Cu | crosses a gap: over a gap in GND on B.Cu (accepted) | 0.1 | 37 | 138.0, 104.8 |
| 2 | CMOS_D5 | F.Cu | crosses a gap: over a gap in GND on B.Cu (accepted) | 2.4 | 31 | 138.5, 103.7 |
| 3 | CMOS_D6 | F.Cu | crosses a gap: over a gap in GND on B.Cu (accepted) | 0.1 | 19 | 139.2, 104.8 |
| 4 | CORE_EXT_SYNC | F.Cu | crosses a gap: over a gap in GND on B.Cu (accepted) | 2.3 | 11 | 145.4, 102.8 |
| 5 | CORE_RESET_N | F.Cu | crosses a gap: over a gap in GND on B.Cu (accepted) | 0.5 | 8 | 137.6, 103.0 |
| 6 | CMOS_D11 | F.Cu | runs off the plane: off the edge of GND on B.Cu (accepted) | 4.2 | – | 141.8, 103.5 |
| 7 | CMOS_D9 | F.Cu | runs off the plane: off the edge of GND on B.Cu (accepted) | 4.1 | – | 141.2, 103.5 |

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | B.Cu | 864 | 42.7 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| B.Cu | `GND` | 1 | 435 |

- B.Cu has no plane on a layer next to it, so its 129 mm of track were not screened

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `bf08ac805e6e00170f99fba1dcd7a0750d1bce4bc9e4326fe95f80aca67e0c27` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `dcde88d508273e72…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 20:52:50 UTC |
