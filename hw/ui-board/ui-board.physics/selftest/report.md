# Reader self-test: ui-board

**✓ Every one of the 30 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-26 13:26 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 176 |
| Track segments | 371 |
| Vias | 116 |
| Filled pour outlines | 42 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `374e1b21e6d39155c6f430f092310dd13dfd9481df7635dcd290ef6f953754fe` |
| Board commit | `4c8ccb1cde7f80f7ecbe23631184cc1837a50558` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `b34785d53dff454b…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all ui-board.kicad_pcb` |
| Run at | 2027-01-02 01:59:59 UTC |
