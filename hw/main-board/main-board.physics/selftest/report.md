# Reader self-test: main-board

**✓ Every one of the 287 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-23 09:30 UTC (same board file).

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
| Board checksum (SHA-256) | `da6bbadc1d22203c2b485cb0b79f383fb84792ce2fc3b00e7c43ae31307bb289` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `9bf3d5b92dd1bb97…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2026-12-23 09:42:56 UTC |
