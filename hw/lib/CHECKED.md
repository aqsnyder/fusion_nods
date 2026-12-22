# What our own footprints were checked against

The footprints in this library are our own drawings. SnapMagic's licence allows its files inside a board design but
not as separate files on another website, and DigiKey's agreement allows its downloads for internal use only. So
this public repository keeps the comparison, not the files. The files themselves come from the part's page on DigiKey, tab
"EDA/CAD Models", format "KiCad (V6 and later)".

```bash
python3 hw/vendorcheck.py ~/Downloads/TPS2121RUXR.zip       # every board that carries the part
```

`hw/toolcheck.py` reads the table: a footprint that a board uses and that is not in it counts as open.

| Footprint | Part | Checked against | Result |
|---|---|---|---|
| `Texas_SIS0011A_uSiP-11_3x2.8mm` | TPSM82903SISR | SnapMagic, 2026-12-22 | The same pads. All 11 pin names agree |
| `Texas_RUX0012A_VQFN-HR-12_2x2.5mm` | TPS2121RUXR | SnapMagic, 2026-12-22 | The same pads. All 12 pin names agree |
| `Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm` | TPS62824ADMQR, TPS62826ADMQR | Ultra Librarian, 2026-12-22 | Same positions. On pads 4 to 6 TI's copper is 0.05 mm larger all round, under the solder mask; what the solder sees is the same. All 6 pin names agree |
| `LFBGA-484_18x18mm_Layout22x22_P0.8mm_ViaInPad` | TI180J484C4 | Efinix packaging guide 6.5, 2026-12-22 | KiCad's footprint with vias in the pads. Body, pitch and the 0.35 mm pads as in the guide. Ball names from Efinix's pin table 2.6 |
| `IPEX_CABLINE-CA-II_20682-030E-02` | 20682-030E-02 | I-PEX drawing 20682, sheet 5, 2026-12-22 | Every pad from the drawing: 30 contacts, 19 shell pads |
| `Flex_Tail_FH26-39_P0.3mm` | our own flex tail | Hirose FH26W drawing, flex dimensions | 39 contacts, 0.3 mm pitch |
| `MountingHole_1.7mm_M1.6_Pad` | M1.6 screw | no part, a hole and a ring | |
| `MountingHole_2.2mm_M2_Post4.4mm` | M2 screw on a 4.4 mm post | no part, a hole and a ring | |
| `MountingSlot_M3_3.2x5.2mm` | M3 screw | no part, a slot | |
| `TestPoint_Pad_D1.0mm_NoSilk` | test pad | no part, one pad | |
| `Thermistor_Leads_P2.0mm` | two wire leads | no part, two holes | |

Open, each with the reason:

- `Texas_DRZ0012A_VSON-12-1EP_4x2.5mm_P0.4mm` (BQ28Z610, board E): Ultra Librarian's lead pads are 0.1 mm longer, and its
  heat pad is 1.96 mm long where ours is 2.90 mm. To be compared with TI's drawing.
- `Texas_DQN0004A_X2SON-4_1x1mm` (TPS7A20), `Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm` (TPS259571),
  `Littelfuse_NANO2_451_453`, `Molex_Pico-EZmate_78171-0006`, `Hirose_DF40HC(4.0)-80DS-0.4V_Boson`,
  `Hirose_DF40C-80DS-0.4V_Boson`, `Samtec_QTE-020-01-x-D-A`: the files exist and are not downloaded yet.
- `BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_ViaInPad` (IS43LQ32256B, board A): KiCad's footprint, drawn from ISSI's data sheet of the
  A version, with vias in the pads; ball names from the JEDEC map. To be compared with the B version's own drawing.
- `OSLON_Black_3.75x3.75mm_PROVISIONAL` (SFH 4715B): the pads are an estimate (Q-70). SnapMagic has the SFH 4715AS.
- `Sony_LGA-122_20x16.8mm_P1.5mm` (IMX585): no published file. To be compared with Sony's package drawing (Q-50).
