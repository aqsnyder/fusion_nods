# Reader self-test: display-board

**✓ Every one of the 72 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 14:27 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 390 |
| Track segments | 1693 |
| Vias | 326 |
| Filled pour outlines | 140 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `4ff7aeca606ae4d4dce7c35c06a18e1bea9c2742a8ec15dd7a52d4fcc607c4d8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all hw/display-board/display-board.kicad_pcb` |
| Run at | 2026-12-23 09:09:50 UTC |
