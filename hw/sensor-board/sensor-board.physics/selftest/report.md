# Reader self-test: sensor-board

**✓ Every one of the 35 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-26 10:22 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 334 |
| Track segments | 593 |
| Vias | 203 |
| Filled pour outlines | 61 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `bbf44d21688294aabe1551b62be074581dce5f620d2cd8d89d550d23c396fdec` |
| Board commit | `1fa86563bc9d2153770c1fbd80580ad2315a0c35`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all sensor-board.kicad_pcb` |
| Run at | 2026-12-26 13:50:07 UTC |
