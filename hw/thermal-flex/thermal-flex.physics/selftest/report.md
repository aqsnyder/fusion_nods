# Reader self-test: thermal-flex

**✓ Every one of the 30 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 13:54 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 133 |
| Track segments | 379 |
| Vias | 73 |
| Filled pour outlines | 5 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `e4db77fc22f91ad718cbe19b9f2f7fd46c9feb6182ad1c4daa56441dcf1ce2f2` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `96727b7c49a721c0…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all thermal-flex.kicad_pcb` |
| Run at | 2026-12-23 09:40:24 UTC |
