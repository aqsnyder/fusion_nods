"""Search for an eyepiece design by damped least squares from many starting points.

    python3 search.py <design> [seconds] [seed]

CASES fixes the view, screen, eye relief, length and the materials in order. The search varies every curvature, asphere,
thickness and gap. It traces backwards from the pupil, so an "image" point is a pixel the eye sees. The best result is printed
and written to designs/<design>-new.json; rename it to keep it.
"""
import multiprocessing as mp
import os
import sys
import time

import numpy as np

import trace as T

os.environ.setdefault("OMP_NUM_THREADS", "1")

CASES = {
    # efl: focal length; half: half width and height of the lit part of the screen; round: radius of the picture where the camera
    # lens or the eyepiece cuts its corners; relief: eye relief; length: most from the first face to the screen; rmax: largest
    # lens radius; back: smallest gap to the screen; fat: thickest lens; media: what follows each face (two materials in a row
    # are cemented); asph: which faces are aspheric; flat: which face carries the polariser film and stays flat;
    # fold=(r, h): a pancake lens, light passes face r, reflects at h, reflects at r and leaves through h;
    # edge, squeeze: the view angle at the edge of the screen and how much the lens is meant to compress the picture there
    "eyepiece-40": dict(efl=17.0, half=(5.923, 4.493), relief=22.0, length=32.0, rmax=15.5, back=4.0, pupil=8.0,
                        media="ohara:S-LAL18 AIR COP AIR ohara:S-NPH1 AIR COP AIR", asph=(2, 3, 6, 7)),
    "eyepiece-50": dict(efl=17.0, half=(7.901, 4.444), round=7.95, relief=22.0, length=32.0, rmax=15.5, back=4.0, pupil=8.0,
                        media="ohara:S-LAL18 AIR COP AIR ohara:S-NPH1 AIR COP AIR", asph=(2, 3, 6, 7)),
    "pancake-12": dict(efl=12.5, half=(9.216, 9.216), round=9.216, relief=12.0, length=20.0, rmax=17.5, back=1.5, pupil=8.0,
                       pixel=0.0072, media="PMMA AIR COP AIR", asph="all", fold=(1, 3), edge=45.0, squeeze=0.253),
    "pancake-20": dict(efl=14.5, half=(9.216, 9.216), round=9.216, relief=20.0, length=24.0, rmax=20.0, back=1.5, pupil=8.0,
                       pixel=0.0072, media="COP PC AIR COP AIR", asph=(1, 2, 3, 4), flat=(0,), fold=(0, 1), edge=36.0,
                       squeeze=0.12, fat=9.0),
}
# Also tried for the 20 mm pancake, and between two and five times worse on the same score: the film on an inner flat face with
# one or two lenses behind it, the same without a cemented pair, and one cemented pair alone. For the straight eyepiece:
# plastic only, one lanthanum lens with a polycarbonate flint, and a cemented lanthanum and flint pair.


def system(case):
    media = ["AIR"]
    for name in case["media"].split():
        media.append(name)
    return media                                                # media[i] is before surface i, media[-1] is before the display


