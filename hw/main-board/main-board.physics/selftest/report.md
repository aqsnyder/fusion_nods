# Reader self-test: main-board

**✓ Every one of the 286 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 09:59 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1624 |
| Track segments | 11355 |
| Vias | 1803 |
| Filled pour outlines | 488 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7b36741a2d7611da7c21e11dec86b40340847a47c42fbea42f4ac81a7af4c460` |
| Board commit | `3a0bc0a912a8ada45a2f152ba13cd93a3899ccde` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `ba5ad54bb088a596…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest main-board.kicad_pcb` |
| Run at | 2026-12-25 11:21:55 UTC |
