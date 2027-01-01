# Camera flex

Joins a low-light sensor board (B) to the main board (A). Two per goggle, the same part on both sides. 39 straight conductors over a
ground plane, no parts.

**Revision 0.1 is a draft for review. Nothing has been ordered.**

![Both sides of the flex, lying flat, drawn by KiCad](../../docs/assets/img/boards/camera-flex.png)

| | |
|---|---|
| Size | 12.0 x 25.1 mm flat |
| Build | [PCBWay's flex build no. 4](../tools/stackups.py) (D-116): 2 copper layers, 18 um, on 25 um of polyimide with 20 um of glue on each face, coverlay 12.5 + 15 um on both, ENIG: 0.156 mm |
| Stiffeners, on the back | Polyimide behind both rows of contacts, for 0.20 mm +-0.03 in all |
| Fab profile | `pcbway-flex` (0.1 mm track and gap, 0.4/0.2 mm vias) |
| Impedance | *101 ohm* for the five pairs, 0.10 mm lines at 0.30 mm pitch. MIPI D-PHY allows 80 to 125 |
| Checks (2026-12-22) | ERC 0. DRC 0 with schematic parity. `fab.py verify` passes |
| kicad-physics, [records](camera-flex.physics) | 8 mV lost in the camera's supply at 0.3 A and 1 mV in its return. 61 °C at most in air of 60 °C. The five pairs are 101 Ω over 19 of 20 mm |
| kicad-spice | Not needed: it carries no parts, only copper from one connector to the other |
| kicad-assembly, [drawing](assembly) | One drawing with the contacts and where they go. No part is fitted |
| kicad-review, [notes](camera-flex.review.toml) | Nothing grave. 3 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export` build the PCBWay package from the commit with no failed check |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass. The contacts follow Hirose's drawing ([list](../lib/CHECKED.md)) |

Contacts are on the same face at both ends, for Hirose FH26W-39S-0.3SHW(60) on both boards. **Contact n at board B is contact 40 - n at
board A.** The signals are listed in [`docs/boards.md`](../../docs/boards.md#b-to-a-one-flex-per-camera). Every pair has a ground
conductor on both sides, and no pair crosses another. The nets are called `D0` to `D3` after the places on board A's plugs: which of the sensor's lanes lies on them is
board B's choice.

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/camera-flex_architecture.svg)

## Bends

Down behind board B, forward under the camera, down through the window in the housing's floor, forward into board A's connector: three
bends of 90 degrees, 1.2 mm inside radius. The zones are on the layer `Bends`, the stiffeners on `Stiffener.Back`. The first bend
starts right at the end of the stiffener, so form it over a 2.4 mm pin before fitting, not by pushing on the connector. The flex is
0.5 mm longer than its path, which the drop takes up by leaning.

## Before an order

- [ ] Fold a paper or bare polyimide copy into the printed housing: length, bend positions, room at both connectors (Q-71).
- [ ] Have PCBWay confirm the build and 100 ohm on the five pairs. JLCPCB [doesn't control impedance on flexes](https://jlcpcb.com/capabilities/flex-pcb-capabilities).
- [ ] Hirose advises against copper on both sides of the flex next to an FH26. The ground on the back therefore ends 3.0 mm before each
      tip. Ask Hirose, or try it, whether that is enough.

## Changing it

The sheet and the board are generated. Edit the scripts in `gen/`, not the KiCad files, then run, with KiCad 10's Python:

```sh
python3 hw/camera-flex/gen/gen_sch.py && python3 hw/tools/frontpages.py hw/camera-flex
python3 hw/camera-flex/gen/layout.py
```

The tail's footprint, the stack-up and the drawing helpers come from [`hw/thermal-flex/gen`](../thermal-flex/README.md#changing-it).
