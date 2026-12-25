# Reader self-test: screen-adapter

**✓ Every one of the 37 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 06:17 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 162 |
| Track segments | 459 |
| Vias | 95 |
| Filled pour outlines | 26 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Reader notes

- not read: 1 copper shapes drawn inside footprints

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `1602d2e9994047e3dc0585c7a9b1674a08c5d33f2b04af9a655504d6ad0be9e9` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest screen-adapter.kicad_pcb` |
| Run at | 2026-12-25 20:41:53 UTC |
