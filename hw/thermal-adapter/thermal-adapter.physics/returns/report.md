# Return paths: thermal-adapter

**✓ 38 places to look at: 25 crossings of a split, 4 crossings of a gap, 9 layer changes with no return path close by; 38 accepted. Within the limit of 0**

A signal's return current runs in the plane next to its track, right under it. Where the plane has a gap or an edge under the track, the return has to go round, and the loop that opens is what radiates and picks up noise. This is a screen of the copper, not a solution of it: it says where to look.

1,072 mm of track were screened, and 79.3 mm of it (7 %) have no plane under them on the layer above or below. Most of that is usually the clearance round a via or a pad, which is left out: a gap is listed when the way round it is 2 mm or more, a run off the plane when it is 2 mm or more, a split always, and a layer change when the nearest return path is more than 5 mm away.

60 layer changes need a return path (the nearest is 2.6 mm away at the median, 6.3 mm at worst). That is a via that takes a signal between two layers whose planes are not the same piece of copper, so its return has to change plane as well: through a via of the planes' net where both are on one net, and through a part between the two nets, a decoupling capacitor, where they are not.

Since the record of 2026-12-22 13:27 UTC (the board file has changed since):

- gone: CMOS_D13 on B.Cu: crosses a split
- gone: CMOS_D8 on B.Cu: crosses a split, 3 times

| # | Net | Layer | It | No plane for (mm) | Way round (mm) | At (mm) |
|---|---|---|---|---|---|---|
| 1 | CMOS_D11 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 132.8, 106.3 |
| 2 | CMOS_D5 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 147.3, 106.3 |
| 3 | CMOS_D6 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 139.0, 106.3 |
| 4 | HOST_EXT_SYNC | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.3 | – | 132.1, 119.7 |
| 5 | HOST_UART_RX | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 148.9, 119.7 |
| 6 | +3V3_CORE | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.3 | – | 164.1, 110.7 |
| 7 | +5V_HOST | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 146.8, 119.7 |
| 8 | +5V_HOST | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 153.7, 100.9 |
| 9 | +5V_HOST | B.Cu | crosses a split: from GND on In2.Cu to +3V3_BOSON on In2.Cu (accepted) | 0.2 | – | 153.7, 104.3 |
| 10 | +5V_HOST | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 153.7, 104.9 |
| 11 | BOSON_RESET_N | B.Cu | crosses a split: from +3V3_BOSON on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 158.1, 104.3 |
| 12 | BOSON_RESET_N | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 158.1, 104.9 |
| 13 | BOSON_UART_SIN | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 141.6, 106.3 |
| 14 | CMOS_D1 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 130.3, 106.3 |
| 15 | CMOS_D3 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 131.2, 106.3 |
| 16 | HOST_D12 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 140.4, 119.7 |
| 17 | HOST_D14 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 145.2, 119.7 |
| 18 | HOST_D3 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 135.6, 119.7 |
| 19 | HOST_D6 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 138.0, 119.7 |
| 20 | HOST_D7 | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 142.8, 119.7 |
| 21 | HOST_D9 | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 137.2, 119.7 |
| 22 | HOST_HSYNC | B.Cu | crosses a split: from +1V8 on In2.Cu to GND on In2.Cu (accepted) | 0.2 | – | 134.8, 119.7 |
| 23 | HOST_UART_TX | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 142.0, 119.7 |
| 24 | HOST_VSYNC | B.Cu | crosses a split: from GND on In2.Cu to +1V8 on In2.Cu (accepted) | 0.2 | – | 139.6, 119.7 |
| 25 | VBUS | B.Cu | crosses a split: from GND on In2.Cu to +3V3_BOSON on In2.Cu (accepted) | 0.2 | – | 152.2, 100.9 |
| 26 | CORE_EN | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 2.2 | 3 | 169.9, 115.1 |
| 27 | HOST_VSYNC | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 0.0 | 3 | 139.9, 123.8 |
| 28 | HOST_VALID | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 0.1 | 3 | 132.9, 124.0 |
| 29 | +3V3_CORE | F.Cu | crosses a gap: over a gap in GND on In1.Cu (accepted) | 2.2 | 2 | 163.0, 108.9 |
| 30 | VBUS | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +3V3_BOSON on the other, and the nearest part between them, C15, is 6.3 mm away (accepted) | – | – | 151.1, 102.6 |
| 31 | HOST_HSYNC | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 6.1 mm away (accepted) | – | – | 129.7, 116.6 |
| 32 | HOST_D12 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 5.9 mm away (accepted) | – | – | 139.7, 117.8 |
| 33 | HOST_VSYNC | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C25, is 5.9 mm away (accepted) | – | – | 139.3, 118.2 |
| 34 | HOST_EXT_SYNC | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C20, is 5.8 mm away (accepted) | – | – | 125.4, 112.4 |
| 35 | HOST_UART_TX | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C27, is 5.8 mm away (accepted) | – | – | 141.0, 118.4 |
| 36 | HOST_EXT_SYNC | F.Cu to B.Cu | changes layer with no return path close by: the nearest GND via is 5.7 mm away (accepted) | – | – | 130.0, 127.3 |
| 37 | CMOS_D1 | F.Cu to B.Cu | changes layer with no return path close by: its planes are GND on one side and +1V8 on the other, and the nearest part between them, C24, is 5.2 mm away (accepted) | – | – | 130.3, 107.6 |
| 38 | HOST_D6 | F.Cu to B.Cu | changes layer with no return path close by: the nearest GND via is 5.1 mm away (accepted) | – | – | 137.5, 118.6 |

## F.Cu

![F.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_F_Cu.png)

*F.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## B.Cu

![B.Cu: the planes next to it, its tracks, and the stretches with no plane under them](returns_B_Cu.png)

*B.Cu: the planes next to it, its tracks, and the stretches with no plane under them*

## What was screened

| Layer | Its planes are on | Track screened (mm) | No plane under (mm) |
|---|---|---|---|
| F.Cu | In1.Cu | 773 | 41.3 |
| B.Cu | In2.Cu | 299 | 38.0 |

## What was taken as a plane

| Layer | Net | Pieces | Area (mm²) |
|---|---|---|---|
| F.Cu | `GND` | 4 | 807 |
| In1.Cu | `GND` | 1 | 2,184 |
| In2.Cu | `+1V8` | 1 | 494 |
| In2.Cu | `+3V3` | 1 | 66 |
| In2.Cu | `+3V3_BOSON` | 1 | 142 |
| In2.Cu | `+5V` | 1 | 55 |
| In2.Cu | `GND` | 1 | 1,368 |
| B.Cu | `GND` | 1 | 1,656 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `25aa960e99c1de9457b13944d3d1c47c011392e40c13323d1cb3e97435642b1b` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `5ad07e2a00ff4ae4…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics returns thermal-adapter.kicad_pcb` |
| Run at | 2026-12-22 13:54:15 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints
