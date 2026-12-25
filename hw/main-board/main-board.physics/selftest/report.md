# Reader self-test: main-board

**✓ Every one of the 286 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 21:17 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1624 |
| Track segments | 15880 |
| Vias | 1803 |
| Filled pour outlines | 488 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `ba51d1af5f418d6620101020d1e95ac68432cc981fa2a473c14cd5edfb7a97a9` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4a62d9acc4f73306…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest main-board.kicad_pcb` |
| Run at | 2026-12-25 21:22:16 UTC |
