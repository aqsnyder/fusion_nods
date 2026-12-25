# Reader self-test: main-board

**✓ Every one of the 286 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 00:44 UTC (the board file has changed since).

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
| Board checksum (SHA-256) | `025a76ca4da3d9a8e6b0e5a3d3515bd67b33a1f0a8cb0fa30952a7ffaebd3d84` |
| Board commit | `b8ff9b3860dace7e258145ea2514a4277fadf3b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `61ade17276336e71…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest main-board.kicad_pcb` |
| Run at | 2026-12-25 05:37:17 UTC |
