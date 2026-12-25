# Reader self-test: main-board

**✓ Every one of the 287 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 00:27 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1626 |
| Track segments | 11363 |
| Vias | 1800 |
| Filled pour outlines | 480 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `da7692812dbbeaccc90f9033cf994dc1bd8c0f7ea9961e5ce63e294d8d5acac5` |
| Board commit | `747efcc8d580813a6629667b46d17612187a9612` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `d911acb1c3218f8b…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest main-board.kicad_pcb` |
| Run at | 2026-12-25 00:44:51 UTC |
