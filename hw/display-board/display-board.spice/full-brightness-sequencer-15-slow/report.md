# Full brightness, sequencer 15 % slow: circuit simulation

**✓ 1 analysis run; all 12 limits met**

Placeholder models: C60 (T520B227M006ATE045): capacitor cstore with 45 mohm; C61 (T520B227M006ATE045): capacitor cstore with 45 mohm; D1 (RB521CS30L,315): a diode with the data sheet's forward voltage; D2 (RB521CS30L,315): a diode with the data sheet's forward voltage; J2 (FF0881SA1): three resistors. The real screen's current when it is dark or held in reset is not known; Q3 (SSM6L36FE,LM): ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances; Q4 (SSM6L36FE,LM): ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances; U1 (LM3880MF-1AB/NOPB): behavioural: three timers of 30 ms from the enable edge; U2 (TPS62A01ADRLR): behavioural: averaged, current source into the output, 1 A limit; U3 (TLV61046ADBVR): behavioural: averaged, current source into the output, 0.5 A limit, 86 % efficient; U4 (TLV76701DRVR): behavioural: pass element of 1 ohm at least, 1 A limit, reference vldo; U5 (SN74LVC1G11DCKR): behavioural: thresholds at half the supply; U6 (SN74LVC1G17DCKR): behavioural; U7 (LM27761DSGR): behavioural: averaged pump of 1.7 ohm, pass element of 0.8 ohm; its own discharge, 0.1 mA, is left out; U8 (TPS3808EG01DBVR): behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high; U9 (TPS3808EG01DBVR): behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high; U10 (NID5100GWH): behavioural: ron ohm, and at a low voltage 0.31 V/A for each volt over 0.6 (from the maker's curves), closed 0.2 ms after 1.2 V come in, lets go 5 us after the voltage across it falls under 31 mV; body diode. Tells its current at pin 5, 1 V for 1 A. Results that depend on these parts are estimates until the maker's models replace them.

74 parts of `display-board.kicad_sch` simulated in ngspice 42, cut out by sheet (`/Cable and sequencing/`, `/Shutdown/`, `/Supplies/`). Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Order | highest at `+1V8` from start s to 0.0435 s | 1.78e-27 V | at most 0.1 | same | ✓ |
| Order | lowest at `+1V8` from 0.077 s to 0.3525 s | 1.79 V | at least 1.74 | same | ✓ |
| Order | highest at `AVDD` from start s to 0.078 s | 87.8 fV | at most 0.1 | +0.3 % | ✓ |
| Order | lowest at `AVDD` from 0.1115 s to 0.318 s | 5.86 V | at least 5.8 | same | ✓ |
| Order | highest at `AVDD` | 5.86 V | at most 6.0 | same | ✓ |
| Order | lowest at `AVEE` from start s to 0.1125 s | 215 nV | at least -0.1 | same | ✓ |
| Order | highest at `AVEE` from 0.1165 s to 0.2835 s | -4.27 V | at most -4.0 | same | ✓ |
| Order | lowest at `AVEE` | -4.27 V | at least -5.5 | same | ✓ |
| Order | lowest at `AVEE` from 0.318 s | 214 nV | at least -0.5 | same | ✓ |
| Order | highest at `SCR_RESET` from start s to 0.1175 s | 2.47e-16 V | at most 0.2 | same | ✓ |
| Order | lowest at `SCR_RESET` from 0.159 s to 0.2499 s | 1.78 V | at least 1.6 | same | ✓ |
| Order | highest at `SCR_RESET` from 0.251 s | 1.25 µV | at most 0.2 | -12.1 % | ✓ |

2 results moved since the record of 2026-12-25 09:30 UTC (the schematic and the sidecar and the models changed since).

## Order

A transient run from 0 to 450 ms.

![Order: the waveform at each probe, with the window the measures look at](order.png)

