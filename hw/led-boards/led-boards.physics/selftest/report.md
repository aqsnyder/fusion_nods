# Reader self-test: led-boards

**✓ Every one of the 10 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 13:42 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 23 |
| Track segments | 8 |
| Vias | 0 |
| Filled pour outlines | 6 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `led-boards.kicad_pcb` |
| Board checksum (SHA-256) | `ec8c5716b034dfc34d9eb4a13e9b7cdabf8d4268c665acb69ab5b71372b323d3` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `led-boards.physics.toml` (SHA-256 `eee665d3d48deaf0…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all led-boards.kicad_pcb` |
| Run at | 2026-12-23 09:41:52 UTC |
