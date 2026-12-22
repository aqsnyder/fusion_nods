# Reader self-test: sensor-board

**✓ Every one of the 35 nets with two or more pads reads as one piece of copper**

The self-test checks the reader, not the board: every other check works from the copper the reader finds, so a net it sees in pieces would give wrong results. Pads, tracks, vias, pours and copper drawn as graphics are compared as exact shapes.

![All the copper the reader found, layer by layer](copper.png)

*All the copper the reader found, layer by layer*

|  |  |
|---|---|
| Pads | 328 |
| Track segments | 541 |
| Vias | 200 |
| Filled pour outlines | 61 |
| Copper shapes drawn as graphics | 0 |
| Pieces of copper with no pad on them | 0 |
| Compared with KiCad's DRC report | no |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `421dcd4101d3528504b9d468d705df57ce13645666ba5214eba8338d055e2bd4` |
| Board commit | `cc32dbafa0b428e00563953c11fb94841e010f4e` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all hw/sensor-board/sensor-board.kicad_pcb` |
| Run at | 2026-12-22 12:18:50 UTC |
