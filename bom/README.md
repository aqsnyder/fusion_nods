# Parts and cost tracking

One row per bought item or group of items, by stage. Today the rows are the cost estimate from section 13 of
the [study](../docs/01-architecture-study.md). As things are bought, the rows become the record of what was paid
and where.

| File | What it holds |
|---|---|
| `parts.csv` | Item, stage (`prototype` or `final`), quantity, low and high price for the whole line, basis, ECCN if the seller states one, source URL, date checked, price paid, notes |
| `goggle-parts.csv` | Every part number in the Onshape model (FN-...): where to buy it or have it made, what to ask for, price, link, date checked. `mechanical/onshape/model.py push` writes it into the model, so the *Vendor* and *Description* columns of Onshape's BOM table show the same |
| `bom_cost.py` | Totals the CSV by stage, adds the 15% contingency (on everything except the Boson+) and prints the table used in [`docs/cost.md`](../docs/cost.md) |

Board-level BOMs are not kept here. Each board's BOM comes out of its KiCad project with kicad-fab-package and
lives in `hw/<board>/mfg/`.

## Updating

1. **Check a price:** edit `low_usd` and `high_usd`, set `basis` to `V`, add the URL and the date.
2. **Buy something:** put the price paid in `paid_usd` and set `basis` to `paid`. The script then uses that
   figure for both totals. Record the ECCN from the invoice or the listing for anything export controlled.
3. **Swap a part:** change the row and say what it replaced in `notes`.
4. Run `python3 bom/bom_cost.py`, paste the output into `docs/cost.md`, and update "Spent so far" there.

`python3 bom/bom_cost.py --check` validates the file without printing the table.
