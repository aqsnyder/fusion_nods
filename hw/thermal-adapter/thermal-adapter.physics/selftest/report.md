# Reader self-test: thermal-adapter

**✓ Every one of the 105 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

The same nets read as one piece as in the record of 2026-12-22 13:54 UTC (the board file has changed since).

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 461 |
| Track segments | 841 |
| Vias | 154 |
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
| Board checksum (SHA-256) | `c89f3d9a28ef224652a92932cd76986b278fd16d760453f095ec08728de737c8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `5ad07e2a00ff4ae4…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-23 09:37:54 UTC |
