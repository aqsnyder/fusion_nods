#!/usr/bin/env python3
"""Total bom/parts.csv by stage and print a Markdown table for docs/cost.md.

    python3 bom/bom_cost.py            # table and totals
    python3 bom/bom_cost.py --check    # also fail if a row is malformed

low_usd and high_usd are for the whole line (all `qty` pieces). Once something is bought, put what was
paid in paid_usd and the script uses that figure for both the low and the high total.
"""
import argparse
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CONTINGENCY = 0.15          # of everything except the thermal core of the final unit
NO_CONTINGENCY = {"F-THM"}
STAGES = [("prototype", "Prototype"), ("final", "Final")]


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            try:
                r["low"] = float(r["paid_usd"] or r["low_usd"])
                r["high"] = float(r["paid_usd"] or r["high_usd"])
                r["qty"] = int(r["qty"])
            except ValueError as e:
                sys.exit(f"{path.name} line {n}: {e}")
            if r["stage"] not in dict(STAGES):
                sys.exit(f"{path.name} line {n}: unknown stage {r['stage']!r}")
            if r["basis"] not in ("V", "E", "paid"):
                sys.exit(f"{path.name} line {n}: basis must be V, E or paid")
            if r["low"] > r["high"]:
                sys.exit(f"{path.name} line {n}: low is above high")
            rows.append(r)
    return rows


def money(x):
    return f"{x:,.0f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", default=HERE / "parts.csv", type=pathlib.Path)
    ap.add_argument("--check", action="store_true", help="validate only, print nothing but errors")
    args = ap.parse_args()

    rows = load(args.csv)
    if args.check:
        return

    print("| Item | Qty | Low | High | Stage | Basis |")
    print("|---|---|---|---|---|---|")
    total_lo = total_hi = 0.0
    for key, label in STAGES:
        lo = hi = 0.0
        for r in rows:
            if r["stage"] != key:
                continue
            basis = "paid" if r["paid_usd"] else f"[{r['basis']}]"
            print(f"| {r['item']} | {r['qty']} | {money(r['low'])} | {money(r['high'])} | {label} | {basis} |")
            lo += r["low"]
            hi += r["high"]
        print(f"| **{label} subtotal** | | **{money(lo)}** | **{money(hi)}** | | |")
        total_lo += lo
        total_hi += hi
    base_lo = sum(r["low"] for r in rows if r["id"] not in NO_CONTINGENCY)
    base_hi = sum(r["high"] for r in rows if r["id"] not in NO_CONTINGENCY)
    c_lo, c_hi = base_lo * CONTINGENCY, base_hi * CONTINGENCY
    print(f"| Contingency, {CONTINGENCY:.0%} of everything except the Boson+ | | {money(c_lo)} | {money(c_hi)} | | |")
    print(f"| **Programme total** | | **{money(total_lo + c_lo)}** | **{money(total_hi + c_hi)}** | | |")


if __name__ == "__main__":
    main()
