"""Light that takes a wrong way through the folded eyepiece: the ghosts of a lamp, and the veil that bright parts of the picture lay over dark ones.

    python3 ghosts.py          # results/ghosts.json and docs/assets/img/optics-ghosts.png
    python3 ghosts.py --check  # whether both still belong to the design and to this program
    python3 ghosts.py --test   # the same sums for a folded path on an optical table that others have measured

Every face and every film lets a part of the light through and throws a part back. This program walks all ways that come of that, backwards, from the eye to
the screen. A way is written as a word, T through a face and R back at it; the right one is TTRRTTTTT: in through the glass and the front films, back at the
half mirror, back at the films, and through everything to the screen. Each way gets its share of the light from the films' polarisation (Jones matrices), and
its picture from the ray trace: what the eye sees in one direction is the screen's brightness where the rays of that way land, averaged over the pupil.
Where the numbers come from, and what is a guess: README.md.
"""
import hashlib
import json
import pathlib
import sys

import numpy as np

import designs
import trace as T

HERE = pathlib.Path(__file__).resolve().parent
OUT, PICTURE = HERE / "results/ghosts.json", HERE.parents[1] / "docs/assets/img/optics-ghosts.png"
DESIGN, EYE = "pancake-21", 5.0                         # mm, the pupil at night
FRONT = 1.31                                            # mm: glass, gel and films before the lens
COLOURS = {"blue": (0.460, 0.10), "green": (0.530, 0.66), "red": (0.620, 0.24)}         # um, and the share of white's brightness
RIGHT, LEAST = "TTRRTTTTT", 2e-5                        # ways with less light than this, compared with the right one, are left out
SKIN = 0.4                                              # share of the light that a face throws back
HEIGHT = 6.0                                            # mm, half the picture's height on the screen
ROUGH = (3.0, 5.0, 7.0)                                 # nm rms: what the drawing asks for, and what makers name for turned COP (README.md)

# What is planned. Shares of the light inside the stack, between films that are glued to each other
PLAN = dict(
    clean=(0.926, 2.5e-5),                              # the linear polariser on the eye's side: the right and the wrong polarisation
    through=(0.95, 0.0005), back=(0.03, 0.99),          # the reflecting polariser
    line=(0.926, 2.5e-5),                               # the linear polariser on the rear face
    quarter=147.0, apart=2.0, third=True,               # nm at 560 nm, each of the two films so much off to the other side; one more behind the rear polariser
    turned=0.5,                                         # degrees that each film lies askew, the worst way round
    half=(0.49, 0.49), lens=0.005, rear=0.05, cover=0.04, front=0.003,      # half mirror; faces: coated lens, bare film, bare glass, coated glass
    screen=0.10, mixed=0.5,                             # what the screen throws back, and the share of it that has lost its polarisation
    stress=(5.0, 5.0))                                  # nm by which stress in the two halves of the front pair turns the light


def retarder(delay, axis):
    """Jones matrix of a film that holds one direction back by so many degrees."""
    c, s = np.cos(np.radians(axis)), np.sin(np.radians(axis))
    turn = np.array([[c, s], [-s, c]])
    return turn.T @ np.diag([1, np.exp(1j * np.radians(delay))]) @ turn


def polariser(right, wrong, axis):
    """axis 0: lets x through, 90: y."""
    c, s = np.cos(np.radians(axis)), np.sin(np.radians(axis))
    turn = np.array([[c, s], [-s, c]])
    return turn.T @ np.diag([right ** 0.5, wrong ** 0.5]) @ turn


def quarter(nm560, um):
    """Degrees of delay of a stretched polycarbonate film made for 560 nm, at another colour: 0.90 of its 550 nm value at 450 nm, 1.04 at 650 nm."""
    ratio = lambda q: 1 + 7e-4 * (q - 550) - 3e-6 * (q - 550) ** 2
    return 360 * nm560 * ratio(um * 1000) / ratio(560.0) / (um * 1000)


