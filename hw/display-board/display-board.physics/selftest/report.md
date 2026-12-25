# Reader self-test: display-board

**✓ Every one of the 72 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-23 09:09 UTC (the board file has changed since).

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
| Board checksum (SHA-256) | `faab023f88e25ad1ee6da8425d73582d36c798459be0546c85b52ef9e4647002` |
| Board commit | `12c74c7ae2c99db3e5b232e314e78cd6b6c4a2a2`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest display-board.kicad_pcb` |
| Run at | 2026-12-25 06:17:05 UTC |
