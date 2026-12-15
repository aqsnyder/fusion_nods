# Hardware (KiCad 10)

One KiCad project per board, laid out by
[kicad-project-template](https://github.com/aqsnyder/kicad-project-template). Nothing is set up here yet: the
first board session runs `init-repo` and `new-board`, which create everything below.

## Boards

| Board | Folder | Qty per unit | State |
|---|---|---|---|
| A. Main (Ti180, LPDDR4, MCU, IMU, regulators) | `hw/main-board/` | 1 | Not started |
| B. Low-light sensor carrier (IMX585) | `hw/sensor-board/` | 2 | Not started; purchased module first |
| C. Thermal adapter (Boson 80-pin) | `hw/thermal-adapter/` | 1 | First board |
| D. Display (ECX335S, 10 V boost, sequencing) | `hw/display-board/` | 2 | Not started |
| E. Battery pack (2S protection, gauge, USB-C charge) | `hw/battery-board/` | 1 | Not started |
| F. UI (buttons or encoder, illuminator driver) | `hw/ui-board/` | 1 | Not started |

Contents, stack-ups and what joins the boards: [docs/boards.md](../docs/boards.md). The folder name becomes the
KiCad project name and the prefix of every fab output, so keep to the names above.

## Layout after setup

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

## Setting up (first board session)

```bash
git clone https://github.com/aqsnyder/kicad-project-template ~/src/kicad-project-template
pip install -r ~/src/kicad-project-template/repo-files/requirements-tools.txt
python3 ~/src/kicad-project-template/scripts/kicad_template.py init-repo . --prefix fn_
python3 ~/src/kicad-project-template/scripts/kicad_template.py new-board hw/thermal-adapter \
    --title "Thermal adapter" --project "Fusion NODs" --company "Aaron Snyder" --revision 0.1
```

`fn_` is a suggested library prefix (`fn_connectors`, `fn_power_management`, ...). Change it before
`init-repo` if another is wanted; it is awkward to change afterwards. The template's README is the manual for
everything in this folder.

## Rules

- Do not edit the files `init-repo` copies into `hw/`. Change the template and run `update-repo`.
- Every non-stock part comes in through kicad-part-importer with a 3D model.
- Every buck and boost gets an entry in the board's `.loops.toml`.
- Outline, holes and connector positions come from Onshape through [`mechanical/ecad/`](../mechanical/ecad/).
- Measure rails and sequencing with the load absent before a Boson+ or an ECX335S is connected.