class Films:
    """Everything that lets light through or throws it back, as matrices for light on its way up, towards the eye, or down, towards the screen."""

    def __init__(self, um=0.530, **other):
        p = self.p = dict(PLAN, **other)
        off, a = p["turned"], p["quarter"]
        front = retarder(quarter(a - p["apart"], um), 45 + off)
        rear = retarder(quarter(a + p["apart"], um), -45 - off)
        line = polariser(*p["line"], off) if p["line"] else np.eye(2)
        clean = polariser(*p["clean"], 90 - off) if p["clean"] else np.eye(2)
        third = retarder(quarter(a, um), 45) if p["third"] else np.eye(2)
        if not p["line"]:                                       # without the rear polariser there is no film there at all
            rear = third = np.eye(2)
        one, two = (retarder(360 * s / (um * 1000), axis) for s, axis in zip(p["stress"], (20, 60)))
        r, t = p["half"][0] ** 0.5, p["half"][1] ** 0.5
        up = {0: np.eye(2) * (1 - p["front"]) ** 0.5, 1: clean @ polariser(p["through"][1], p["through"][0], 0) @ front, 2: one @ two * t,
              3: rear @ line @ third * (1 - p["rear"]) ** 0.5, 6: np.eye(2) * (1 - p["cover"]) ** 0.5}
        above = {0: 0 * np.eye(2), 1: clean @ polariser(p["back"][1], p["back"][0], 0) @ clean, 2: one @ one * r, 6: np.eye(2) * p["cover"] ** 0.5}
        below = {0: np.eye(2) * p["front"] ** 0.5, 1: front @ polariser(p["back"][1], p["back"][0], 0) @ front, 2: two @ two * r, 3: np.eye(2) * p["rear"] ** 0.5,
                 6: np.eye(2) * p["cover"] ** 0.5}
        above[3] = rear @ line @ third @ third @ line @ rear * p["rear"] ** 0.5
        for i in (4, 5):
            up[i], above[i], below[i] = np.eye(2) * (1 - p["lens"]) ** 0.5, np.eye(2) * p["lens"] ** 0.5, np.eye(2) * p["lens"] ** 0.5
        self.up, self.above, self.below = up, above, below      # through; thrown back to where it came from, above and below the face
        pauli = [np.eye(2), np.diag([1, -1]), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]])]
        self.screen = [np.eye(2) * (p["screen"] * (1 - p["mixed"])) ** 0.5] + [q * (p["screen"] * p["mixed"] / 4) ** 0.5 for q in pauli]

    def step(self, i, back, inward):
        """inward: the walk goes towards the screen, so the light comes up."""
        if i == 7:
            return self.screen
        if back:
            return [self.above[i] if inward else self.below[i]]
        return [self.up[i] if inward else self.up[i].T]


def ways(films, least=LEAST, most=7):
    """Share of an unpolarised screen's light that comes by the right way, and every other way's share compared with it."""
    found = {}

    def walk(i, inward, word, m, turns):
        if i < 0:
            return
        light = 0.5 * np.sum(np.abs(m) ** 2)
        if light < least * 0.02:
            return
        if i == 7:
            found[word] = found.get(word, 0) + light
        for back in ((True,) if i == 7 else (False, True)):
            if back and turns == most:
                continue
            on = inward if not back else not inward
            for matrix in films.step(i, back, inward):
                walk(i + (1 if on else -1), on, word + ("R" if back else "T"), m @ matrix, turns + back)

    walk(0, True, "", np.eye(2, dtype=complex), 0)
    right = found.pop(RIGHT)
    return right, dict(sorted(((w, v / right) for w, v in found.items() if v > least * right), key=lambda q: -q[1]))


