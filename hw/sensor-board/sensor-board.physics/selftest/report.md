# Reader self-test: sensor-board

**✓ Every one of the 35 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 05:38 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 334 |
| Track segments | 549 |
| Vias | 197 |
| Filled pour outlines | 61 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `54cd6822a97129a3f68a062fbf09d06547109c5ec2305d5639ba3bd5c547395f` |
| Board commit | `12c74c7ae2c99db3e5b232e314e78cd6b6c4a2a2`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest sensor-board.kicad_pcb` |
| Run at | 2026-12-25 06:17:00 UTC |
