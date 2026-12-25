# Reader self-test: thermal-flex

**✓ Every one of the 30 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-25 20:44 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 133 |
| Track segments | 391 |
| Vias | 73 |
| Filled pour outlines | 5 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `bf08ac805e6e00170f99fba1dcd7a0750d1bce4bc9e4326fe95f80aca67e0c27` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `dcde88d508273e72…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics selftest thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 20:52:52 UTC |
