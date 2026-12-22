# Reader self-test: camera-flex

**✓ Every one of the 19 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 78 |
| Track segments | 348 |
| Vias | 48 |
| Filled pour outlines | 1 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `05b07dde121e2ff4a40eb3bf2e97bf50618da7bbc46f02be3a0e0341a53af67c` |
| Board commit | `3a731e3703757f8807afc8f12517e0d3bd2a677a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all camera-flex.kicad_pcb` |
| Run at | 2026-12-22 13:25:57 UTC |