class Problem:
    def __init__(self, case):
        self.case = case
        self.media = system(case)
        self.n = len(self.media) - 1                            # surfaces
        self.glass = [i for i in range(self.n) if self.media[i + 1] != "AIR"]
        self.idx = np.array([T.index(m) for m in self.media])   # (media, waves)
        self.asph = range(self.n) if case["asph"] == "all" else case["asph"]
        f = case["efl"]
        hx, hy = case["half"]
        diag = case.get("round", np.hypot(hx, hy))              # the camera lens may only fill a circle of the display
        # fields along the diagonal, as display heights / f, because the lens is round
        self.h = np.array([0.0, 0.3, 0.5, 0.7, 0.85, 1.0]) * diag
        self.wf = np.array([1.0, 1.2, 1.3, 1.3, 1.0, 0.7])
        self.angle = np.arctan(self.h / f)
        self.pixel = case.get("pixel", 0.00823)
        if "edge" in case:                                      # wide view: spread the fields in angle and allow the distortion
            self.angle = np.radians(np.array([0, 0.27, 0.5, 0.7, 0.87, 1.0]) * case["edge"])
            e = np.radians(case["edge"])
            bend = (1 - self.angle / np.maximum(np.tan(self.angle), 1e-9)) / (1 - e / np.tan(e))
            self.h = f * np.tan(self.angle) * (1 - case["squeeze"] * np.where(self.angle > 0, bend, 0))
        # the order in which a ray meets the surfaces
        n = self.n
        if "fold" in case:
            r, m = case["fold"]
            self.seq = list(range(m + 1)) + list(range(m - 1, r - 1, -1)) + list(range(r + 1, n))
            ways = [1] * m + [-1] * (m - r) + [1] * (n - r)                          # direction after each step
            self.mirror = (m, 2 * m - r)
        else:
            self.seq, ways, self.mirror = list(range(n)), [1] * n, ()
        self.t_of = [j if w > 0 else j - 1 for j, w in zip(self.seq, ways)]
        self.t_sign = np.array(ways, float)
        self.idx = np.array([self.idx[0]] + [self.idx[j + 1] if w > 0 else self.idx[j] for j, w in zip(self.seq, ways)])
        # pupil points: three rings, half of the circle (the other half mirrors)
        pts, w = [(0, 0)], [1.0]
        for r, weight in ((0.35, 1.3), (0.67, 1.0), (0.97, 0.45)):
            for a in np.deg2rad([-90, -45, 0, 45, 90]):
                pts.append((r * np.cos(a), r * np.sin(a)))
                w.append(weight * (0.5 if abs(np.cos(a)) < 0.01 else 1.0))
        self.p = np.array(pts) * case["pupil"] / 2
        self.wp = np.array(w)
        # The eye turns to look at a point up to about 20 degrees out, about a centre 10 mm behind its pupil, so the patch of
        # rays that matters moves with the view angle. Further out the eye sees the edge only while it looks ahead.
        deg = np.degrees(self.angle)
        self.pc = 5.0 * np.sin(self.angle) * np.clip((26 - deg) / 7, 0, 1)
        self.pr = np.where(deg <= 21, 1.0, 0.85)
        nf, nw, npup = len(self.h), len(T.WAVES), len(self.p)
        fi, wi, pi = np.meshgrid(np.arange(nf), np.arange(nw), np.arange(npup), indexing="ij")
        self.shape = fi.shape
        fi, wi, pi = fi.ravel(), wi.ravel(), pi.ravel()
        self.fi, self.wi, self.pi = fi, wi, pi
        self.x, self.y = self.p[pi, 0] * self.pr[fi], self.p[pi, 1] * self.pr[fi] + self.pc[fi]
        self.l, self.m, self.nn = np.zeros(len(fi)), np.sin(self.angle[fi]), np.cos(self.angle[fi])
        self.nray = self.idx[:, wi]
        w = self.wf[fi] * np.array(T.W_WAVE)[wi] * self.wp[pi]
        self.w = np.sqrt(w / w.sum())
        # the ray through the middle of the patch, one per view angle and colour; green is the mean of its band edges
        mid = np.where(pi == 0)[0].reshape(nf, nw)
        self.mid, self.g1, self.g2 = mid, mid[:, T.GREEN[0]], mid[:, T.GREEN[1]]

    # parameters: curvature, conic, 4 aspheres per surface, then n thicknesses
    def unpack(self, v):
        v = np.atleast_2d(v)
        n = self.n
        c = v[:, :n] / 20.0
        c[:, list(self.case.get("flat", ()))] = 0.0             # a flat face takes the polariser film without stretching it
        k = np.zeros_like(c)
        k[:, list(self.asph)] = -1.0                            # aspheres sit on a parabola, which has no edge to fall off
        a = np.zeros((len(v), n, 4))
        a[:, list(self.asph), :] = v[:, n:n + 4 * len(self.asph)].reshape(len(v), -1, 4) * np.array([1.0, 1.0, 1.0, 0.5])
        t = v[:, n + 4 * len(self.asph):] * 5.0
        return dict(c=c, k=k, a=a, t=t, t0=np.full(len(v), self.case["relief"]))

    def pack(self, c, a, t):
        a = np.asarray(a) / np.array([1.0, 1.0, 1.0, 0.5])
        return np.concatenate([np.asarray(c) * 20.0, a[list(self.asph)].ravel(), np.asarray(t) / 5.0])

    def residuals(self, v, full=False):
        s = self.unpack(v)
        q = self.seq
        path = dict(c=s["c"][:, q], k=s["k"][:, q], a=s["a"][:, q], t=s["t"][:, self.t_of] * self.t_sign, t0=s["t0"])
        x, y, d, bad, hs = T.trace(path, self.x, self.y, self.l, self.m, self.nn, self.nray, self.mirror, keep=True)
        hts = [np.max([hs[i] for i in range(len(q)) if q[i] == j], 0) for j in range(self.n)]
        y0 = (y[:, self.g1] + y[:, self.g2]) / 2                 # green, one per view angle
        yc = y[:, self.mid.ravel()].reshape(len(y), *self.mid.shape)
        # blue and red may sit elsewhere (they are warped separately), the two edges of green may not
        ref = yc - (yc - y0[:, :, None]) * self.case.get("split", 0.08)
        ref[:, :, T.GREEN[0]] = ref[:, :, T.GREEN[1]] = y0
        sx, sy = x, y - ref.reshape(len(y), -1)[:, self.fi * len(T.WAVES) + self.wi]
        # sharpness: ray error in units of 1 pixel (8.23 um)
        spot = np.concatenate([sx * self.w, sy * self.w], 1) / self.pixel
        # scale and distortion: hold the 50 % field to the design focal length, let the edge drift with a soft weight
        ideal = self.h
        dist = (y0 - ideal) / np.maximum(ideal, 1.0)
        pen = [dist[:, 2:3] * 60, dist[:, 3:] * 12]
        # shape limits
        case = self.case
        t, c = s["t"], s["c"]
        semi = np.stack([h.max(1) for h in hts], 1)             # semi-diameter used by the rays
        semi = np.minimum(semi, 30)
        pen.append(np.maximum(semi - (case["rmax"] - 0.7), 0) * 3)
        edge = np.minimum(semi + 0.7, case["rmax"])
        z = np.stack([T.sag(edge[:, i] ** 2, c[:, i], s["k"][:, i], [s["a"][:, i, j] for j in range(4)])[0]
                      for i in range(self.n)], 1)
        e2 = np.maximum(edge[:, :-1], edge[:, 1:])
        gaps = []
        for i in range(self.n - 1):
            solid = i in self.glass
            thick = []
            for f in (0.45, 0.7, 0.87, 1.0):                    # neighbours may not meet anywhere across their width
                r2 = (e2[:, i] * f) ** 2
                zi = T.sag(r2, c[:, i], s["k"][:, i], [s["a"][:, i, j] for j in range(4)])[0]
                zj = T.sag(r2, c[:, i + 1], s["k"][:, i + 1], [s["a"][:, i + 1, j] for j in range(4)])[0]
                thick.append(t[:, i] + zj - zi)
            low = np.min(thick, 0)
            gaps.append(np.maximum((1.4 if solid else 0.25) - low, 0) * 4)
            gaps.append(np.maximum((1.8 if solid else 0.15) - t[:, i], 0) * 4)
            gaps.append(np.maximum(np.max(thick, 0) - case.get("fat", 11.0), 0) * 1.5 if solid else t[:, i] * 0)
            gaps.append(np.maximum(t[:, i] - (case.get("fat", 11.0) if solid else 12.0), 0) * 2)
        pen.append(np.stack(gaps, 1))
        pen.append(np.maximum(case["back"] - t[:, -1:], 0) * 5)
        pen.append(np.maximum(1.0 + z[:, -1:] - t[:, -1:], 0) * 5)           # the last lens must clear the screen at its edge too
        pen.append(np.maximum(t.sum(1, keepdims=True) - case["length"], 0) * 4)
        # the surface must not come nearer to the eye at its edge than eye relief allows for
        pen.append(np.maximum(-z[:, :1] - 1.5, 0) * 2)
        pen.append(np.minimum(bad.sum(1, keepdims=True), 1e4) * 5)
        # steep surfaces are hard to turn and measure
        slope = np.stack([2 * edge[:, i] * T.sag(edge[:, i] ** 2, c[:, i], s["k"][:, i], [s["a"][:, i, j] for j in range(4)])[1]
                          for i in range(self.n)], 1)
        pen.append(np.maximum(np.abs(slope) - 0.95, 0) * 6)
        a = s["a"]
        pen.append(a.reshape(len(a), -1) * case.get("damp", 0.02))
        r = np.concatenate([spot] + pen, 1)
        r = np.nan_to_num(r, nan=1e3, posinf=1e3, neginf=-1e3)
        if full:
            return r, dict(s=s, semi=semi, dist=y0 / np.maximum(ideal, 1e-9) - 1, spot=spot, sx=sx, sy=sy, y0=y0, yc=yc)
        return r

    def start(self, rng):
        n = self.n
        c = np.zeros(n)
        for i in self.glass:
            strong = rng.uniform(0.012, 0.07)
            if "fold" in self.case:                             # the mirror does the work, the lenses are nearly flat
                c[i], c[i + 1] = rng.normal(0, 0.012, 2)
                continue
            sign = -1 if self.media[i + 1] in ("PC", "PC", "PS") or self.media[i + 1].startswith("dense:") else 1
            bend = rng.uniform(-1.2, 1.2)
            # light goes from the eye to the display: positive lens has c > 0 then c < 0
            c[i] += sign * strong * (1 + bend) / 2
            if i + 1 < n:
                c[i + 1] += -sign * strong * (1 - bend) / 2
        if "fold" in self.case:
            c[self.case["fold"][1]] = -rng.uniform(0.6, 1.3) / (2 * 1.53 * self.case["efl"])
        a = np.zeros((n, 4))
        t = np.where(np.isin(np.arange(n), self.glass), rng.uniform(3, 7, n), rng.uniform(0.3, 4, n))
        t[-1] = rng.uniform(4, 9)
        t *= self.case["length"] / t.sum()
        return self.pack(c, a, t)

    def solve(self, v, iterations=250, tol=1e-5, deadline=None):
        lam = 1.0
        r = self.residuals(v)[0]
        cost = r @ r
        stall = 0
        for it in range(iterations):
            if deadline and time.time() > deadline:
                break
            h = 1e-5
            J = (self.residuals(v + h * np.eye(len(v))) - r) / h
            g, H = J @ r, J @ J.T
            tries = np.array([lam * f for f in (0.03, 0.3, 3, 30, 300)])
            steps = []
            for l in tries:
                try:
                    steps.append(np.linalg.solve(H + l * np.diag(np.diag(H) + 1e-3), -g))
                except np.linalg.LinAlgError:
                    steps.append(np.zeros(len(v)))
            steps = np.clip(np.array(steps), -0.6, 0.6)
            R = self.residuals(v + steps)
            costs = (R * R).sum(1)
            b = int(np.argmin(costs))
            if costs[b] < cost:
                gain = (cost - costs[b]) / cost
                v, r, cost, lam = v + steps[b], R[b], costs[b], max(tries[b], 1e-9)
                stall = stall + 1 if gain < tol else 0
                if stall > 6:
                    break
            else:
                lam *= 1000
                if lam > 1e12:
                    break
        return v, cost


