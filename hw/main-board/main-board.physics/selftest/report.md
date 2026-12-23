# Reader self-test: main-board

**✓ Every one of the 287 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-23 09:42 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1624 |
| Track segments | 11411 |
| Vias | 1794 |
| Filled pour outlines | 479 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7314b9704248a8b58d5aad09cf3a13ced899701ac308bfc0b23d027da2a06268` |
| Board commit | `4f31ecaa46fb865183903717e4793e224ba5795c`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `661a2b099170fcce…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-23 14:18:14 UTC |
