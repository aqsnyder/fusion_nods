# Heat: led-boards

**✓ All 2 heat cases are within their limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All three on without a pause, housing at 45 C | 45 | 1.5 | 55.4 | 10.4 | D1 on F.Cu | ok |
| All the power as heat, housing at 45 C | 45 | 4.38 | 75.3 | 30.4 | D1 on F.Cu | ok |

Since the record of 2026-12-22 13:26 UTC (the board file has changed since):

- All three on without a pause, housing at 45 C: hottest 55.4 °C, was 56.6
- All the power as heat, housing at 45 C: hottest 75.3 °C, was 78.7

## All three on without a pause, housing at 45 C

![All three on without a pause, housing at 45 C: the temperature of the copper, layer by layer](heat1_All_three_on_without_a_pause__housing_at_45_C.png)

*All three on without a pause, housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.5 W: 1.5 W from the parts and 3.9 mW made in the rails' copper |
| Air | 45 °C; the top face loses 5 W/(m² K) to it and the bottom face 5000 |
| Hottest copper | 55.4 °C, 10.4 K over the air, on F.Cu at (140.4, 100.0) mm, by `D1:3` |
| Heat leaves by | the top face 0.0023 W, the bottom face 1.5 W |
| Grid | 0.2 mm, 12856 nodes; on a 0.4 mm grid the hottest point is at 55.4 °C (-0.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `D1:3` | 0.5 | 54.1 | 55.4 |
| `D2:3` | 0.5 | 54.1 | 55.4 |
| `D3:3` | 0.5 | 53.5 | 54.9 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| Flood left: wire to anode | 0.94 | 0.8 |
| Flood left: cathode to wire | 0.94 | 0.8 |
| Flood right: wire to anode | 0.94 | 0.8 |
| Flood right: cathode to wire | 0.94 | 0.8 |
| Spot: wire to anode | 0.94 | 0.3 |
| Spot: cathode to wire | 0.94 | 0.3 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `D1` | 55.0 |
| `D2` | 54.9 |
| `D3` | 54.5 |
| `J9` | 47.3 |
| `J5` | 46.7 |
| `J1` | 46.7 |
| `RT1` | 46.6 |
| `RT2` | 46.6 |
| `J10` | 46.5 |
| `J3` | 46.5 |

## All the power as heat, housing at 45 C

![All the power as heat, housing at 45 C: the temperature of the copper, layer by layer](heat2_All_the_power_as_heat__housing_at_45_C.png)

*All the power as heat, housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 4.38 W: 4.38 W from the parts and 3.9 mW made in the rails' copper |
| Air | 45 °C; the top face loses 5 W/(m² K) to it and the bottom face 5000 |
| Hottest copper | 75.3 °C, 30.4 K over the air, on F.Cu at (140.4, 100.0) mm, by `D1:3` |
| Heat leaves by | the top face 0.00669 W, the bottom face 4.38 W |
| Grid | 0.2 mm, 12856 nodes; on a 0.4 mm grid the hottest point is at 75.3 °C (-0.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `D1:3` | 1.46 | 71.6 | 75.3 |
| `D2:3` | 1.46 | 71.5 | 75.2 |
| `D3:3` | 1.46 | 70.0 | 74.0 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| Flood left: wire to anode | 0.94 | 0.8 |
| Flood left: cathode to wire | 0.94 | 0.8 |
| Flood right: wire to anode | 0.94 | 0.8 |
| Flood right: cathode to wire | 0.94 | 0.8 |
| Spot: wire to anode | 0.94 | 0.3 |
| Spot: cathode to wire | 0.94 | 0.3 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `D1` | 74.1 |
| `D2` | 74.0 |
| `D3` | 72.7 |
| `J9` | 51.7 |
| `J5` | 49.9 |
| `J1` | 49.9 |
| `RT1` | 49.7 |
| `RT2` | 49.7 |
| `J10` | 49.3 |
| `J3` | 49.3 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| insulation | sheet | 0.1 mm | 1 |
| dielectric 1 | sheet | 0.81 mm | 140 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `led-boards.kicad_pcb` |
| Board checksum (SHA-256) | `af82760c54534c669aa6015f2595b2ac35df1d9a599ca92a153e00368ec19743` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `led-boards.physics.toml` (SHA-256 `eee665d3d48deaf0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all led-boards.kicad_pcb` |
| Run at | 2026-12-22 13:42:40 UTC |
