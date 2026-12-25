#!/usr/bin/env python3
"""Is every part on the boards made for the goggle's climate?

  python3 order/climate.py            every kind of part, the narrowest range first
  python3 order/climate.py --check    only what is missing or too narrow; exit code 1 then

climate.csv holds the range that the maker or a shop states for each part number of parts.csv. Its first column is a pattern, so that a
new value of a series is covered. A part has to reach from -40 to +85 °C: the air goes from -40 to +49 °C (ENV-1), and the housing then stands
at 74 °C (docs/toughness.md). How much warmer than that a part gets on its board is not looked at here: for the main board and the battery's
hw/tools/padheat.py does that. One with a reason in the last column may fall short.
"""

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOW, HIGH = -40, 85


def rows(name):
    with open(HERE / name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def survey():
    """(kinds, faults): every row of climate.csv with the part numbers it covers, and what is wrong in one line each."""
    kinds, faults = [dict(row, parts=[]) for row in rows("climate.csv")], []
    for part in rows("parts.csv"):
        number = part["Part number"]
        fits = [kind for kind in kinds if re.fullmatch(kind["Part numbers"], number)]
        if len(fits) != 1:
            faults.append(f"{number} ({part['Manufacturer']}): " + ("not in climate.csv" if not fits else "covered twice in climate.csv"))
        for kind in fits:
            kind["parts"].append(number)
    for kind in kinds:
        low, high = int(kind["From (°C)"]), int(kind["To (°C)"])
        if not kind["parts"]:
            faults.append(f"{kind['Part numbers']}: no such part on the boards any more")
        elif (low > LOW or high < HIGH) and not kind["Accepted because"]:
            faults.append(f"{', '.join(kind['parts'])}: made for {low} to {high} °C")
    return kinds, faults


def summary():
    kinds, _ = survey()
    accepted = [part for kind in kinds if kind["Accepted because"] for part in kind["parts"]]
    return (f"{sum(len(kind['parts']) for kind in kinds)} part numbers looked up, all made for {LOW} to {HIGH} °C or more"
            + (f" except {', '.join(accepted)}" if accepted else ""))


def main():
    kinds, faults = survey()
    if "--check" not in sys.argv[1:]:
        for kind in sorted(kinds, key=lambda k: (-int(k["From (°C)"]), int(k["To (°C)"]), k["What"])):
            print(f"{kind['From (°C)']:>4} to {kind['To (°C)']:>3} °C  {len(kind['parts']):>3}  {kind['What']}"
                  + (f". {kind['Accepted because']}" if kind["Accepted because"] else ""))
        print()
    print("\n".join(faults) if faults else summary())
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