def worker(args):
    """Many rough starts, then hop from the best one: shake it, polish it, keep it if it got better."""
    name, seed, seconds, warm = args
    np.seterr(all="ignore")
    p = Problem(CASES[name])
    rng = np.random.default_rng(seed)
    t0 = time.time()
    deadline = t0 + seconds
    pool = [] if warm is None else [(p.solve(np.asarray(warm), 100, deadline=deadline)[::-1])]
    while warm is None and time.time() < t0 + 0.4 * seconds:
        v, c = p.solve(p.start(rng), 25, deadline=deadline)
        pool.append((c, v))
    pool.sort(key=lambda q: q[0])
    pool = [p.solve(v, 150, deadline=deadline)[::-1] for _, v in pool[:3]]
    pool.sort(key=lambda q: q[0])
    while time.time() < deadline:
        k = min(int(rng.exponential(0.7)), len(pool) - 1)
        v = pool[k][1]
        size = 10 ** rng.uniform(-2.5, -0.7)
        w = v * (1 + rng.normal(0, size, len(v))) + rng.normal(0, size * 0.2, len(v))
        w, c = p.solve(w, 80, deadline=deadline)
        if c < pool[k][0]:
            pool[k] = (c, w)
            pool.sort(key=lambda q: q[0])
    return pool[0]