class Lens:
    """The eyepiece as the eight faces that the words speak of, from the glass before the eye to the screen."""

    def __init__(self, name=DESIGN):
        d = self.d = designs.load(name)
        plate = lambda t, medium, semi: dict(radius=None, conic=0.0, a4=0.0, a6=0.0, a8=0.0, a10=0.0, thickness=t, material=medium, semi=semi)
        s = [dict(q) for q in d["surfaces"]]
        n, film = T.index("COP", 0.53)[0], T.index("PMMA", 0.53)[0]
        s[1]["thickness"] += s[2]["thickness"] * n / film       # the rear films count as a little more of the lens that they are glued to
        own = sum(q["thickness"] for q in s[6:])                # the screen's cover glass and the glue under it
        self.faces = [plate(FRONT, "COP", s[0]["semi"])] + [s[0], s[1], s[3], s[4], s[5]] + [plate(own, "COP", 13.1), plate(0, None, 13.1)]
        self.relief, self.width, self.edge = d["eye_relief"] - FRONT / n, d["display"][0] / 2, d["edge_deg"]

    def steps(self, word):
        i, on, steps = 0, 1, []
        for w in word:
            ahead = (on > 0) != (w == "R")
            q = self.faces[i] if ahead else self.faces[i - 1] if i else None
            steps.append((i, (q["thickness"] if ahead else -q["thickness"]) if q else 0.0, (q["material"] if q else None) or "AIR", w == "R"))
            on = -on if w == "R" else on
            i += on
        return steps + [(7, 0.0, "AIR", False)]

    def land(self, word, x, y, tx, ty, um=0.533):
        """Where rays from the pupil land on the screen along one way, mm, and which of them get there."""
        steps = self.steps(word)
        q, one = [self.faces[j] for j, *_ in steps], lambda v: np.array([v])
        system = dict(c=one([0.0 if f["radius"] is None else 1 / f["radius"] for f in q]), k=one([f["conic"] for f in q]),
                      a=one([[f["a%d" % (4 + 2 * j)] * T.R0 ** (4 + 2 * j) for j in range(4)] for f in q]), t=one([s[1] for s in steps]), t0=one(self.relief))
        media = ["AIR"] + [s[2] for s in steps[:-1]] + ["COP"]
        known, m = {v: T.index(v, um)[0] for v in set(media)}, 1 / np.sqrt(1 + tx ** 2 + ty ** 2)
        with np.errstate(all="ignore"):
            px, py, _, bad, high = T.trace(system, x, y, tx * m, ty * m, m, np.array([np.full(x.shape, known[k]) for k in media]),
                                           mirror=tuple(j for j, s in enumerate(steps) if s[3]), keep=True)
        ok = (bad[0] < 1e-6) & np.all([h[0] <= f["semi"] for h, f in zip(high, q)], 0) & np.isfinite(px[0]) & np.isfinite(py[0])
        return px[0], py[0], ok

    def line(self, word, y, slope, um=0.533):
        """The same for one ray in the plane of the drawing, as the points z, y where it meets each face, z from the eye."""
        at = self.relief + np.cumsum([0.0] + [f["thickness"] for f in self.faces[:-1]])
        z, u, points, before = 0.0, np.array([1.0, slope]) / np.hypot(1, slope), [(0.0, y)], "AIR"
        for i, _, medium, mirror in self.steps(word):
            f = self.faces[i]
            s = (at[i] - z) / u[0]
            for _ in range(8):
                sag, d = T.sag((y + s * u[1]) ** 2, 0.0 if f["radius"] is None else 1 / f["radius"], f["conic"], [f["a%d" % (4 + 2 * j)] * T.R0 ** (4 + 2 * j) for j in range(4)])
                s -= (z + s * u[0] - at[i] - sag) / (u[0] - 2 * d * (y + s * u[1]) * u[1])
            z, y = z + s * u[0], y + s * u[1]
            if abs(y) > f["semi"]:
                return None
            points.append((z, y))
            normal = np.array([1.0, -2 * d * y]) / np.hypot(1, 2 * d * y)
            c = u @ normal
            if mirror:
                u = u - 2 * c * normal
            else:
                r = T.index(before, um)[0] / T.index(medium, um)[0]
                u = r * u + (np.sign(c) * np.sqrt(1 - r * r * (1 - c * c)) - r * c) * normal
                before = medium
        return np.array(points)


