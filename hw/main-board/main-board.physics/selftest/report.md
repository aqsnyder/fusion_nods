# Reader self-test: main-board

**✓ Every one of the 289 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 17:04 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1624 |
| Track segments | 11794 |
| Vias | 1804 |
| Filled pour outlines | 481 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `95d1ed9ee07bfe172824bc684968a561a7da7fa76cf6714c8f8ba220e2750409` |
| Board commit | `50c9d546f5b72863b637eddef29878f06f42a624`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4d01d38feb216537…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-22 22:39:12 UTC |
