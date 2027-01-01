# Battery plug bounces: circuit simulation

**✓ 1 analysis run; all 14 limits met**

Placeholder models: C60 (T520A107M006ATE045): capacitor cstore with 45 mohm; C61 (T520A107M006ATE045): capacitor cstore with 45 mohm; C62 (T520A107M006ATE045): capacitor cstore with 45 mohm; C63 (T520A107M006ATE045): capacitor cstore with 45 mohm; C64 (T520A107M006ATE045): capacitor cstore with 45 mohm; D1 (RB521CS30L,315): a diode with the data sheet's forward voltage; D2 (RB521CS30L,315): a diode with the data sheet's forward voltage; J1 (20682-030E-02): battery vb behind its plug, 50 uF, other loads of prest watts down to 2.8 V, the 5.3 V converter, its load switch and the cable, 0.2 ohm. The 5.3 V begin at v0 volts. The pod cable is in (c0 = 1) or out (0), and changes that at t5; J2 (FF0881SA1): three resistors. The real screen's current when it is dark or held in reset is not known; Q3 (SSM6L36FE,LM): ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances; Q4 (SSM6L36FE,LM): ngspice's own MOSFET model with the data sheet's threshold, resistance and capacitances; U1 (LM3880MF-1AB/NOPB): behavioural: three timers of 30 ms from the enable edge; U2 (TPS62A01ADRLR): behavioural: averaged, current source into the output, 1 A limit; U3 (TLV61046ADBVR): behavioural: averaged, current source into the output, 0.5 A limit, 86 % efficient; U4 (TLV76701DRVR): behavioural: pass element of 1 ohm at least, 1 A limit, reference vldo; U5 (SN74LVC1G11DCKR): behavioural: thresholds at half the supply; U6 (SN74LVC1G17DCKR): behavioural; U7 (LM27761DSGR): behavioural: averaged pump of 1.7 ohm, pass element of 0.8 ohm; its own discharge, 0.1 mA, is left out; U8 (TPS3808EG01DBVR): behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high; U9 (TPS3808EG01DBVR): behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high; U10 (TPS259472ARPWR): behavioural: on at 1.20 V at EN and off at 1.09, 45 us later. Lets the output rise no faster than 0.78 times the voltage of the capacitor at DVDT, which it fills with idvdt (2.21 uA, 0.81 to 3.82). Stops at twice the limit at once and comes down to the limit, ILM at 0.607 V, within 0.4 ms. Holds the output at vcl volts at most. Shuts within 1 us when the output is 29 mV over the input, in 20 us under that. Its thermal stop is left out. Tells its current at its PG pin, 1 V for 1 A. Results that depend on these parts are estimates until the maker's models replace them.

84 parts of `display-board.kicad_sch` simulated in ngspice 42, cut out by sheet (`/Cable and sequencing/`, `/Shutdown/`, `/Supplies/`). Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Order | lowest at `SCR_RESET` from 0.17 s to 0.5 s | 1.78 V | at least 1.6 | same | ✓ |
| Order | highest at `AVEE` from 0.13 s to 0.5001 s | -4.47 V | at most -4.4 | same | ✓ |
| Order | lowest at `AVDD` from 0.1 s to 0.5023 s | 5.86 V | at least 5.8 | same | ✓ |
| Order | lowest at `+1V8` from 0.1 s to 0.5041 s | 1.79 V | at least 1.74 | same | ✓ |
| Order | lowest at `+5V` from 0.001 s to 0.5041 s | 4.44 V | at least 2.7 | same | ✓ |
| Order | highest at `AVDD` | 5.89 V | at most 6.0 | same | ✓ |
| Order | lowest at `AVEE` | -4.47 V | at least -5.5 | same | ✓ |
| Order | highest at `SCR_RESET` from 0.5003 s to 0.765 s | 143 µV | at most 0.2 | same | ✓ |
| Order | lowest at `AVEE` from 0.5012 s to 0.683 s | -1.86 mV | at least -0.2 | same | ✓ |
| Order | highest at `AVDD` from 0.5045 s to 0.683 s | 10.6 mV | at most 0.2 | same | ✓ |
| Order | highest at `+1V8` from 0.6 s to 0.683 s | 1.88e-27 V | at most 0.1 | +0.5 % | ✓ |
| Order | highest at `AVEE` from 0.764 s | -4.47 V | at most -4.4 | same | ✓ |
| Order | lowest at `SCR_RESET` from 0.81 s | 1.78 V | at least 1.6 | same | ✓ |
| Order | highest at `U10.3` | 919 mV | at most 2.5 | same | ✓ |

