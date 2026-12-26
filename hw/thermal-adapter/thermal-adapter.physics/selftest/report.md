# Reader self-test: thermal-adapter

**✓ Every one of the 105 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 20:52 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 461 |
| Track segments | 823 |
| Vias | 156 |
| Filled pour outlines | 90 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `19f4d0aa413e43b40f2b97db575b83d298ab5f815fcf92bfc387b8556faf4258` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `2e0a97f0683c897a…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-26 08:44:22 UTC |
