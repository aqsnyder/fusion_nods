# Reader self-test: ui-board

**✓ Every one of the 30 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-23 09:35 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 176 |
| Track segments | 497 |
| Vias | 117 |
| Filled pour outlines | 37 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `f2c0cdb76e8a2268626e3da86431a1e71f01ed3a9e7015f95cd1a9e3f74657f0` |
| Board commit | `d1dfba15d9682defbc3a4ffadb33633ae7d8e6ca` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `9b6f2da4be491c9a…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all ui-board.kicad_pcb` |
| Run at | 2026-12-23 09:51:42 UTC |