class Seen:
    """Where each way's rays land for every direction, once for all films: the lens is round, so one row of directions is enough."""

    def __init__(self, lens, rays=120, step=0.5):
        k = np.arange(rays) + 0.5
        r, a = np.sqrt(k / rays) * EYE / 2, k * 2.399963
        self.lens, self.px, self.py, self.step, self.known = lens, r * np.cos(a), r * np.sin(a), step, {}
        self.angles = np.arange(0, lens.edge + step, step)

    def rows(self, word):
        if word not in self.known:
            n, t = len(self.px), np.repeat(np.tan(np.radians(self.angles)), len(self.px))
            x, y, ok = self.lens.land(word, np.tile(self.px, len(self.angles)), np.tile(self.py, len(self.angles)), 0 * t, t)
            self.known[word] = [q.reshape(-1, n) for q in (np.where(ok, x, 1e6), np.where(ok, y, 1e6))]
        return self.known[word]

    def look(self, word, shines, across, up):
        """Brightness seen by one way in directions across, up (degrees) when the screen shines as shines(x, y)."""
        angle = np.hypot(np.tan(np.radians(across)), np.tan(np.radians(up)))
        k = np.clip(np.rint(np.degrees(np.arctan(angle)) / self.step).astype(int), 0, len(self.angles) - 1)
        c, s = np.tan(np.radians(up)) / np.maximum(angle, 1e-9), np.tan(np.radians(across)) / np.maximum(angle, 1e-9)
        c = np.where(angle < 1e-9, 1.0, c)
        x, y = self.rows(word)
        x, y = x[k], y[k]
        return shines(c[..., None] * x + s[..., None] * y, c[..., None] * y - s[..., None] * x).mean(-1)


on_screen = lambda x, y: (np.abs(x) < 9.2) & (np.abs(y) < HEIGHT)
SCENES = {"lamp": lambda x, y: x ** 2 + y ** 2 < 0.4 ** 2, "lamp aside": lambda x, y: (x - 3.9) ** 2 + (y - 1) ** 2 < 0.4 ** 2,
          "window": lambda x, y: (np.abs(x) < 1.3) & (np.abs(y) < 1.3), "sky": lambda x, y: on_screen(x, y) & (y > 0),
          "checkerboard": lambda x, y: on_screen(x, y) & ((np.floor(x / 4.6) + np.floor(y / 3.0)) % 2 == 0)}


def face_light(clean):
    """What the front films throw back into the eye of the light that the eyepiece itself puts on the face round it, against the picture's mean brightness."""
    lit = np.sin(np.arctan(18.5 / 20.0)) ** 2 * 0.6             # a lens that shines evenly; a third or so of it doesn't reach the skin beside the eye
    first, inside = (0.99 / 2, 0.95 ** 2 * 0.49 ** 2 / 2) if not clean else (0.926 ** 2 * 0.03 / 2, 0.926 ** 2 * 0.95 ** 2 * 0.49 ** 2 / 2)
    return SKIN * lit * (first + inside)


CASES = {
    "as planned": {},
    "quarter-wave films of 137 nm": dict(quarter=137.0),
    "no third quarter-wave film, behind the rear polariser": dict(third=False),
    "a coat on the rear films": dict(rear=0.005),
    "DBEF as the reflecting polariser": dict(through=(0.915, 0.016), back=(0.045, 0.984)),
    "the same, and no linear polariser before it": dict(through=(0.915, 0.016), back=(0.045, 0.984), clean=None),
    "no linear polariser on the eye's side": dict(clean=None),
    "each film 2° askew": dict(turned=2.0),
    "lenses that turn the light by 10 nm": dict(stress=(10.0, 10.0)),
    "lenses that turn the light by 20 nm": dict(stress=(20.0, 20.0)),
    "polycarbonate behind the half mirror, 40 nm": dict(stress=(5.0, 40.0)),
    "lens faces without a coat": dict(lens=0.044),
    "the screen throws back 30 %": dict(screen=0.30),
    "no rear films, as the lens was drawn up to model v0.15.4": dict(line=None),
}