*Order: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `+1V8` from start s to 0.0435 s | 1.78e-27 V | at most 0.1 | ✓ |
| lowest at `+1V8` from 0.077 s to 0.3525 s | 1.79 V | at least 1.74 | ✓ |
| highest at `AVDD` from start s to 0.078 s | 87.8 fV | at most 0.1 | ✓ |
| lowest at `AVDD` from 0.1115 s to 0.318 s | 5.86 V | at least 5.8 | ✓ |
| highest at `AVDD` | 5.86 V | at most 6.0 | ✓ |
| lowest at `AVEE` from start s to 0.1125 s | 215 nV | at least -0.1 | ✓ |
| highest at `AVEE` from 0.1165 s to 0.2835 s | -4.27 V | at most -4.0 | ✓ |
| lowest at `AVEE` | -4.27 V | at least -5.5 | ✓ |
| lowest at `AVEE` from 0.318 s | 214 nV | at least -0.5 | ✓ |
| highest at `SCR_RESET` from start s to 0.1175 s | 2.47e-16 V | at most 0.2 | ✓ |
| lowest at `SCR_RESET` from 0.159 s to 0.2499 s | 1.78 V | at least 1.6 | ✓ |
| highest at `SCR_RESET` from 0.251 s | 1.25 µV | at most 0.2 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 74 |
| Left out | none |
| Sheets | `/Cable and sequencing/`, `/Shutdown/`, `/Supplies/` |
| Nets held by sources | `+5V_IN` = 4.75, `POD_EN` = PULSE(0 1.8 10m 10u 10u 240m 2), `POD_RESET` = 1.8 |
| Nets shared with parts outside, left open | `+1V8`, `/Screen/ELVDD`, `/Screen/IM0`, `/Screen/MVDD`, `/Screen/OTP_VDD2`, `/Screen/OVDD`, `/Screen/SCR_GPIO`, `/Screen/VCOM`, `/Screen/VDD`, `/Screen/VGMP`, `/Screen/VGSP`, `/Screen/VREF1`, `/Screen/VREF2`, `/Screen/VREF3`, `DSI_A_CLK_N`, `DSI_A_CLK_P`, `DSI_A_D0_N`, `DSI_A_D0_P`, `DSI_A_D1_N`, `DSI_A_D1_P`, `DSI_A_D2_N`, `DSI_A_D2_P`, `DSI_A_D3_N`, `DSI_A_D3_P`, `DSI_B_CLK_N`, `DSI_B_CLK_P`, `DSI_B_D0_N`, `DSI_B_D0_P`, `DSI_B_D1_N`, `DSI_B_D1_P`, `DSI_B_D2_N`, `DSI_B_D2_P`, `DSI_B_D3_N`, `DSI_B_D3_P`, `SCR_SCL`, `SCR_SDA` |
| Values changed | R4 = 101k, R5 = 47.5k, C3 = 595n |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C1 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C2 | 100n | GRM155R71C104KA88D | built in | simulated |
| C3 | 470n | GRM155R71C474KE01D | built in | simulated |
| C4 | 100n | GRM155R71C104KA88D | built in | simulated |
| C5 | 100n | GRM155R71C104KA88D | built in | simulated |
| C6 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C7 | 100n | GRM155R71C104KA88D | built in | simulated |
| C8 | 100n | GRM155R71C104KA88D | built in | simulated |
| C9 | 10n C0G | GRM1555C1E103JE01D | built in | simulated |
| C10 | 10u | GRM188C81C106MA73D | built in | simulated |
| C11 | 10u | GRM188C81C106MA73D | built in | simulated |
| C12 | 10u | GRM188C81C106MA73D | built in | simulated |
| C13 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C14 | 10u | GRM188C81C106MA73D | built in | simulated |
| C20 | 10u | GRM188C81C106MA73D | built in | simulated |
| C21 | 10u | GRM188C81C106MA73D | built in | simulated |
| C22 | 10u | GRM188C81C106MA73D | built in | simulated |
| C23 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C24 | 10u | GRM188C81C106MA73D | built in | simulated |
| C25 | 10u | GRM188C81C106MA73D | built in | simulated |
| C40 | 2u2 | GRM155C81C225KE11D | built in | simulated |
| C41 | 2u2 | GRM155C81C225KE11D | built in | simulated |
| C42 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C43 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C44 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C45 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C60 | 220u | T520B227M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C61 | 220u | T520B227M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| D1 | RB521CS30L | RB521CS30L,315 | `RB521` from `inline`; PLACEHOLDER: a diode with the data sheet's forward voltage | simulated |
| D2 | RB521CS30L | RB521CS30L,315 | `RB521` from `inline`; PLACEHOLDER: a diode with the data sheet's forward voltage | simulated |
| J2 | SCREEN | FF0881SA1 | `SCREENLOAD` from `inline` (PSpice); PLACEHOLDER: three resistors. The real screen's current when it is dark or held in reset is not known | simulated |
| L1 | 1u | DFE201610E-1R0M=P2 | built in | simulated |
| L2 | 4u7 | DFE252012F-4R7M=P2 | built in | simulated |
| Q3 | SSM6L36FE | SSM6L36FE,LM | `NPPAIR` from `inline`; PLACEHOLDER: ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances | simulated |
| Q4 | SSM6L36FE | SSM6L36FE,LM | `NPPAIR` from `inline`; PLACEHOLDER: ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances | simulated |
| R1 | 12k | ERJ-2RKF1202X | built in | simulated |
| R2 | 100k | ERJ-2RKF1003X | built in | simulated |
| R3 | 100k | ERJ-2RKF1003X | built in | simulated |
| R4 | 100k | ERJ-2RKF1003X | built in | simulated |
| R5 | 47k | ERJ-2RKF4702X | built in | simulated |
| R6 | 100k | ERJ-2RKF1003X | built in | simulated |
| R7 | 100k | ERJ-2RKF1003X | built in | simulated |
| R8 | 4k7 | ERJ-2RKF4701X | built in | simulated |
| R9 | 4k7 | ERJ-2RKF4701X | built in | simulated |
| R10 | 200k | ERJ-2RKF2003X | built in | simulated |
| R11 | 100k | ERJ-2RKF1003X | built in | simulated |
| R12 | 97k6 | ERJ-2RKF9762X | built in | simulated |
| R13 | 10k | ERJ-2RKF1002X | built in | simulated |
| R14 | 100k | ERJ-2RKF1003X | built in | simulated |
| R15 | 100k | ERJ-2RKF1003X | built in | simulated |
| R16 | 2k2 | ERJ-2RKF2201X | built in | simulated |
| R17 | 47k | ERJ-2RKF4702X | built in | simulated |
| R18 | 47k | ERJ-2RKF4702X | built in | simulated |
| R19 | 100k | ERJ-2RKF1003X | built in | simulated |
| R20 | 68k1 0.1% | ERA-2AEB6812X | built in | simulated |
| R21 | 10k7 0.1% | ERA-2AEB1072X | built in | simulated |
| R22 | 73k2 | ERJ-2RKF7322X | built in | simulated |
| R23 | 10k | ERJ-2RKF1002X | built in | simulated |
| R24 | 324k | ERJ-2RKF3243X | built in | simulated |
| R25 | 121k | ERJ-2RKF1213X | built in | simulated |
| R26 | 2k2 | ERJ-2RKF2201X | built in | simulated |
| R27 | 22R | ERJ-2RKF22R0X | built in | simulated |
| R28 | 22R | ERJ-2RKF22R0X | built in | simulated |
| R29 | 100k | ERJ-2RKF1003X | built in | simulated |
| U1 | LM3880-1AB | LM3880MF-1AB/NOPB | `SEQ3880` from `inline` (PSpice); PLACEHOLDER: behavioural: three timers of 30 ms from the enable edge | simulated |
| U2 | TPS62A01A | TPS62A01ADRLR | `BUCKAVG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged, current source into the output, 1 A limit | simulated |
| U3 | TLV61046A | TLV61046ADBVR | `BOOSTAVG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged, current source into the output, 0.5 A limit, 86 % efficient | simulated |
| U4 | TLV76701 | TLV76701DRVR | `LDOPOS` from `inline` (PSpice); PLACEHOLDER: behavioural: pass element of 1 ohm at least, 1 A limit, reference vldo | simulated |
| U5 | 74LVC1G11 | SN74LVC1G11DCKR | `AND3` from `inline` (PSpice); PLACEHOLDER: behavioural: thresholds at half the supply | simulated |
| U6 | 74LVC1G17 | SN74LVC1G17DCKR | `SCHMITT` from `inline` (PSpice); PLACEHOLDER: behavioural | simulated |
| U7 | LM27761 | LM27761DSGR | `INVREG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged pump of 1.7 ohm, pass element of 0.8 ohm; its own discharge, 0.1 mA, is left out | simulated |
| U8 | TPS3808EG01 | TPS3808EG01DBVR | `SUP3808` from `inline` (PSpice); PLACEHOLDER: behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high | simulated |
| U9 | TPS3808EG01 | TPS3808EG01DBVR | `SUP3808` from `inline` (PSpice); PLACEHOLDER: behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high | simulated |
| U10 | NID5100 | NID5100GWH | `IDEALDIODE` from `inline` (PSpice); PLACEHOLDER: behavioural: ron ohm, and at a low voltage 0.31 V/A for each volt over 0.6 (from the maker's curves), closed 0.2 ms after 1.2 V come in, lets go 5 us after the voltage across it falls under 31 mV; body diode. Tells its current at pin 5, 1 V for 1 A | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `display-board.kicad_sch` and 7 sheet files |
| Schematic checksum (SHA-256, all sheets) | `722711b2c1780725…` |
| Schematic commit | `7cffd119a685` |
| Sidecar | `display-board.spice.toml` |
| Models checksum | `92e617d0d651d670…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 09:56 UTC |
| Command | `kicad-spice run --circuit '15 % slow' display-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).
