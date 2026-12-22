# Reader self-test: main-board

**✓ Every one of the 287 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 14:40 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 1615 |
| Track segments | 11771 |
| Vias | 1803 |
| Filled pour outlines | 480 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `5e59f4adb909bacd5f553f7f834881f5f60fe2b85c0e667404a3529d245d8442` |
| Board commit | `6f5e1305303237a1a3f68c0e1e736631be461a0e` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `b23369f4591b5325…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest main-board.kicad_pcb` |
| Run at | 2026-12-22 14:48:36 UTC |