def run(name, seconds=50, procs=4, seed=0):
    with mp.Pool(procs) as pool:
        res = pool.map(worker, [(name, seed * 100 + i, seconds, None) for i in range(procs)])
    return sorted((r for r in res if r is not None), key=lambda r: r[0])


def describe(p, v):
    r, d = p.residuals(v, full=True)
    s = {k: w[0] for k, w in d["s"].items()}
    w = np.tile(p.wp, len(p.h) * len(T.WAVES)).reshape(p.shape) * np.array(T.W_WAVE)[None, :, None]
    sx, sy = d["sx"][0].reshape(p.shape), d["sy"][0].reshape(p.shape)
    cy = (sy * w).sum((1, 2)) / w.sum((1, 2))
    rms = np.sqrt(((sx**2 + (sy - cy[:, None, None]) ** 2) * w).sum((1, 2)) / w.sum((1, 2))) * 1000
    print("cost %.3f  rms spot um over an %.0f mm pupil at fields" % (r[0] @ r[0], p.case["pupil"]), np.round(rms, 1),
          " colours um", np.round((d["yc"][0][:, 3] - d["yc"][0][:, 0]) * 1000, 0), " green band", np.round((d["yc"][0][:, 2] - d["yc"][0][:, 1]) * 1000, 1),
          " distortion %", np.round(d["dist"][0][1:] * 100, 1))
    for i in range(p.n):
        print("  %2d R %9.3f  t %6.3f  %-6s semi %5.2f  a %s" % (i, 1 / s["c"][i] if abs(s["c"][i]) > 1e-6 else 1e9, s["t"][i],
              p.media[i + 1], d["semi"][0][i], np.round(s["a"][i], 3)))
    print("  length %.2f" % s["t"].sum())


if __name__ == "__main__":
    np.seterr(all="ignore")
    import designs
    name = sys.argv[1]
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 40
    res = run(name, seconds, seed=int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    print("best score of each process", [round(float(r[0]), 2) for r in res])
    describe(Problem(CASES[name]), res[0][1])
    designs.save(name, res[0][1], name + "-new")
