# Order sheet

The parts and bare boards for one goggle and the two adapters for the bench, added up from every board's schematic by
[`kicad-order-sheet`](https://github.com/aqsnyder/kicad-assembly-kit). Nothing has been ordered.

| File | What it holds |
|---|---|
| `parts.csv` | One row per part number: which boards use it and where, how many are needed, how many to buy with spares |
| `upload.csv` | The same for a distributor's BOM tool, which answers with prices and stock |
| `supplies.csv` | The bare boards with their build, and the stencils |
| `build.json` | How many of each board are built, and the rules for spares |
| `catalog.json` | Prices, stock, lead time and state of every part, read at DigiKey and LCSC on 2026-12-23, and where else to get what they do not have. What it means is on the page [Part forecast](https://aqsnyder.github.io/fusion_nods/part-forecast.html) |
| `supplies.json` | The source of `supplies.csv` |
| `climate.csv` | The temperatures each part is made for, and where that was read. `python3 climate.py` lists them, and `--check` finds a part that is missing there or doesn't reach from -40 to 85 °C |

After a change to a schematic, run this in the repository's top folder, with KiCad 10, and commit what it writes:

```sh
kicad-order-sheet            # also writes order-sheet.xlsx, which is not committed
kicad-order-sheet --check    # are the files up to date?
```

Everything that is not on a board, from the screens to the screws, is in [`bom/goggle-parts.csv`](../bom/goggle-parts.csv).