1 result moved since the record of 2027-01-01 06:04 UTC (the schematic and the models changed since).

## Order

A transient run from 0 to 850 ms.

![Order: the waveform at each probe, with the window the measures look at](order.png)

*Order: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| lowest at `SCR_RESET` from 0.17 s to 0.5 s | 1.78 V | at least 1.6 | ✓ |
| highest at `AVEE` from 0.13 s to 0.5001 s | -4.47 V | at most -4.4 | ✓ |
| lowest at `AVDD` from 0.1 s to 0.5023 s | 5.86 V | at least 5.8 | ✓ |
| lowest at `+1V8` from 0.1 s to 0.5041 s | 1.79 V | at least 1.74 | ✓ |
| lowest at `+5V` from 0.001 s to 0.5041 s | 4.44 V | at least 2.7 | ✓ |
| highest at `AVDD` | 5.89 V | at most 6.0 | ✓ |
| lowest at `AVEE` | -4.47 V | at least -5.5 | ✓ |
| highest at `SCR_RESET` from 0.5003 s to 0.765 s | 143 µV | at most 0.2 | ✓ |
| lowest at `AVEE` from 0.5012 s to 0.683 s | -1.86 mV | at least -0.2 | ✓ |
| highest at `AVDD` from 0.5045 s to 0.683 s | 10.6 mV | at most 0.2 | ✓ |
| highest at `+1V8` from 0.6 s to 0.683 s | 1.88e-27 V | at most 0.1 | ✓ |
| highest at `AVEE` from 0.764 s | -4.47 V | at most -4.4 | ✓ |
| lowest at `SCR_RESET` from 0.81 s | 1.78 V | at least 1.6 | ✓ |
| highest at `U10.3` | 919 mV | at most 2.5 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 84 |
| Left out | U11 (no model) |
| Sheets | `/Cable and sequencing/`, `/Shutdown/`, `/Supplies/` |
| Nets held by sources | none |
| Nets shared with parts outside, left open | `+1V8`, `/Screen/ELVDD`, `/Screen/IM0`, `/Screen/MVDD`, `/Screen/OTP_VDD2`, `/Screen/OVDD`, `/Screen/SCR_GPIO`, `/Screen/VCOM`, `/Screen/VDD`, `/Screen/VGMP`, `/Screen/VGSP`, `/Screen/VREF1`, `/Screen/VREF2`, `/Screen/VREF3`, `POD_SCL`, `POD_SDA`, `SCR_SCL`, `SCR_SDA` |
| Values changed | R4 = 101k, R5 = 47.5k, C3 = 595n, C1 = 0.65u, C10 = 6.5u, C20 = 6.5u, C22 = 6.5u |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C1 | 1u | GRM155Z71A105KE01D | built in | simulated |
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
| C60 | 100u | T520A107M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C61 | 100u | T520A107M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C62 | 100u | T520A107M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C63 | 100u | T520A107M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C64 | 100u | T520A107M006ATE045 | `STORE` from `inline`; PLACEHOLDER: capacitor cstore with 45 mohm | simulated |
| C65 | 10n C0G | GRM1555C1E103JE01D | built in | simulated |
| C66 | 100n | GRM155R71C104KA88D | built in | simulated |
| C67 | 100n | GRM155R71C104KA88D | built in | simulated |
| D1 | RB521CS30L | RB521CS30L,315 | `RB521` from `inline`; PLACEHOLDER: a diode with the data sheet's forward voltage | simulated |
| D2 | RB521CS30L | RB521CS30L,315 | `RB521` from `inline`; PLACEHOLDER: a diode with the data sheet's forward voltage | simulated |
| J1 | TO BOARD A | 20682-030E-02 | `BOARDA` from `inline` (PSpice); PLACEHOLDER: battery vb behind its plug, 50 uF, other loads of prest watts down to 2.8 V, the 5.3 V converter, its load switch and the cable, 0.2 ohm. The 5.3 V begin at v0 volts. The pod cable is in (c0 = 1) or out (0), and changes that at t5 | simulated |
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
| R33 | 121k | ERJ-2RKF1213X | built in | simulated |
| R34 | 47k | ERJ-2RKF4702X | built in | simulated |
| R35 | 3k32 | ERJ-2RKF3321X | built in | simulated |
| U1 | LM3880-1AB | LM3880MF-1AB/NOPB | `SEQ3880` from `inline` (PSpice); PLACEHOLDER: behavioural: three timers of 30 ms from the enable edge | simulated |
| U2 | TPS62A01A | TPS62A01ADRLR | `BUCKAVG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged, current source into the output, 1 A limit | simulated |
| U3 | TLV61046A | TLV61046ADBVR | `BOOSTAVG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged, current source into the output, 0.5 A limit, 86 % efficient | simulated |
| U4 | TLV76701 | TLV76701DRVR | `LDOPOS` from `inline` (PSpice); PLACEHOLDER: behavioural: pass element of 1 ohm at least, 1 A limit, reference vldo | simulated |
| U5 | 74LVC1G11 | SN74LVC1G11DCKR | `AND3` from `inline` (PSpice); PLACEHOLDER: behavioural: thresholds at half the supply | simulated |
| U6 | 74LVC1G17 | SN74LVC1G17DCKR | `SCHMITT` from `inline` (PSpice); PLACEHOLDER: behavioural | simulated |
| U7 | LM27761 | LM27761DSGR | `INVREG` from `inline` (PSpice); PLACEHOLDER: behavioural: averaged pump of 1.7 ohm, pass element of 0.8 ohm; its own discharge, 0.1 mA, is left out | simulated |
| U8 | TPS3808EG01 | TPS3808EG01DBVR | `SUP3808` from `inline` (PSpice); PLACEHOLDER: behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high | simulated |
| U9 | TPS3808EG01 | TPS3808EG01DBVR | `SUP3808` from `inline` (PSpice); PLACEHOLDER: behavioural: one comparator with 1 % hysteresis and one timer. MR is taken as high | simulated |
| U10 | TPS259472A | TPS259472ARPWR | `EFUSE` from `inline` (PSpice); PLACEHOLDER: behavioural: on at 1.20 V at EN and off at 1.09, 45 us later. Lets the output rise no faster than 0.78 times the voltage of the capacitor at DVDT, which it fills with idvdt (2.21 uA, 0.81 to 3.82). Stops at twice the limit at once and comes down to the limit, ILM at 0.607 V, within 0.4 ms. Holds the output at vcl volts at most. Shuts within 1 us when the output is 29 mV over the input, in 20 us under that. Its thermal stop is left out. Tells its current at its PG pin, 1 V for 1 A | simulated |
| U11 | SHT40 | SHT40-AD1B-R2 | none | no model |

## Where this came from

|  |  |
|---|---|
| Schematic | `display-board.kicad_sch` and 7 sheet files |
| Schematic checksum (SHA-256, all sheets) | `fec694764f38ced1…` |
| Schematic commit | `ac9c3ed235c5`, plus uncommitted changes |
| Sidecar | `display-board.spice.toml` |
| Models checksum | `90494540e86abb88…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2027-01-01 06:09 UTC |
| Command | `kicad-spice run display-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).