def table(seen):
    a, e = (q.ravel() for q in np.meshgrid(np.arange(-34, 34.1, 2.0), np.arange(-22, 22.1, 2.0)))
    mean = {k: seen.look(RIGHT, s, a, e) for k, s in SCENES.items()}
    picture = seen.look(RIGHT, lambda x, y: on_screen(x, y) & (np.abs(y) < HEIGHT - 0.3) & (np.abs(x) < 8.9), a, e) == 1
    dark = {k: (mean[k] == 0) & picture for k in SCENES}
    small, out = (0.0668 / 0.4) ** 2, {}                        # a lamp of half a degree, whose place on the screen is smaller than the disc taken here
    for name, other in CASES.items():
        total, light, way, veil = 0.0, 0.0, {}, {k: 0.0 for k in SCENES}
        for colour, (um, much) in COLOURS.items():
            right, found = ways(Films(um, **other))
            light, total = light + much * right, total + much * sum(found.values())
            for w, v in found.items():
                way[w] = way.get(w, 0) + much * v
        for w, v in way.items():
            for k, s in SCENES.items():
                veil[k] = veil[k] + v * seen.look(w, s, a, e)
        face = face_light(dict(PLAN, **other)["clean"])
        half = lambda k: float(mean[k][picture].mean()) * face
        row = dict(light=round(light, 4), wrong=round(total, 4), lamp=float("%.2g" % max(veil["lamp"][dark["lamp"]].max() * small, veil["lamp aside"][dark["lamp aside"]].max() * small)),
                   window=round(float(veil["window"][dark["window"]].max()), 4), sky_mean=round(float(veil["sky"][dark["sky"]].mean() + half("sky")), 4),
                   sky_most=round(float(veil["sky"][dark["sky"]].max() + half("sky")), 4), face=round(face, 4),
                   contrast=round(1 / float(veil["checkerboard"][dark["checkerboard"]].mean() + half("checkerboard"))))
        row["ways"] = {w: round(v, 5) for w, v in sorted(way.items(), key=lambda q: -q[1])[:12]}
        out[name] = row
        print("%-58s light %.3f  wrong %.4f  lamp %.1e  window %.4f  under a sky %.4f, most %.4f  face %.4f  checkerboard %d:1" % (
            name, *(row[k] for k in ("light", "wrong", "lamp", "window", "sky_mean", "sky_most", "face", "contrast"))), flush=True)
    return out


def rough(contrast):
    """What a mirror face does that is not quite smooth. The light comes back from it inside the plastic, so its marks count twice and in short waves: of the light
    that the mirror throws back, (4 pi n s / wave)^2 goes astray for a roughness of s, root mean square. Taken as spread evenly over the picture, half of which is
    white in the checkerboard."""
    out = {}
    for s in ROUGH:
        astray = sum(much * (4 * np.pi * T.index("COP", um)[0] * s / (1000 * um)) ** 2 for um, much in COLOURS.values())
        out[f"{s:g} nm"] = dict(astray=round(float(astray), 4), contrast=round(1 / (1 / contrast + astray / 2)))
        print("half mirror on a face with a roughness of %3g nm: %.1f %% of the light goes astray, checkerboard %d:1" % (s, 100 * astray, out[f"{s:g} nm"]["contrast"]))
    return out


def far(seen, word):
    """How far a way is from being sharp: mm that the rays of one point spread over on the screen, root mean square, straight ahead and 20 degrees aside."""
    x, y = seen.rows(word)
    got = []
    for deg in (0, 20):
        k = int(round(deg / seen.step))
        ok = np.abs(x[k]) < 1e5
        got.append(round(float(np.sqrt(x[k][ok].var() + y[k][ok].var())), 2) if ok.sum() > 20 else None)
    return got


def stamp():
    return hashlib.sha256(b"".join((HERE / f).read_bytes() for f in ("ghosts.py", "trace.py", "designs/%s.json" % DESIGN))).hexdigest()[:16]


