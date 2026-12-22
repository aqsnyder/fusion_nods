# Reader self-test: battery-board

**✓ Every one of the 46 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 12:20 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 226 |
| Track segments | 459 |
| Vias | 99 |
| Filled pour outlines | 79 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `093dee40df1d169bb7629c8b6ac7c8ca037e3c1ca09c658bb5b496f159f2927d` |
| Board commit | `2ee504b844142a4cb8fca091a4965010c0eb8206` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `64e9bd8bdf25c41a…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all battery-board.kicad_pcb` |
| Run at | 2026-12-22 12:24:16 UTC |
