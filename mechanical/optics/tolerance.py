"""Build each design 400 times on paper with random making errors, refocus it, and see how sharp it stays.

    python3 tolerance.py <design> [<design> ...]

Two classes of work. 'fine' is what a diamond-turning or precision optics shop quotes as normal; 'standard' is ordinary
CNC machining of the cells and commercial-grade lenses. Every error is drawn evenly between plus and minus the limit.
The screen is refocused for every build, as the dioptre ring does. Blur is for a 5 mm eye pupil, in pixels, green and red light.
Writes results/tolerance-<name>.json.

    python3 tolerance.py --each <design>     # the same with one kind of error at a time: which one costs sharpness, which one only turns
                                             # the focus ring or moves the picture. Writes results/errors-<name>.json
"""
import json
import os
import sys

import numpy as np

import check
import designs
import trace as T

HERE = os.path.dirname(os.path.abspath(__file__))
#            lens off centre, lens tilt, wedge between faces, thickness and gap, radius, index
LIMITS = {"fine": dict(centre=0.020, tilt=0.05, wedge=0.02, thick=0.02, radius=0.0010, index=0.0005),
          "standard": dict(centre=0.050, tilt=0.10, wedge=0.05, thick=0.05, radius=0.0025, index=0.0010)}
WAVES, SHARE = (0.512, 0.533, 0.556, 0.618), (0.22, 0.30, 0.22, 0.26)


def build(d, limit, copies, rng):
    """Random copies of the design as arrays for trace.py. A folded path meets the same faulty surface each time."""
    s = d["surfaces"]
    n = len(s)
    u = lambda size, shape: rng.uniform(-size, size, shape)
    c = np.array([0.0 if q["radius"] is None else 1 / q["radius"] for q in s]) * (1 + u(limit["radius"], (copies, n)))
    t = np.array([q["thickness"] for q in s]) + u(limit["thick"], (copies, n))
    shift, tilt = np.zeros((copies, n, 2)), np.zeros((copies, n, 2))
    i = 0
    while i < n:                                                # lenses that touch are cemented first, then mounted as one
        j = i
        while j < n and s[j]["material"]:
            j += 1
        if j == i:
            i += 1
            continue
        off, lean = u(limit["centre"], (copies, 1, 2)), np.radians(u(limit["tilt"], (copies, 1, 2)))
        z = np.cumsum([0.0] + [q["thickness"] for q in s[i:j]])
        shift[:, i:j + 1] += off + lean * z[None, :, None]
        tilt[:, i:j + 1] += lean + np.radians(u(limit["wedge"], (copies, j - i + 1, 2)))
        i = j + 1
    st = designs.steps(d)
    seq = [q[0] for q in st]
    t_of = [j if q[1] > 0 or q[3] and k and st[k - 1][1] < 0 else j - 1 for k, (j, q) in enumerate(zip(seq, st))]
    t_of = [min(max(k, 0), n - 1) for k in t_of]
    sign = np.sign([q[1] for q in st])
    base, media, mirror = designs.arrays(d)
    dn = u(limit["index"], (len(media),))                       # one melt per lens position
    return dict(c=c[:, seq], k=np.repeat(base["k"], copies, 0), a=np.repeat(base["a"], copies, 0), t=t[:, t_of] * sign,
                t0=np.full(copies, d["eye_relief"]), shift=shift[:, seq], tilt=tilt[:, seq]), media, mirror, dn


def run(name, copies=400, classes=LIMITS):
    d = designs.load(name)
    out = dict(design=name, builds=copies, limits=classes, results={})
    edge = d["edge_deg"]
    fields = [0.0] + [s * f for f in (min(10.0, 0.5 * edge), min(20.0, 0.85 * edge)) for s in (1, -1)]
    p = check.pupil(6) * check.EYE / 2
    fi, wi, pi = [v.ravel() for v in np.meshgrid(np.arange(len(fields)), np.arange(len(WAVES)), np.arange(len(p)), indexing="ij")]
    a = np.radians(np.array(fields))[fi]
    w = np.array(SHARE)[wi]
    for label, limit in [("perfect", {k: 0.0 for k in LIMITS["fine"]})] + list(classes.items()):
        rng = np.random.default_rng(1)
        s, media, mirror, dn = build(d, limit, 1 if label == "perfect" else copies, rng)
        idx = np.array([T.index(m, WAVES) + (0 if m == "AIR" else e) for m, e in zip(media, dn)])
        x, y, (l, m, n), bad, _ = T.trace(s, p[pi, 0], p[pi, 1], 0 * a, np.sin(a), np.cos(a), idx[:, wi], mirror)
        blur, steps = [], np.linspace(-0.25, 0.25, 41) * (2 if classes is not LIMITS else 1)
        for dz in steps:                                        # the dioptre ring
            xx, yy = x + dz * l / n, y + dz * m / n
            r = np.zeros((len(x), len(fields)))
            for f in range(len(fields)):
                for group in ((0, 1, 2), (3,)):                 # green and red are centred apart, as the processor does
                    k = (fi == f) & np.isin(wi, group)
                    ww = w[k] / w[k].sum()
                    cx, cy = xx[:, k] @ ww, yy[:, k] @ ww
                    r[:, f] += w[k].sum() / w[fi == f].sum() * (((xx[:, k] - cx[:, None])**2 + (yy[:, k] - cy[:, None])**2) @ ww)
            blur.append(np.sqrt(r) / d["pixel"])
        blur = np.array(blur)
        best = np.argmin((blur**2 @ np.array([2, 1, 1, .7, .7])), 0)
        b = blur[best, np.arange(len(x))]
        rows = dict(centre=b[:, 0], ten=b[:, 1:3].max(1), twenty=b[:, 3:5].max(1))
        out["results"][label] = {k: dict(median=round(float(np.median(v)), 2), nine_in_ten=round(float(np.quantile(v, 0.9)), 2))
                                 for k, v in rows.items()}
        if classes is not LIMITS:                               # how far the ring has to turn for it, and how far the picture moves
            k = (fi == 0) & (wi == 1) & (pi == 0)
            out["results"][label]["refocus_mm"] = round(float(np.quantile(np.abs(steps[best] - np.median(steps[best])), 0.9)), 3)
            out["results"][label]["picture_deg"] = round(float(np.quantile(np.degrees(np.hypot(x[:, k][:, 0], y[:, k][:, 0]) / d["efl"]), 0.9)), 3)
    out["angles_deg"] = [0, round(fields[1], 1), round(fields[3], 1)]
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "--each":
        none = {k: 0.0 for k in LIMITS["fine"]}
        for name in sys.argv[2:]:
            r = run(name, 200, {k: dict(none, **{k: v}) for k, v in LIMITS["standard"].items()})
            r["limits"] = LIMITS["standard"]
            json.dump(r, open(os.path.join(HERE, "results", "errors-%s.json" % name), "w"), indent=1)
            for k, v in r["results"].items():
                print("  %-8s %-7s" % (k, r["limits"].get(k, "")), "  ".join("%s %s" % (q, z["nine_in_ten"] if isinstance(z, dict) else z) for q, z in v.items()))
        sys.exit()
    for name in sys.argv[1:]:
        r = run(name)
        json.dump(r, open(os.path.join(HERE, "results", "tolerance-%s.json" % name), "w"), indent=1)
        print(name, r["angles_deg"])
        for k, v in r["results"].items():
            print("  %-9s" % k, "  ".join("%s %.2f / %.2f px" % (q, z["median"], z["nine_in_ten"]) for q, z in v.items()))
