# Reader self-test: display-board

**✓ Every one of the 62 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 12:32 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 322 |
| Track segments | 1333 |
| Vias | 271 |
| Filled pour outlines | 111 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `97b46fd65bb67ad403a9b2a1f2eab5c2baa110c70f9be655336a89d06b35d651` |
| Board commit | `1a6923816ddebfd0a1234f4301530e0784a1bc9d`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `ae4a002b1c99b960…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 12:35:30 UTC |
