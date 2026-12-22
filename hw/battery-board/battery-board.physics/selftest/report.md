# Reader self-test: battery-board

**✓ Every one of the 46 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 12:24 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 226 |
| Track segments | 459 |
| Vias | 99 |
| Filled pour outlines | 79 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `1c5755d396be811aa4c4e9f60f75496cde7f1338732e93c05d10325dc8049b98` |
| Board commit | `19f83550df6ad57292b6fa42f70ee22988f8d5a3`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `64e9bd8bdf25c41a…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all battery-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:47 UTC |
