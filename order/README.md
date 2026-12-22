# Order sheet

The parts and bare boards for one goggle and the bench adapter, added up from every board's schematic by
[`kicad-order-sheet`](https://github.com/aqsnyder/kicad-assembly-kit). Nothing has been ordered.

| File | What it holds |
|---|---|
| `parts.csv` | One row per part number: which boards use it and where, how many are needed, how many to buy with spares |
| `upload.csv` | The same for a distributor's BOM tool, which answers with prices and stock |
| `supplies.csv` | The bare boards with their build, and the stencils |
| `build.json` | How many of each board are built, and the rules for spares |
| `catalog.json` | Prices and stock read from a distributor, with the date. So far only two parts that could not be bought on 2026-12-22 |
| `supplies.json` | The source of `supplies.csv` |

After a change to a schematic, run this in the repository's top folder, with KiCad 10, and commit what it writes:

```sh
kicad-order-sheet            # also writes order-sheet.xlsx, which is not committed
kicad-order-sheet --check    # are the files up to date?
```

Everything that is not on a board, from the screens to the screws, is in [`bom/goggle-parts.csv`](../bom/goggle-parts.csv).
