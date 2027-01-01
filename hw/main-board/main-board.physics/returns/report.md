# Return paths: main-board

**✓ Every screened track has a plane under it, and every layer change has a return path close by**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

4,330 mm of track were screened, and 197.8 mm of it (5 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

235 layer changes need a return path (the nearest is 0.9 mm away at the median, 3 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2027-01-01 00:57 UTC (the board file has changed since).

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
| F.Cu | In1.Cu | 561 | 35.0 |
| In2.Cu | In1.Cu, In3.Cu | 719 | 29.8 |
| In4.Cu | In3.Cu, In5.Cu | 786 | 34.7 |
| In7.Cu | In6.Cu, In8.Cu | 966 | 30.1 |
| In9.Cu | In8.Cu, In10.Cu | 652 | 24.9 |
| B.Cu | In10.Cu | 647 | 43.3 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 5 | 781 |
| In1.Cu | `GND` | 1 | 1,698 |
| In3.Cu | `GND` | 1 | 1,698 |
| In5.Cu | `+0V95` | 1 | 73 |
| In5.Cu | `+1V1` | 1 | 135 |
| In5.Cu | `+1V8` | 2 | 173 |
| In5.Cu | `+3V3` | 2 | 266 |
| In5.Cu | `+3V8` | 1 | 181 |
| In6.Cu | `+0V85` | 1 | 86 |
| In6.Cu | `+0V95` | 1 | 75 |
| In6.Cu | `+1V1` | 1 | 122 |
| In6.Cu | `+1V8` | 2 | 145 |
| In6.Cu | `+3V3` | 1 | 133 |
| In6.Cu | `+5V3` | 1 | 213 |
| In6.Cu | `VBAT` | 1 | 242 |
| In6.Cu | `VBUS` | 1 | 184 |
| In8.Cu | `GND` | 1 | 1,698 |
| In10.Cu | `GND` | 1 | 1,698 |
| B.Cu | `GND` | 4 | 880 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `b43b932c499e6ad36c70a2535b677a7434f112b863601b85a3309d4d6809ee1e` |
| Board commit | `be943231b4faf62913240e1826bc97f659f95318`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `57468cdb215c95ef…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2027-01-01 01:18:44 UTC |
