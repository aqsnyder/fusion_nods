# Reader self-test: display-board

**✓ Every one of the 72 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 20:41 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 390 |
| Track segments | 1693 |
| Vias | 326 |
| Filled pour outlines | 138 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `f61799199d66382ee345a9917002ad93438386c687563b238ba97c8bf874ffee` |
| Board commit | `08d913dfeba8e0c1414170e35f214c04ae3adb7d`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest display-board.kicad_pcb` |
| Run at | 2026-12-25 22:25:09 UTC |