def test():
    """Against a bench at the University of Central Florida, a folded path of a half mirror, a quarter-wave film and DBEF, 488 nm (README.md)."""
    dbef = dict(through=(0.892, 0.892 / 32.3), back=(0.05, 0.965), clean=None, third=False, apart=0.0, turned=0.0, stress=(0, 0), front=0.0, lens=0.0, rear=0.0, cover=0.0,
                screen=0.0, half=(0.5, 0.5))
    exact = Films(0.56, quarter=140.0, **dbef)                  # their quarter-wave films fit their laser
    right, found = ways(exact)
    straight = found["TTTTTTT"]
    by_hand = (0.892 / 32.3) / (0.892 * 0.965 * 0.5)
    print("light that goes straight through, against the right way: %.2f %% here, %.2f %% by hand, measured %.2f %% and %.2f %%" % (100 * straight, 100 * by_hand, 975 / 153.7, 4790 / 674))
    lens = Lens()
    y = np.linspace(-2, 2, 9)
    worst = 0
    for deg in (0, 10, 20, 30):
        _, a, ok = lens.land(RIGHT, 0 * y, y, 0 * y, 0 * y + np.tan(np.radians(deg)))
        b = [lens.line(RIGHT, v, np.tan(np.radians(deg)))[-1][1] for v in y]
        system, media, mirror = designs.arrays(lens.d)
        t = np.full(9, np.tan(np.radians(deg)))
        m = 1 / np.sqrt(1 + t * t)
        idx = np.array([np.full(9, T.index(q, 0.533)[0]) for q in media])
        high = y + FRONT * (t - np.tan(np.arcsin(np.sin(np.radians(deg)) / T.index("COP", 0.533)[0])))         # the glass before the lens moves each ray aside a little
        _, c, *_ = T.trace(system, 0 * y, high, 0 * t, t * m, m, idx, mirror)
        worst = max(worst, np.abs(a - b).max(), np.abs(a - c[0]).max() if deg == 0 else 0)
        print("  %2d deg: lands at %.4f mm, by the drawing's own sum %.4f, without the glasses %.4f" % (deg, a[4], b[4], c[0][4]))
    good = abs(straight - by_hand) < 2e-4 and 0.055 < straight < 0.075 and worst < 0.004
    print("good" if good else "WRONG", worst)
    return good


