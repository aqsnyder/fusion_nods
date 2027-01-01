# The screens' stores: circuit simulation

**✓ 1 analysis run; all 8 limits met**

Placeholder models: FB1 (BLM18KG260TN1D): the bead as 0.04 uH beside 26 ohm, with 7 mohm in series, from Murata's table; U6 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U7 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U8 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U9 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U10 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U11 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U12 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U14 (TPS22919DCKR): load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low; U15 (TPS22919DCKR): load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low; U16 (TPS22919DCKR): load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low. Results that depend on these parts are estimates until the maker's models replace them.

155 parts of `main-board.kicad_sch` simulated in ngspice 42, cut out by sheet (`/Converters/`, `/Switched rails/`, `/FPGA and memory supplies/`). Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Start | highest at `U15.4` | 822 mV | at most 1.0 | same | ✓ |
| Start | highest at `U16.4` | 822 mV | at most 1.0 | same | ✓ |
| Start | highest at `U15.4` from 0.0215 s | 156 mV | at most 0.2 | same | ✓ |
| Start | lowest at `+5V3` from 0.029 s | 5.32 V | at least 5.1 | same | ✓ |
| Start | lowest at `VPOD_L` from 0.029 s | 5.32 V | at least 5.1 | same | ✓ |
| Start | lowest at `VPOD_R` from 0.029 s | 5.32 V | at least 5.1 | same | ✓ |
| Start | highest at `+5V3` | 5.32 V | at most 5.5 | same | ✓ |
| Start | lowest at `+3V3` from 0.0055 s | 3.4 V | at least 3.36 | same | ✓ |

Nothing has moved since the record of 2027-01-01 00:28 UTC (the schematic changed since).

## Start

A transient run from 0 to 45 ms.

![Start: the waveform at each probe, with the window the measures look at](start.png)

