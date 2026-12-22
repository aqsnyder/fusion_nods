# Return paths: main-board

**✓ 1 place to look at: 1 crossing of a gap; 1 accepted. Within the limit of 0**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

4,394 mm of track were screened, and 203.7 mm of it (5 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

242 layer changes need a return path (the nearest is 0.9 mm away at the median, 3.1 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-22 17:04 UTC (the board file has changed since).

| # | Net | Layer | It | No plane for (mm) | Way round (mm) | At (mm) |
|---|---|---|---|---|---|---|
| 1 | FPGA_IRQ | In2.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 0.1 | 3 | 150.2, 99.2 |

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
| F.Cu | In1.Cu | 502 | 32.3 |
| In2.Cu | In1.Cu, In3.Cu | 760 | 33.7 |
| In4.Cu | In3.Cu, In5.Cu | 886 | 39.1 |
| In7.Cu | In6.Cu, In8.Cu | 914 | 32.9 |
| In9.Cu | In8.Cu, In10.Cu | 695 | 26.0 |
| B.Cu | In10.Cu | 637 | 39.7 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 5 | 745 |
| In1.Cu | `GND` | 1 | 1,689 |
| In3.Cu | `GND` | 1 | 1,689 |
| In5.Cu | `+1V1` | 1 | 128 |
| In5.Cu | `+1V8` | 2 | 276 |
| In5.Cu | `+3V3` | 1 | 124 |
| In5.Cu | `+3V8` | 1 | 176 |
| In5.Cu | `+5V3` | 1 | 210 |
| In5.Cu | `VIN_SYS` | 1 | 56 |
| In6.Cu | `+0V95` | 2 | 136 |
| In6.Cu | `+1V1` | 1 | 100 |
| In6.Cu | `+1V8` | 1 | 58 |
| In6.Cu | `+3V3` | 2 | 310 |
| In6.Cu | `VBAT` | 1 | 385 |
| In6.Cu | `VBUS` | 1 | 108 |
| In6.Cu | `VIN_SYS` | 1 | 65 |
| In8.Cu | `GND` | 1 | 1,689 |
| In10.Cu | `GND` | 1 | 1,689 |
| B.Cu | `GND` | 2 | 892 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `95d1ed9ee07bfe172824bc684968a561a7da7fa76cf6714c8f8ba220e2750409` |
| Board commit | `50c9d546f5b72863b637eddef29878f06f42a624`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4d01d38feb216537…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-22 22:39:12 UTC |
