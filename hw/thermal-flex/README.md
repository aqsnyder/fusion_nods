# Thermal flex (board C in the goggle)

Carries the mate of a Teledyne FLIR Boson+ or Boson (80-pin Hirose DF40) and plugs into board A with a 39-way tail. It does in the
goggle what the bench adapter ([`hw/thermal-adapter`](../thermal-adapter/README.md)) does on the development kit, without the
adapter's buffers: board A has the supply, and the FPGA bank it reaches is fixed at 1.8 V.

**Revision 0.1 is a draft for review. Nothing has been ordered.**

![Both sides of the flex, lying flat, drawn by KiCad](../../docs/assets/img/boards/thermal-flex.png)

| | |
|---|---|
| Size | 19.6 x 41.0 mm flat. 19.6 mm wide at the core, 12.0 mm from there to the tail |
| Build | [PCBWay's flex build no. 4](../tools/stackups.py) (D-116): 2 copper layers, 18 um, on 25 um of polyimide with 20 um of glue on each face, coverlay 12.5 + 15 um on both, ENIG: 0.156 mm |
| Stiffeners, on the back | FR4 0.3 mm behind J1 and the small parts. Polyimide behind the contacts, for 0.20 mm +-0.03 in all |
| Fab profile | `pcbway-flex` (0.1 mm track and gap, 0.4/0.2 mm vias) |
| Impedance | *53 ohm* for a single 0.10 mm line, *92 ohm* for the USB pair, 0.12 mm lines at 0.30 mm pitch |
| Parts | J1, three capacitors, four resistors, all with `MPN` and `Manufacturer`. J2 is copper only |
| Checks (2026-12-25) | ERC 0. DRC 0 with schematic parity. `fab.py verify` passes |
| kicad-physics, [records](thermal-flex.physics) | While the core's shutter moves (1.03 A) its supply loses 34 mV here and the return 10 mV, which [the sum on board A](../main-board/README.md#the-thermal-cores-33-v) allows for. 69 °C at most in air of 60 °C. USB pair 92 Ω, except 5 mm where it fans out and passes vias |
| kicad-spice, [records](thermal-flex.spice) | The two pull-up dividers give 1.83 V, and 1.70 to 1.90 V over supply and resistor tolerance (1.98 V allowed) |
| kicad-assembly, [drawings](assembly) | One drawing and the pick list: 8 parts, 5 part numbers |
| kicad-review, [notes](thermal-flex.review.toml) | Nothing grave. 4 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export` build the PCBWay package from the commit with no failed check |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass. No part was imported: J1's land and the tail follow Hirose's drawings ([list](../lib/CHECKED.md)) |

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/thermal-flex_architecture.svg)

## The tail (J2, for Hirose FH26W-39S-0.3SHW(60) on board A)

Contact 1 is at the wearer's right. The order follows the core's own connector, so no conductor crosses another.

| Contact | Net | Contact | Net | Contact | Net |
|---|---|---|---|---|---|
| 1, 7, 10, 21, 31, 33, 39 | GND | 16 | `CMOS_D4` | 27 | `CMOS_D12` |
| 2-6 | `+3V3_CORE` | 17 | `CMOS_D6` | 28 | `CMOS_D2` |
| 8 | `USB_D_N` | 18 | `CMOS_D7` | 29 | `CMOS_VSYNC` |
| 9 | `USB_D_P` | 19 | `CORE_UART_SIN` | 30 | `CMOS_D3` |
| 11 | `USB_VBUS` | 20 | `CMOS_D15` | 32 | `CMOS_PCLK` |
| 12 | `CMOS_D14` | 22 | `CMOS_D13` | 34 | `CMOS_D1` |
| 13 | `CORE_RESET_N` | 23 | `CORE_UART_SOUT` | 35 | `CORE_EXT_SYNC` |
| 14 | `CMOS_D8` | 24 | `CMOS_D9` | 36 | `CMOS_HSYNC` |
| 15 | `CMOS_D5` | 25 | `CMOS_D10` | 37 | `CMOS_D0` |
| | | 26 | `CMOS_D11` | 38 | `CMOS_VALID` |

- **Every signal is 1.8 V**, 1.98 V at most. Nothing on this flex protects the core from a wrong level.
- **Pull-ups.** FLIR asks for 4.7 k to 10 k to 1.8 V on `uart_apb_sin` and on pin 58. The flex has only 3.3 V, so each is a divider,
  10 k over 12 k: 1.83 V behind 5.5 k, 1.89 V with the supply at its upper limit. They are live only while the core is, so nothing
  feeds a core that is off. Board A fits no pull-up of its own and keeps its driver off while the core is.
- **Reset** has no pull-up. FLIR wants it to float while the core starts.

## Bends

Down behind the core, forward under it, down through the window in the housing's floor, forward into board A's connector: three bends
of 90 degrees, 1.2 mm inside radius, 7.7 times the thickness (PCBWay asks for 7 to 10 on two layers). The zones are on the layer
`Bends`, the stiffeners on `Stiffener.Back`. The flex is 0.5 mm longer than its path, which the drop takes up by leaning.

Form the bends over a 2.4 mm pin before fitting, so that the flex does not pull on the connectors. It is made to be bent once.

## Before an order

- [ ] **Check J1 against a real core.** The pads follow the rear view in FLIR's datasheet, not a part in hand ([Q-28](../../docs/open-questions.md)). With no core
      fitted, power the flex and measure 3.3 V at pads 2, 4, 6, 8 and 0 V at 1, 3, 5, 7.
- [ ] Fold a paper or bare polyimide copy into the printed housing: length, bend positions, room at board A's connector (Q-71).
- [ ] Have PCBWay confirm the build and 90 ohm on the USB pair. JLCPCB [doesn't control impedance on flexes](https://jlcpcb.com/capabilities/flex-pcb-capabilities).
- [ ] Hirose advises against copper on both sides of the flex next to an FH26. The ground on the back therefore ends 3.0 mm before the
      tip, outside the connector. Ask Hirose, or try it, whether that is enough.
- [ ] Order it assembled: a DF40 is hard to solder by hand on a flex.

## Changing it

The sheet and the board are generated. Edit the scripts in `gen/`, not the KiCad files, then run, with KiCad 10's Python:

```sh
python3 hw/thermal-flex/gen/mklib.py        # connector footprints of both flexes
python3 hw/thermal-flex/gen/gen_sch.py && python3 hw/tools/frontpages.py hw/thermal-flex
python3 hw/thermal-flex/gen/layout.py
```

`pins.py` holds the pin table. `flexlib.py` (stack-up, bends, tails) and `shared.py` also serve the
[camera flex](../camera-flex/README.md) and the [light boards](../led-boards/README.md).

Sources: [Boson+ datasheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) (release 117 since the autumn of 2026, whatever the file's name says), Hirose FH26 drawing EDC3-323714-05 on the
[part's page](https://www.hirose.com/en/product/p/CL0580-2412-8-60), [PCBWay flex capability](https://pcbway.com/FPC-Rigid-Flex-PCB.html).