*Start: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `U15.4` | 822 mV | at most 1.0 | ✓ |
| highest at `U16.4` | 822 mV | at most 1.0 | ✓ |
| highest at `U15.4` from 0.0215 s | 156 mV | at most 0.2 | ✓ |
| lowest at `+5V3` from 0.029 s | 5.32 V | at least 5.1 | ✓ |
| lowest at `VPOD_L` from 0.029 s | 5.32 V | at least 5.1 | ✓ |
| lowest at `VPOD_R` from 0.029 s | 5.32 V | at least 5.1 | ✓ |
| highest at `+5V3` | 5.32 V | at most 5.5 | ✓ |
| lowest at `+3V3` from 0.0055 s | 3.4 V | at least 3.36 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 155 |
| Left out | none |
| Sheets | `/Converters/`, `/Switched rails/`, `/FPGA and memory supplies/` |
| Nets held by sources | `VIN_SYS` = PULSE(0 7.2 0 200u 200u 1 2), `PWR_EN` = PULSE(0 3.3 6m 1u 1u 1 2), `POD_L_PWR` = 3.3, `POD_R_PWR` = 3.3 |
| Nets shared with parts outside, left open | `+0V85`, `+0V85_PLL`, `+0V95`, `+0V95_A`, `+1V1`, `+1V8`, `+1V8_MIPI`, `+3V3`, `+3V3_CORE`, `+3V3_FPGA`, `+3V8`, `3V3_CORE_SW`, `CORE_CT`, `CORE_EN`, `SYS_PG`, `VPOD_L`, `VPOD_R` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C8 | 220p | GRM1555C1H221JA01D | built in | simulated |
| C9 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C10 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C11 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C12 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C13 | 100n | GRM155R71C104KA88D | built in | simulated |
| C15 | 10u | GRM188C81C106MA73D | built in | simulated |
| C16 | 10u | GRM188C81C106MA73D | built in | simulated |
| C20 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C21 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C22 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C23 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C30 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C31 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C32 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C33 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C40 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C41 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C42 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C43 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C50 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C51 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C52 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C53 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C60 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C61 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C62 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C63 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C70 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C71 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C72 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C73 | 47n | C0402C473K3RACTU | built in | simulated |
| C80 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C81 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C82 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C83 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| C87 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C88 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C89 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C100 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C101 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C102 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C103 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C104 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C105 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C106 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C107 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C108 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C109 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C110 | 10u | GRM188C81C106MA73D | built in | simulated |
| C111 | 10u | GRM188C81C106MA73D | built in | simulated |
| C112 | 10u | GRM188C81C106MA73D | built in | simulated |
| C113 | 10u | GRM188C81C106MA73D | built in | simulated |
| C114 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C115 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C116 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C117 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C118 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C119 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C120 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C121 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C122 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C123 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C124 | 22u 6V3 | CL10X226MQ8QRWC | built in | simulated |
| C125 | 22u 6V3 | CL10X226MQ8QRWC | built in | simulated |
| C126 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C127 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C128 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C129 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C130 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C131 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C132 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C133 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C134 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C135 | 10u | GRM188C81C106MA73D | built in | simulated |
| C136 | 10u | GRM188C81C106MA73D | built in | simulated |
| C137 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C138 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C139 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C140 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C141 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C142 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C143 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C144 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C145 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C146 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C147 | 10u | GRM188C81C106MA73D | built in | simulated |
| C148 | 10u | GRM188C81C106MA73D | built in | simulated |
| C149 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C150 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C151 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C152 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C153 | 22u 6V3 | CL10X226MQ8QRWC | built in | simulated |
| C154 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C155 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C156 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C157 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C158 | 22u 6V3 | CL10X226MQ8QRWC | built in | simulated |
| C159 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C160 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C161 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C162 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C163 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C164 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C165 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C166 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C167 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C168 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C169 | 10u | GRM188C81C106MA73D | built in | simulated |
| C170 | 10u | GRM188C81C106MA73D | built in | simulated |
| C171 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C172 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C173 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C174 | 1u 0201 | GRM033C81A105ME05D | built in | simulated |
| C175 | 10u | GRM188C81C106MA73D | built in | simulated |
| FB1 | 26R 6A | BLM18KG260TN1D | `BEAD` from `inline`; PLACEHOLDER: the bead as 0.04 uH beside 26 ohm, with 7 mohm in series, from Murata's table | simulated |
| FB2 | 10R 1A | BLM15PG100SN1D | resistor (ohm 0.025) | simulated |
| FB3 | 10R 1A | BLM15PG100SN1D | resistor (ohm 0.025) | simulated |
| FB4 | 10R 1A | BLM15PG100SN1D | resistor (ohm 0.025) | simulated |
| R12 | 100k | ERJ-2RKF1003X | built in | simulated |
| R13 | 100k | ERJ-2RKF1003X | built in | simulated |
| R14 | 100k | ERJ-2RKF1003X | built in | simulated |
| R15 | 10k | ERJ-2RKF1002X | built in | simulated |
| R16 | 100k | ERJ-2RKF1003X | built in | simulated |
| R17 | 100k | ERJ-2RKF1003X | built in | simulated |
| R18 | 100k | ERJ-2RKF1003X | built in | simulated |
| R20 | 0R | ERJ-2GE0R00X | built in | simulated |
| R21 | 10k7 0.1% | ERA-2AEB1072X | built in | simulated |
| R22 | 49k9 0.1% | RG1005P-4992-B-T5 | built in | simulated |
| R30 | 0R | ERJ-2GE0R00X | built in | simulated |
| R31 | 100k | ERJ-2RKF1003X | built in | simulated |
| R32 | 60k4 | ERJ-2RKF6042X | built in | simulated |
| R40 | 0R | ERJ-2GE0R00X | built in | simulated |
| R41 | 100k | ERJ-2RKF1003X | built in | simulated |
| R42 | 43k2 | ERJ-2RKF4322X | built in | simulated |
| R50 | 26k1 | ERJ-2RKF2612X | built in | simulated |
| R51 | 21k | ERJ-2RKF2102X | built in | simulated |
| R60 | 0R | ERJ-2GE0R00X | built in | simulated |
| R61 | 100k | ERJ-2RKF1003X | built in | simulated |
| R62 | 86k6 | ERJ-2RKF8662X | built in | simulated |
| R70 | 0R | ERJ-2GE0R00X | built in | simulated |
| R71 | 10k | ERJ-2RKF1002X | built in | simulated |
| R72 | 78k7 | ERJ-2RKF7872X | built in | simulated |
| R80 | 26k1 | ERJ-2RKF2612X | built in | simulated |
| R81 | 61k9 | ERJ-2RKF6192X | built in | simulated |
| U6 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U7 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U8 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U9 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U10 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U11 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U12 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U14 | TPS22919 | TPS22919DCKR | `TPS22919` from `inline`; PLACEHOLDER: load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low | simulated |
| U15 | TPS22919 | TPS22919DCKR | `TPS22919` from `inline`; PLACEHOLDER: load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low | simulated |
| U16 | TPS22919 | TPS22919DCKR | `TPS22919` from `inline`; PLACEHOLDER: load switch from its data sheet: tells its current at pin 4, which the board leaves open, 1 V for 1 A. ON 0.7 V, works from 1.6 V on, 0.65 ms delay, a rise of 1.8 V/ms at 1.8 V, 2.6 at 3.6 V and 3.2 at 5 V, 90 mohm, 24 ohm discharge, 530k at ON while low | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `main-board.kicad_sch` and 14 sheet files |
| Schematic checksum (SHA-256, all sheets) | `1427c11e442a9abe…` |
| Schematic commit | `be943231b4fa`, plus uncommitted changes |
| Sidecar | `main-board.spice.toml` |
| Models checksum | `ddbfcf15e0a8a0cc…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2027-01-01 01:27 UTC |
| Command | `kicad-spice run main-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.
