# Reader self-test: battery-board

**✓ Every one of the 46 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-23 09:39 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 226 |
| Track segments | 466 |
| Vias | 102 |
| Filled pour outlines | 78 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `c8f47fdb864428cb224c3249167bd5bbb5b2222388f42d4e3b14f29c2abb6492` |
| Board commit | `b8ff9b3860dace7e258145ea2514a4277fadf3b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `a90c44ea29c391f0…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest battery-board.kicad_pcb` |
| Run at | 2026-12-25 05:38:32 UTC |
