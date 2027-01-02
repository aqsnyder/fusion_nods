#!/usr/bin/env python3
"""Where each colour of a view angle lands on the screen, out of the ray trace of the two eyepieces. Writes lens.json and lens-ready.json.

    python3 lens.py          # needs mechanical/optics/requirements.txt; run it again when an eyepiece changes

Traced as in mechanical/optics/check.py: backwards, from an eye looking straight ahead with a 5 mm pupil, each colour as three
wavelengths. The place of a colour is the middle of its rays.
"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OPTICS = HERE.parents[1] / "mechanical/optics"
sys.path.insert(0, str(OPTICS))
import check  # noqa: E402
import designs  # noqa: E402

DESIGNS = {"lens.json": "pancake-21", "lens-ready.json": "pancake-12"}     # the second stands in for the eyepiece that can be bought, until the first one has been measured (Q-119)
ANGLES = np.arange(0, 38.01, 1.0)


def traced(file, design):
    d = designs.load(design)
    t, p = check.Tracer(d), check.pupil() * check.EYE / 2
    rows = []
    for a in ANGLES:
        place = [float(a)]
        for colour in ("red", "green", "blue"):
            ys = []
            for w in check.PRIMARY[colour][0]:
                _, y, ok = t.launch(p[:, 0], p[:, 1], np.tan(np.radians(a)), w)
                ys.append(y[ok])
            place.append(round(float(np.concatenate(ys).mean()) / d["pixel"], 3))
        rows.append(place)
    out = {"about": f"Screen pixels from the lens axis for each view angle, from mechanical/optics/designs/{design}.json (lens.py)",
           "columns": ["degrees", "red", "green", "blue"], "pixel_mm": d["pixel"], "rows": rows}
    text = json.dumps(out, indent=1)
    (HERE / file).write_text(text.replace("[\n   ", "[").replace(",\n   ", ", ").replace("\n  ]", "]") + "\n")
    for r in rows[::6]:
        print(r)


if __name__ == "__main__":
    for what in DESIGNS.items():
        traced(*what)
