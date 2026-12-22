# Hardware (KiCad 10)

One KiCad project per board, laid out by
[kicad-project-template](https://github.com/aqsnyder/kicad-project-template). `init-repo` (library prefix `fn_`)
and `new-board hw/thermal-adapter` were run on 2026-12-15; later boards only need `new-board`.

## Boards

| Board | Folder | Qty per unit | State |
|---|---|---|---|
| A. Main (Ti180, LPDDR4, MCU, IMU, regulators) | `hw/main-board/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](main-board/README.md) |
| B. Low-light sensor (IMX585) | `hw/sensor-board/` | 2 | Revision 0.1 drawn and laid out, in review. [Notes](sensor-board/README.md). Purchased module first |
| C. Thermal adapter for the bench (Boson 80-pin) | `hw/thermal-adapter/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](thermal-adapter/README.md) |
| C. Thermal flex for the goggle | `hw/thermal-flex/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](thermal-flex/README.md) |
| D. Display (1.03" screen, its supplies, sequencing) | `hw/display-board/` | 2 | Revision 0.1 drawn and laid out. Its files are not in this repository while Q-36 is open |
| E. Battery pack (2S protection, gauge, USB-C charge) | `hw/battery-board/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](battery-board/README.md) |
| F. UI (buttons, illuminator driver) | `hw/ui-board/` | 1 | Revision 0.1 drawn and routed, in review. [Notes](ui-board/README.md) |
| Camera flex | `hw/camera-flex/` | 2 | Revision 0.1 drawn and laid out, in review. [Notes](camera-flex/README.md) |
| LED boards, aluminium core | `hw/led-boards/` | 3 | Revision 0.1 drawn and laid out, in review; the LED's pads are an estimate (Q-70). [Notes](led-boards/README.md) |

Contents, stack-ups and what joins the boards: [docs/boards.md](../docs/boards.md). The folder name becomes the
KiCad project name and the prefix of every fab output, so keep to the names above.

## Layout

```text
kicad-fab.toml                     kicad-fab-package settings (repository root)
.github/workflows/hardware.yml     library check, ERC, DRC, fab check on every push; fab packages on hw-v* tags
hw/
  requirements-tools.txt           the KiCad tools, pinned to a release
  drawing-sheet.kicad_wks          the repository's drawing sheet
  fab.py, fabs/                    fab profiles and the script that switches and checks them
  theme.py, themes/                KiCad colour themes
  tools/                           front-page and title-block scripts
  lib/                             part library (kicad-part-importer), reached as ${KIPRJMOD}/../lib
  <board>/                         one KiCad project per board
    <board>.loops.toml             switching loops and limits for kicad-loop-inductance
    mfg/v<revision>/               released fab package for that revision
```

## How it was set up, and adding a board

```bash
git clone https://github.com/aqsnyder/kicad-project-template ~/src/kicad-project-template
pip install -r ~/src/kicad-project-template/repo-files/requirements-tools.txt
python3 ~/src/kicad-project-template/scripts/kicad_template.py init-repo . --prefix fn_
python3 ~/src/kicad-project-template/scripts/kicad_template.py new-board hw/thermal-adapter \
    --title "Thermal adapter" --project "Fusion NODs" --company "Aaron Snyder" --revision 0.1
```

For another board, run only the `new-board` line with its folder and title. The library prefix is `fn_`
(`fn_connectors`, `fn_power_management`, ...); it is awkward to change once parts use it. The template's README is the manual for
everything in this folder.

## Rules

- Do not edit the files `init-repo` copies into `hw/`. Change the template and run `update-repo`.
- Every non-stock part comes in through kicad-part-importer with a 3D model.
- Every buck and boost gets an entry in the board's `.loops.toml`.
- Outline, holes and connector positions come from Onshape through [`mechanical/ecad/`](../mechanical/ecad/).
- Measure rails and sequencing with the load absent before a Boson+ or a screen is connected.