def draw(lens, seen, out):
    import matplotlib.pyplot as plt
    from scipy.ndimage import zoom
    from figures import AQUA, BLUE, HAIR, INK, ORANGE, PLASTIC, SOFT
    sys.path.insert(0, str(HERE.parents[1] / "gateware/sim"))
    import scene
    fig = plt.figure(figsize=(15.2, 4.6))
    ax = fig.add_axes((0.0, 0.0, 0.30, 1.0))
    at, f = lens.relief + np.cumsum([0.0] + [q["thickness"] for q in lens.faces[:-1]]), lens.faces
    for i, j, c in ((1, 2, PLASTIC), (2, 3, PLASTIC), (4, 5, PLASTIC), (0, 1, "#b9cbe0"), (6, 7, "#b9cbe0")):
        r = max(f[i]["semi"], f[j]["semi"])
        y = np.linspace(-r, r, 201)
        a, b = at[i] + designs.face(f[i], y), at[j] + designs.face(f[j], y)
        ax.fill(np.r_[a, b[::-1]], np.r_[y, y[::-1]], facecolor=c, edgecolor="#8393a6", lw=0.8, zorder=2)
    for i, c, w in ((1, ORANGE, 3.2), (3, ORANGE, 3.2), (2, SOFT, 2.0)):
        y = np.linspace(-f[i]["semi"], f[i]["semi"], 101)
        ax.plot(at[i] + designs.face(f[i], y), y, color=c, lw=w, zorder=4, solid_capstyle="butt")
    ax.plot([at[7] + 0.5] * 2, [-lens.width, lens.width], color=INK, lw=4, solid_capstyle="butt", zorder=5)
    for word, c in (("TTTTTTT", AQUA), (RIGHT, BLUE)):
        for y in (-2.5, 0, 2.5):
            p = lens.line(word, y, np.tan(np.radians(12)))
            if p is not None:
                ax.plot(p[:, 0], p[:, 1], color=c, lw=1.5, zorder=6)
    say = lambda text, x, y, tx, ty, **k: ax.annotate(text, (x, y), (tx, ty), fontsize=10, color=INK, ha=k.get("ha", "center"), va="center", arrowprops=dict(arrowstyle="-", color=SOFT, lw=0.8), zorder=8)
    say("front films", at[1], 15, 12, 20.5)
    say("half mirror", at[2] - 2.4, 15.3, 24, 24.0)
    say("rear films", at[3], 13, 35, 20.5)
    ax.text(at[7] + 1.3, 0, "screen", rotation=90, va="center", fontsize=10, color=SOFT)
    ax.text(0.0, -6.2, "eye", fontsize=10, color=SOFT, ha="center")
    ax.plot([0, 0], [2.6, 5], color=INK, lw=3), ax.plot([0, 0], [-2.6, -5], color=INK, lw=3)
    ax.text(20, -22.0, "the right way", color=BLUE, fontsize=10.5, fontweight="bold", ha="center")
    ax.text(20, -25.0, "straight through, which the films must stop", color=AQUA, fontsize=10.5, fontweight="bold", ha="center")
    ax.set(xlim=(-2, 42), ylim=(-26.5, 26.5), aspect="equal")
    ax.axis("off")
    a, e = np.meshgrid(np.arange(-34, 34.01, 0.1), np.arange(-22, 22.01, 0.1))
    f15 = 15.3
    few = (slice(None, None, 8), slice(None, None, 8))          # the wrong ways are blurred: fewer directions are enough

    def shines(x, y):
        """The screen's picture: the made-up field at night, and a lamp at the edge of the wood."""
        across, up = np.degrees(np.arctan(x / f15)), np.degrees(np.arctan(y / f15))
        light = scene.light(across, -up) / 100                  # the sky about half of what the screen can do, the wood a tenth of it
        light = np.where(np.hypot(across + 15, up - 1.5) < 0.6, 1.0, light)
        return np.where(on_screen(x, y), np.clip(light, 0, 1), 0)

    for k, (name, title) in enumerate((("as planned", "With the films as planned"), ("no rear films, as the lens was drawn up to model v0.15.4", "Without the rear films (model up to v0.15.4)"))):
        right, found = ways(Films(**CASES[name]))
        angle = np.hypot(np.tan(np.radians(a)), np.tan(np.radians(e)))
        high = np.interp(np.degrees(np.arctan(angle)), seen.angles, seen.rows(RIGHT)[1].mean(1), right=99.0)
        picture = shines(high * np.tan(np.radians(a)) / np.maximum(angle, 1e-9), high * np.tan(np.radians(e)) / np.maximum(angle, 1e-9))
        veil = sum(v * seen.look(w, shines, a[few], e[few]) for w, v in list(found.items())[:14])
        picture = picture + zoom(veil, [m / n for m, n in zip(a.shape, veil.shape)], order=1)
        ax = fig.add_axes((0.325 + 0.34 * k, 0.03, 0.33, 0.86))
        ax.imshow(np.clip(picture / max(1.0, np.quantile(picture, 0.999)), 0, 1) ** (1 / 2.2), cmap="gray", origin="lower", extent=(-34, 34, -22, 22), vmin=0, vmax=1, interpolation="bilinear")
        ax.set_title(title, fontsize=12.5, fontweight="bold", loc="left")
        ax.axis("off")
    fig.savefig(PICTURE, dpi=150, pil_kwargs={"optimize": True})
    print("wrote", PICTURE.name, PICTURE.stat().st_size)


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(0 if test() else 1)
    if "--check" in sys.argv:
        same = json.loads(OUT.read_text())["of"] == stamp()
        print("results/ghosts.json", "belongs to the design" if same else "is OLDER than the design or the program: run ghosts.py")
        sys.exit(0 if same else 1)
    lens = Lens()
    seen = Seen(lens)
    rows = table(seen)
    strongest = {w: dict(share=v, spread_mm=far(seen, w)) for w, v in rows["as planned"]["ways"].items()}
    OUT.write_text(json.dumps(dict(of=stamp(), design=DESIGN, planned={k: v for k, v in PLAN.items()}, cases=rows, rough_mirror=rough(rows["as planned"]["contrast"]), strongest=strongest), indent=1) + "\n")
    draw(lens, seen, rows)
