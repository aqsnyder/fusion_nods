# Fusion NODs

A home-built, head-mounted goggle that overlays long-wave thermal imagery on digital low-light imagery, made
from parts an individual in the US can buy. The final unit is binocular: one thermal core fused into both eyes
(the same arrangement as the ENVG-B), with under 10 ms from glass to glass on both channels.

<p align="center">
<a href="https://aqsnyder.github.io/fusion_nods/inside.html"><img src="docs/assets/video/apart.webp" width="85%" alt="The goggle comes apart, turns once and goes back together"></a>
<br><sub>Model v0.15.6, 2 January 2027, with the real circuit boards in it. A click leads to the films.</sub>
</p>

<p align="center">
<img src="docs/assets/img/exploded/wearing.png" width="38%" alt="The goggle on a helmet, in front of the wearer's eyes">
<img src="docs/assets/img/exploded/aiming.png" width="60%" alt="The goggle on a helmet behind a rifle with a red dot sight">
<br><sub>The cameras look along the eyes' own line, so that a rifle's red dot works through them. The head is the NIOSH medium headform by
tprestero, <a href="https://3d.nih.gov/entries/3DPX-015142">NIH 3D</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</sub>
</p>

**Status (2027-01-01):** the layout is chosen, modelled as real parts in Onshape and fitted to a helmet, the eyepieces are ray traced,
and all ten boards are drawn and routed in KiCad, those of the goggle fitted to the model. The programs of the
[FPGA](https://aqsnyder.github.io/fusion_nods/picture-path.html) and the [microcontroller](https://aqsnyder.github.io/fusion_nods/firmware.html) are written and run in
simulation, and the data sheet of every chip was read to its end and held against boards and programs. Water, cold, heat, sun, sand, fog, ice, falls, vibration, sparks and a radio's waves are
[calculated](https://aqsnyder.github.io/fusion_nods/toughness.html), and so is
[aiming through a rifle's red dot](https://aqsnyder.github.io/fusion_nods/aiming.html). Nothing is built or measured yet. First comes a camera with two kinds of lenses,
for [an evening outside](https://aqsnyder.github.io/fusion_nods/evening.html).

**The whole project in one PDF:** [fusion-nods.pdf](https://github.com/aqsnyder/fusion_nods/releases/download/master-document/fusion-nods.pdf),
for anyone, no account needed. It is rebuilt from this repository after every change ([how](master-doc/README.md)).
**In the browser:** [the documentation](https://aqsnyder.github.io/fusion_nods/) and
[the goggle in 3D](https://aqsnyder.github.io/fusion_nods/viewer/index.html), to turn, take apart, cut open and flip up on its helmet.

[![The goggle taken apart](docs/assets/img/exploded/goggle.png)](https://aqsnyder.github.io/fusion_nods/inside.html)

> **Export control.** A 30/60 Hz thermal core, and any goggle built around one, is controlled under the US
> Export Administration Regulations (ECCN 6A003.b.4). It is legal to buy, build and use in the US. It must not
> be shipped, carried or sold outside the US without a BIS licence. See [docs/export-control.md](docs/export-control.md).
> This is a personal-use project and nothing here is legal advice.

## The system in one table

| | Final binocular unit | Monocular bench prototype (first) |
|---|---|---|
| Thermal | 1 x Teledyne FLIR Boson+ 640, 9.2 mm (50 degree) lens, 60 Hz, shared by both eyes | Used FLIR Boson 320, 60 Hz, on the same connector |
| Low light | 2 x Sony IMX585 mono (STARVIS 2) behind 8.45 mm f/1.0 lenses, level with the eyes | 1 x IMX585 mono module, that lens and a [shorter one](https://aqsnyder.github.io/fusion_nods/low-light.html#the-lens) |
| Display | 2 x SeeYA 1.03" micro-OLED, 2560x2560 | 1 (plus a spare) |
| Eyepiece | Pancake lens: custom, 72 degrees and 20 mm eye relief, or ready made, 90 degrees and 12 mm | Ready made, on its screen |
| Processing | 1 x Efinix Titanium Ti180 FPGA with LPDDR4 on a custom main board, plus a small MCU and IMU | Ti180 J484 development kit |
| Power | Rear 2S Li-ion pack, about 6.2-8.7 W, 7.3-10.5 h on four 21700 cells | Bench supply or the same pack, 3.9-5.8 W |
| Field of view | 72 x 45 degrees at 1.00x, or 72 x 50 with the shorter lens; thermal in the middle 50 x 40 | Same low light; the Boson 320 covers 34 x 28 degrees with [the lens that it should have](https://aqsnyder.github.io/fusion_nods/thermal.html#which-lens-the-stand-in-should-have) |
| Latency (design) | Under 5 ms low light, 8-10 ms thermal; the FPGA adds [at most 0.6 ms](https://aqsnyder.github.io/fusion_nods/picture-path.html) of it in simulation | Low light the same; thermal 27-31 ms (older core) |
| Head-unit mass | 438 g as modelled, about 441 g with glue and solder | Bench rig |
| Toughness (design) | 20 m of water for 2 hours, -40 to 49 °C, 75 g at the mount: [what holds and what falls short](https://aqsnyder.github.io/fusion_nods/toughness.html) | Bench rig |
| Parts cost | About $17-21k for the whole programme with ready-made lenses; a custom pair adds an estimated $10-18k | About $3.8-5.3k of that |

Every number above is a design estimate from the study until the [roadmap](docs/roadmap.md) replaces it with a
measurement.

```mermaid
flowchart LR
  subgraph head[Head unit]
    BOSON[Boson+ 640<br/>LWIR core] -- "16-bit parallel CMOS, UART, sync" --> C[C: thermal flex]
    C --> A
    LL1[B: IMX585 mono<br/>left] -- "MIPI CSI-2, 4 lane" --> A
    LL2[B: IMX585 mono<br/>right] -- "MIPI CSI-2, 4 lane" --> A
    A[A: main board<br/>Ti180 FPGA + LPDDR4<br/>MCU, IMU] -- "MIPI DSI, 2 x 4 lane" --> D1[D: display<br/>1.03 inch OLED left]
    A -- "MIPI DSI, 2 x 4 lane" --> D2[D: display<br/>1.03 inch OLED right]
    F[F: UI<br/>buttons, IR illuminator] <--> A
  end
  E[E: battery pack<br/>2S Li-ion, rear of helmet] -- "6.0-8.4 V cable" --> A
```

## Where things are

| Path | What it holds | State |
|---|---|---|
| [`docs/`](docs/) | The documentation site: study, requirements, decisions, open questions, roadmap, one page per subsystem, and the 3D viewer in `docs/viewer/` | Active |
| [`master-doc/`](master-doc/) | The master document: one PDF about everything, built from the other folders | Rebuilt after every change |
| [`bom/`](bom/) | Parts and cost tracking, one row per bought item, with a script that totals it | Estimate from the study |
| [`hw/`](hw/) | KiCad 10 projects, one folder per board (A main, B low-light sensor, C thermal adapter, D display, E battery, F UI, flexes, light boards, and an adapter from the development kit to the screen) and the shared part library | All drawn and laid out as revision 0.1. Nothing built |
| [`gateware/`](gateware/) | Efinix Ti180 FPGA design: every pixel from sensor to panel | Picture path for both eyes, with noise reduction and signs, written and simulated at full size; it fits the chip by our count. The Efinity project is missing |
| [`firmware/`](firmware/) | The microcontroller's program: buttons, cameras, screens, thermal core, exposure, motion sensor, battery, and updates of both chips without opening the goggle | Written, and run in simulation down to the finished program on a simulated chip |
| [`calibration/`](calibration/) | Measures a finished goggle by photographs through its eyepieces, so that both eyes and the heat line up | Written, and tried on goggles that exist only in the computer |
| [`mechanical/`](mechanical/) | The scripts that build the Onshape model, the eyepiece ray trace, and the board interface files | Head unit and battery pack modelled as real parts, v0.15, on their helmet, with drawings for the metal ones and the eyepiece's lens; strength, heat and aiming calculated on them |
| [`order/`](order/) | Parts and bare boards for one goggle, added up from every board's schematic | Nothing ordered |

## Documentation

| Doc | |
|---|---|
| [Overview](docs/index.md) | The project on one page |
| [Architecture study](docs/01-architecture-study.md) | Revision H. Candidates, trade-offs and the reasoning behind every choice |
| [Requirements](docs/requirements.md) | Numbered and testable |
| [Where each requirement stands](docs/proof.md) | What speaks for each of them today, and what is still to be shown |
| [Thermal channel](docs/thermal.md) | Boson+ 640, its interface, and the Boson 320 stand-in |
| [Low-light channel](docs/low-light.md) | IMX585, lens, IR illuminator |
| [Display and optics](docs/display-optics.md) | Screen, pancake lens and its ray trace, registration |
| [Processing and latency](docs/processing.md) | FPGA, MCU, the pixel pipeline, the latency budget and how it is measured |
| [Picture path simulation](docs/picture-path.md) | What the FPGA's code does to a night scene, how long it takes, and whether it fits the chip |
| [Calibration](docs/calibration.md) | How each finished goggle is measured and corrected: the board with dots, the stand, the steps, and how good it gets |
| [Buttons and firmware](docs/firmware.md) | What the three buttons do, what the goggle does by itself, how new software gets in, and how the microcontroller's program was tried |
| [Electronics and boards](docs/boards.md) | The six boards, what joins them, and the KiCad tool flow |
| [The bench](docs/bench.md) | The first prototype on a table: what plugs into the development kit, every wire, the first start |
| [An evening outside](docs/evening.md) | The first camera in the dark, worked from a phone: is the night picture good enough, and through which lens? |
| [Power and battery](docs/power.md) | Power budget, rails, pack |
| [Mechanical](docs/mechanical.md) | The Onshape model, what was checked on it, mass budget |
| [Printed goggle to try on](docs/try-on.md) | Files for a 3D printer: the real outside, weight and balance, to try on the helmet and behind a rifle before any metal is cut |
| [Toughness](docs/toughness.md) | Water, cold, heat, falls and vibration: what holds by calculation, what falls short, how it will be tested |
| [Aiming with a gun](docs/aiming.md) | Red dots, iron sights and scopes through the goggle |
| [Against the AN/PVS-31A](docs/pvs-31a.md) | Every point its maker states, met or not |
| [Inside the goggle](docs/inside.md) | Exploded views, cut-open views and films |
| [Cost](docs/cost.md) | Programme cost by stage |
| [Part forecast](docs/part-forecast.md) | State, stock and lead time of every board part, and what fits in its place |
| [Export control](docs/export-control.md) | What can and cannot leave the US |
| [Open questions](docs/open-questions.md) · [Decisions](docs/decisions.md) · [Roadmap](docs/roadmap.md) | What is unknown, what is settled, what is next |

The same pages, searchable, are at <https://aqsnyder.github.io/fusion_nods/>: GitHub Pages builds them from `docs/` on `main`.

## How to read the numbers

- **[V]** was checked against a vendor or distributor page on the date given.
- **[E]** is an engineering estimate, or a datasheet figure from memory, and must be confirmed before it is
  designed in.
- Unmarked numbers are arithmetic from marked ones.

When a measurement or a quote replaces an estimate, change the number, mark it with its source and date, and
close the matching line in [open questions](docs/open-questions.md).

## Tools

Boards are drawn in KiCad 10 with Aaron's own tools:
[kicad-project-template](https://github.com/aqsnyder/kicad-project-template),
[kicad-part-importer](https://github.com/aqsnyder/kicad-part-importer),
[kicad-physics](https://github.com/aqsnyder/kicad-physics),
[kicad-spice](https://github.com/aqsnyder/kicad-spice),
[kicad-assembly-kit](https://github.com/aqsnyder/kicad-assembly-kit),
[kicad-review](https://github.com/aqsnyder/kicad-review) and
[kicad-fab-package](https://github.com/aqsnyder/kicad-fab-package). Mechanics are in
[Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/1422b3c69d62edbcfb09f954).
Gateware uses Efinix Efinity.

**Author / maintainer:** Aaron Snyder ([@aqsnyder](https://github.com/aqsnyder)). Study and documents drafted
with help from Claude Code.

Working on this with Claude Code? Start with [`CLAUDE.md`](CLAUDE.md).
