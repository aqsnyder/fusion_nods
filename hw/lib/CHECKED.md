# What our own footprints were checked against

Every footprint in `lib_fp/` is our own drawing or a changed copy of KiCad's. SnapMagic's licence allows its files inside a
board design but not as separate files on another website, and DigiKey's agreement allows its downloads for internal use
only. So this public repository keeps the comparison, not the files:

- **File:** from the part's page on DigiKey, tab "EDA/CAD Models", format "KiCad (V6 and later)".
  `python3 hw/vendorcheck.py <zip>` finds the part on our boards and compares every pad's place and size and every pin's
  name. Larger differences than 0.05 mm in place or 0.10 mm in size are looked at.
- **Drawing:** the sizes were read from the maker's own drawing. It counts more than a file where the two differ.

`python3 hw/toolcheck.py` reads the table: a footprint that is on a board and not in it, or whose result starts with
"open", is reported. Add a row with every new part.

| Footprint | Part, board | Checked against | Result |
|---|---|---|---|
| `BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_ViaInPad` | IS43LQ32256B-053BLI: main-board U2 | ISSI's [data sheet, revision 0D](https://www.lcsc.com/datasheet/C19673758.pdf): package outline (page 293) and ball map (page 2) | the same places, pitch, body and height; mask opening 0.27 mm for 0.35 mm balls; all 200 ball names as in the map, 2026-12-22 |
| `Flex_Tail_FH26-39_P0.3mm` | end of a flex for Hirose FH26W-39S-0.3SHW(60): thermal-flex J2, camera-flex J1 and J2 | Hirose's drawing EDC3-323714-05, sheet 2 | drawn from it, 2026-12-22 |
| `Hirose_DF40C-80DS-0.4V_Boson` | DF40C-80DS-0.4V(51): thermal-flex J1 | Hirose's drawing EDC3-311352-00; SnapMagic's file | the land is the drawing's. The file's pads run 0.44 mm further inward, over the strip that Hirose wants free of other copper; ours do not. Pad numbers are FLIR's (figure 5 of the Boson data sheet), not Hirose's, 2026-12-22 |
| `Hirose_DF40HC(4.0)-80DS-0.4V_Boson` | DF40HC(4.0)-80DS-0.4V(51): thermal-adapter J1 | Hirose's drawing of the part | the land is the drawing's. Pad numbers as above, 2026-12-22 |
| `IPEX_CABLINE-CA-II_20682-030E-02` | 20682-030E-02: display-board J1, main-board J4 and J5, screen-adapter J2 | I-PEX's drawing 20682, revision 20, sheet 5, and I-PEX's 3D model | drawn from it, contacts and shell pads match the 3D model (Q-65), 2026-12-22 |
| `LFBGA-484_18x18mm_Layout22x22_P0.8mm_ViaInPad` | TI180J484I3: main-board U1 | Efinix's packaging guide 6.5 and pin table 2.6, the same for every speed and temperature grade | KiCad's, with vias in the pads. Body, pitch, 0.35 mm pads and ball names as in the guide and the table, 2026-12-22 |
| `Littelfuse_NANO2_451_453` | 0451005.MRL: battery-board F1 | pad layout in Littelfuse's 451/453 data sheet, page 4 | the same: 6.86 mm outside, 2.95 mm inside, 3.15 mm high, 2026-12-22 |
| `Molex_Pico-EZmate_78171-0006` | 78171-5006: ui-board J2, main-board J1, battery-board J2 | SnapMagic's file for 0781715006 | the same places, sizes within 0.06 mm, both anchor pads too (Q-48), 2026-12-22 |
| `MountingHole_1.7mm_M1.6` | hole for an M1.6 screw, without copper: battery-board | ISO 273, fine fit for M1.6: 1.7 mm | no part to compare |
| `MountingHole_1.7mm_M1.6_Pad` | hole for an M1.6 screw: sensor- and ui-board | ISO 273, fine fit for M1.6: 1.7 mm. The solder mask is open to 3.4 mm, for a head of 3.2 mm | no part to compare |
| `MountingHole_1.7mm_M1.6_Pad2.5mm` | the same: display-board | the same; its holes are 1.5 mm from the edge, and a fab wants 0.2 mm between copper and a routed edge | no part to compare |
| `MountingHole_2.2mm_M2_Ring4.0mm_Post4.4mm` | hole for an M2 screw between bare posts of the housing, with a bare ground ring on both faces: main-board | ISO 273, fine fit for M2: 2.2 mm. The ring begins 0.25 mm from the hole, a fab wants 0.2 | no part to compare |
| `MountingSlot_M3_3.2x5.2mm` | slot for an M3 screw: thermal-adapter, screen-adapter | ISO 273, fine fit for M3: 3.2 mm | no part to compare |
| `OSRAM_OSLON-Black_SFH4715B_3.75x3.75mm` | SFH 4715B: led-boards D1 to D3 | ams OSRAM's data sheet, version 1.3, pages 11 and 12 (drawing E062.3010.91-06) | drawn from it: copper, solder mask, paste and which pad is the cathode (Q-70), 2026-12-22 |
| `R_0402_1005Metric_NoPaste` | place that stays empty: sensor-board R2, led-boards RT2 | KiCad's `R_0402_1005Metric` | KiCad's, without solder paste |
| `R_1206_Vishay_WSLP_2m-5m9` | WSLP12063L000FEA: battery-board R24 | Vishay's [data sheet 30122](https://www.vishay.com/docs/30122/wslp.pdf) of 23-Nov-2026, solder pad table, 2 to 5.9 mΩ | drawn from it: pads 1.78 x 1.93 mm, 1.55 mm apart. The sheet of 2016 has another land for these values, 2026-12-23 |
| `Samtec_QTE-020-01-x-D-A` | QTE-020-01-F-D-A: thermal-adapter J2, screen-adapter J1 | Samtec's footprint print, revision E; SnapMagic's file | the same places and sizes, both locating holes too, 2026-12-22 |
| `Sony_LGA-122_20x16.8mm_P1.5mm` | IMX585AAMJ1-C: sensor-board U1 | Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) of the colour version, pages 7 and 54; StarlightEye's board, which is built and sold | the same: 118 round lands of 0.90 mm on a 1.5 mm grid, four square ones of 2.4 mm, and the same corner for A1, 2026-12-24 (Q-50). The body is 2.62 ±0.2 mm high, our stand-in 2.0 |
| `TestPoint_Pad_D1.0mm_NoSilk` | test pad on every board | KiCad's `TestPoint_Pad_D1.0mm` | KiCad's, without the ring on the silkscreen |
| `Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm` | TPS62824A: sensor-board U2; TPS62826A: thermal-adapter U1 | TI's drawing 4222645/E; Ultra Librarian's file for the TPS62824ADMQR | the same places and names. On pads 4 to 6 the file's copper is 0.05 mm larger all round, under the solder mask; what the solder sees is the same, 2026-12-22 |
| `Texas_DQN0004A_X2SON-4_1x1mm` | TPS7A2018 and TPS7A2033: sensor-board U3, U4 | the file for the TPS7A2018PDQNR | the same places and names, sizes within 0.10 mm, 2026-12-22 |
| `Texas_DRZ0012A_VSON-12-1EP_4x2.5mm_P0.4mm` | BQ28Z610-R1: battery-board U2 | TI's drawing 4218895/B (in SLUSE07B); Ultra Librarian's file | the same places and names. Copper and paste are TI's own example: pads 0.60 mm long (file: 0.71 mm) and a heat pad with four bars that the file leaves out, 2026-12-22 |
| `Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm` | TPS259571: battery-board U3 | the file for the TPS259571DSGR | the same places (0.04 mm) and names, sizes within 0.10 mm, 2026-12-22 |
| `Texas_RPW0010A_VQFN-HR-10_2x2mm` | TPS259472A: display-board U10 | TI's drawing 4225183/A, in its [data sheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) | drawn from it: TI's own example of the pads, the two long ones for input and output and the corner pads, each of two that overlap. Laid beside the drawing and compared, 2027-01-01 |
| `Texas_RUX0012A_VQFN-HR-12_2x2.5mm` | TPS2121: main-board | SnapMagic's file for the TPS2121RUXR | the same pads and names, 2026-12-22 |
| `Texas_SIS0011A_uSiP-11_3x2.8mm` | TPSM82903: main-board | SnapMagic's file for the TPSM82903SISR | the same pads and names, 2026-12-22 |
| `Thermistor_Leads_P2.0mm` | 103AT-2 on its own leads: battery-board TH1, TH2 | – | two plated 0.7 mm holes, soldered by hand; no part to compare |

**Copper under a connector's contacts.** Hirose's drawings of both DF40 connectors hatch a strip inside each pad where the
spring contact sweeps: "no pattern area other than the same circuit", from 1.19 mm to 0.75 mm off the middle line for the
DF40C and to 0.46 mm for the DF40HC(4.0). KiCad's footprints do not carry it. Ours do, as rule areas that keep a ground
fill out, and `check_contacts` in `hw/thermal-adapter/gen/layout.py` stops the script when a track or via of another net
lies there. It found five vias and the ground fill on the adapter.
