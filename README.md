# Fusion NODs

A home-built, head-mounted goggle that overlays long-wave thermal imagery on digital low-light imagery, made
from parts an individual in the US can buy. The final unit is binocular: one thermal core fused into both eyes
(the same arrangement as the ENVG-B), with under 10 ms from glass to glass on both channels.

**Status (2026-12-15):** front-end study finished (revision D) and the configuration is chosen. Nothing is
built, ordered or measured yet. The first board, the thermal adapter (board C), is about to start in KiCad.

> **Export control.** A 30/60 Hz thermal core, and any goggle built around one, is controlled under the US
> Export Administration Regulations (ECCN 6A003.b.4). It is legal to buy, build and use in the US. It must not
> be shipped, carried or sold outside the US without a BIS licence. See [docs/export-control.md](docs/export-control.md).
> This is a personal-use project and nothing here is legal advice.

## The system in one table

| | Final binocular unit | Monocular bench prototype (first) |
|---|---|---|
| Thermal | 1 x Teledyne FLIR Boson+ 640, 9.2 mm (50 degree) lens, 60 Hz, shared by both eyes | Used FLIR Boson 320, 60 Hz, on the same connector |
| Low light | 2 x Sony IMX585 mono (STARVIS 2), cropped and binned to 1440x1080 | 1 x IMX585 mono module |
| Display | 2 x Sony ECX335S 0.71" micro-OLED, 1440x1080 window shown 1:1 | 1 x ECX335S (plus a spare) |
| Eyepiece | Custom, about 17 mm focal length, 2 | Off-the-shelf 18 mm astronomy eyepiece |
| Processing | 1 x Efinix Titanium Ti180 FPGA with LPDDR4 on a custom main board, plus a small MCU and IMU | Ti180 J484 development kit |
| Power | Rear 2S Li-ion pack, about 5.4-6.2 W, about 6 h on two 21700 cells | Bench supply or the same pack, 3.6-4.7 W |
| Field of view | 40 x 31 degrees at 1.00x | Same |
| Latency (design) | Under 5 ms low light, 7-8 ms thermal | Low light the same; thermal 26-27 ms (older core) |
| Head-unit mass | About 580-610 g | Bench rig |
| Parts cost | About $10.5-13k for the whole programme | About $3.1-4.8k of that |

Every number above is a design estimate from the study until the [roadmap](docs/roadmap.md) replaces it with a
measurement.

```mermaid
flowchart LR
  subgraph head[Head unit]
    BOSON[Boson+ 640<br/>LWIR core] -- "16-bit parallel CMOS, UART, sync" --> C[C: thermal adapter]
    C --> A
    LL1[IMX585 mono<br/>left] -- "MIPI CSI-2, 4 lane" --> A
    LL2[IMX585 mono<br/>right] -- "MIPI CSI-2, 4 lane" --> A
    A[A: main board<br/>Ti180 FPGA + LPDDR4<br/>MCU, IMU] -- LVDS --> D1[D: display<br/>ECX335S left]
    A -- LVDS --> D2[D: display<br/>ECX335S right]
    F[F: UI<br/>buttons, IR illuminator] <--> A
  end
  E[E: battery pack<br/>2S Li-ion, rear of helmet] -- "6.0-8.4 V cable" --> A
```

## Where things are

| Path | What it holds | State |
|---|---|---|
| [`docs/`](docs/) | The documentation site: study, requirements, decisions, open questions, roadmap, one page per subsystem | Active |
| [`bom/`](bom/) | Parts and cost tracking, one row per bought item, with a script that totals it | Estimate from the study |
| [`hw/`](hw/) | KiCad 10 projects, one folder per board (A main, B low-light sensor, C thermal adapter, D display, E battery, F UI) and the shared part library | Boards C and E drawn and laid out, in review |
| [`gateware/`](gateware/) | Efinix Ti180 FPGA design: every pixel from sensor to panel | Not started |
| [`firmware/`](firmware/) | Microcontroller firmware: UI, core and sensor control, calibration, battery | Not started |
| [`mechanical/`](mechanical/) | Notes, exports and the board interface files from the Onshape model | Head unit and battery pack modelled as real parts, v0.2 |

## Documentation

| Doc | |
|---|---|
| [Overview](docs/index.md) | The project on one page |
| [Architecture study](docs/01-architecture-study.md) | Revision D. Candidates, trade-offs and the reasoning behind every choice |
| [Requirements](docs/requirements.md) | Numbered and testable |
| [Thermal channel](docs/thermal.md) | Boson+ 640, its interface, and the Boson 320 stand-in |
| [Low-light channel](docs/low-light.md) | IMX585, lens, IR illuminator |
| [Display and optics](docs/display-optics.md) | ECX335S, eyepiece, registration and calibration |
| [Processing and latency](docs/processing.md) | FPGA, MCU, the pixel pipeline, the latency budget and how it is measured |
| [Electronics and boards](docs/boards.md) | The six boards, what joins them, and the KiCad tool flow |
| [Power and battery](docs/power.md) | Power budget, rails, pack |
| [Mechanical](docs/mechanical.md) | Constraints for the Onshape model, mass budget |
| [Cost](docs/cost.md) | Programme cost by stage |
| [Export control](docs/export-control.md) | What can and cannot leave the US |
| [Open questions](docs/open-questions.md) · [Decisions](docs/decisions.md) · [Roadmap](docs/roadmap.md) | What is unknown, what is settled, what is next |

The same pages build into a searchable site with GitHub Pages (Settings, Pages, deploy from `main`, folder
`/docs`), which is not switched on yet.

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
[kicad-loop-inductance](https://github.com/aqsnyder/kicad-loop-inductance),
[kicad-assembly-kit](https://github.com/aqsnyder/kicad-assembly-kit) and
[kicad-fab-package](https://github.com/aqsnyder/kicad-fab-package). Mechanics are in
[Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/1422b3c69d62edbcfb09f954).
Gateware uses Efinix Efinity.

**Author / maintainer:** Aaron Snyder ([@aqsnyder](https://github.com/aqsnyder)). Study and documents drafted
with help from Claude Code.

Working on this with Claude Code? Start with [`CLAUDE.md`](CLAUDE.md).
