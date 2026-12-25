# Reader self-test: thermal-adapter

**✓ Every one of the 105 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 00:28 UTC (same board file).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 461 |
| Track segments | 822 |
| Vias | 155 |
| Filled pour outlines | 87 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `d7bce53b5c43bfd7a6f7be6ca54745b021ac3ba2976a60381489ff987eda954e` |
| Board commit | `747efcc8d580813a6629667b46d17612187a9612` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `96888095346a7d3d…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest thermal-adapter.kicad_pcb` |
| Run at | 2026-12-25 00:46:27 UTC |
