# Return paths: thermal-adapter

**✓ 45 places to look at: 28 crossings of a split, 5 crossings of a gap, 1 run off the plane, 11 layer changes with no return path close by; 45 accepted. Within the limit of 0**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

1,080 mm of track were screened, and 86.1 mm of it (8 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

57 layer changes need a return path (the nearest is 3 mm away at the median, 8.6 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

The same places are listed as in the record of 2026-12-25 20:52 UTC (the board file has changed since).

| # | Net | Layer | It | No plane for (mm) | Way round (mm) | At (mm) |
|---|---|---|---|---|---|---|
| 1 | +3V3_CORE | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 165.9, 112.5 |
| 2 | CMOS_D11 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 132.8, 106.3 |
| 3 | CMOS_D5 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 147.3, 106.3 |
| 4 | CMOS_D6 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 139.0, 106.3 |
| 5 | HOST_D14 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.3 | – | 147.9, 119.7 |
| 6 | HOST_PWR_EN | B.Cu | crosses a split: from GND on In2.Cu to +3V3_BOSON on In2.Cu (accepted) | 0.3 | – | 165.6, 119.4 |
| 7 | HOST_PWR_EN | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 165.9, 119.1 |
| 8 | HOST_SYNC_DIR | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 130.2, 119.7 |
| 9 | HOST_UART_RX | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 148.9, 119.7 |
| 10 | +5V_HOST | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 153.7, 100.3 |
| 11 | +5V_HOST | B.Cu | crosses a split: from GND on In2.Cu to +3V3_BOSON on In2.Cu (accepted) | 0.2 | – | 153.7, 104.3 |
| 12 | +5V_HOST | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 153.7, 104.9 |
| 13 | BOSON_RESET_N | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 158.1, 104.3 |
| 14 | BOSON_RESET_N | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 158.1, 104.9 |
| 15 | BOSON_UART_SIN | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 141.6, 106.3 |
| 16 | CMOS_D1 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 130.3, 106.3 |
| 17 | CMOS_D3 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 131.2, 106.3 |
| 18 | HOST_D12 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 142.0, 119.7 |
| 19 | HOST_D3 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 137.2, 119.7 |
| 20 | HOST_D5 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 145.2, 119.7 |
| 21 | HOST_D6 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 139.6, 119.7 |
| 22 | HOST_D7 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 144.4, 119.7 |
| 23 | HOST_D8 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 146.8, 119.7 |
| 24 | HOST_D9 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 138.0, 119.7 |
| 25 | HOST_HSYNC | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 135.6, 119.7 |
| 26 | HOST_UART_TX | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 142.8, 119.7 |
| 27 | HOST_VALID | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 134.8, 119.7 |
| 28 | VBUS | B.Cu | crosses a split: from GND on In2.Cu to +3V3_BOSON on In2.Cu (accepted) | 0.2 | – | 152.2, 100.3 |
| 29 | HOST_SYNC_DIR | B.Cu | crosses a gap: over a gap in +1V8 on In2.Cu (accepted) | 3.1 | 13 | 126.2, 117.4 |
| 30 | CORE_EN | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 2.2 | 3 | 169.9, 115.1 |
| 31 | HOST_D10 | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 0.0 | 3 | 140.4, 118.2 |
| 32 | HOST_D11 | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 0.2 | 3 | 130.8, 117.9 |
| 33 | +3V3_CORE | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 2.2 | 2 | 163.0, 108.9 |
| 34 | +5V_HOST | B.Cu | runs off the plane: off the edge of GND on In2.Cu (accepted) | 2.1 | – | 129.8, 122.3 |
| 35 | HOST_VALID | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 8.6 mm away (accepted) | – | – | 127.7, 118.1 |
| 36 | HOST_SYNC_DIR | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C20, is 7.6 mm away (accepted) | – | – | 124.7, 114.5 |
| 37 | HOST_D3 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 6.4 mm away (accepted) | – | – | 130.3, 118.1 |
| 38 | VBUS | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +3V3_BOSON on the other, and the nearest part between them, C15, is 6.3 mm away (accepted) | – | – | 151.1, 102.6 |
| 39 | HOST_D12 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 6.2 mm away (accepted) | – | – | 139.9, 118.0 |
| 40 | HOST_D14 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C27, is 6.2 mm away (accepted) | – | – | 149.5, 118.1 |
| 41 | HOST_UART_TX | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C27, is 5.8 mm away (accepted) | – | – | 140.9, 118.4 |
| 42 | HOST_D13 | F.Cu to B.Cu | changes layer with no return path close by: the nearest GND via is 5.7 mm away (accepted) | – | – | 142.8, 127.9 |
| 43 | HOST_D8 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C27, is 5.4 mm away (accepted) | – | – | 148.3, 118.1 |
| 44 | HOST_D9 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 5.4 mm away (accepted) | – | – | 131.3, 117.8 |
| 45 | CMOS_D1 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C24, is 5.2 mm away (accepted) | – | – | 130.3, 107.6 |

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 727 | 41.9 |
| B.Cu | In2.Cu | 352 | 44.2 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 4 | 907 |
| In1.Cu | `GND` | 1 | 2,193 |
| In2.Cu | `+1V8` | 1 | 483 |
| In2.Cu | `+3V3` | 1 | 66 |
| In2.Cu | `+3V3_BOSON` | 1 | 175 |
| In2.Cu | `+5V` | 1 | 55 |
| In2.Cu | `GND` | 2 | 1,339 |
| B.Cu | `GND` | 2 | 1,592 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `19f4d0aa413e43b40f2b97db575b83d298ab5f815fcf92bfc387b8556faf4258` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `2e0a97f0683c897a…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-26 08:44:22 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints
