"""Trace stored designs in Optiland, repeat a set of rays in RayOptics, and score what the eye would see.

    python3 check.py <design> [<design> ...]

Nothing here comes from the search: the prescription is read from designs/<name>.json and built again in both programs.
Writes results/<name>.json. All tracing is backwards, from the eye's pupil to the display.

What is scored, for an eye with a 5 mm pupil (a dim screen at night):
  blur       how far the rays from one point of the view miss each other, root mean square radius, in arcminutes and pixels
  contrast   how much of a fine black and white pattern is left (geometric MTF times the diffraction limit)
  straight   the eye looks straight ahead and the point is off to the side
  gaze       the eye turns to look at the point, which moves its pupil sideways (it turns about a point 10 mm behind)
Red, green and blue are each centred before they are added, because the processor warps each colour on its own; the colour
spread inside each one stays as blur. The screen stands where the focus ring would bring it: see focused().
"""
import json
import os
import sys
import tempfile

import numpy as np

import designs
import ring
import trace as T

HERE = os.path.dirname(os.path.abspath(__file__))
# OLED primaries as three wavelengths each (estimated 30-50 nm wide), and their share of the brightness of white
PRIMARY = {"blue": ((0.448, 0.462, 0.478), 0.10), "green": ((0.512, 0.533, 0.556), 0.66), "red": ((0.602, 0.618, 0.636), 0.24)}
EYE, TURN = 5.0, 10.0                                           # eye pupil and pupil to centre of rotation, mm


def around(q):
    """The same surface written around its best-fit parabola: radius, conic and the terms from r^2 to r^10.

    Both programs look for the surface starting from the base shape, so the base has to lie close to it."""
    coef = [0.0, q["a4"], q["a6"], q["a8"], q["a10"]]
    if not any(coef):
        return q["radius"] or np.inf, q["conic"], coef
    assert q["conic"] == -1.0
    r = np.linspace(0, q["semi"], 50)
    z = designs.shape(q, r)
    c = 2 * (z @ r**2) / (r**2 @ r**2)
    coef[0] = ((1 / q["radius"] if q["radius"] else 0.0) - c) / 2
    return 1 / c, -1.0, coef


def optiland(d):
    from optiland.optic import Optic
    o = Optic()
    o.add_surface(index=0, thickness=np.inf)
    o.add_surface(index=1, thickness=d["eye_relief"], is_stop=True)
    for i, (j, t, medium, mirror) in enumerate(designs.steps(d)):
        q = d["surfaces"][j]
        kw = dict(material="mirror") if mirror else dict(material=T.material(medium)) if medium != "AIR" else {}
        radius, conic, coef = around(q)
        if any(coef):
            kw.update(surface_type="even_asphere", coefficients=coef)
        o.add_surface(index=i + 2, radius=radius, conic=conic, thickness=t, **kw)
    o.add_surface(index=i + 3)
    o.set_aperture("EPD", d["pupil"])
    o.set_field_type("angle")
    o.add_field(y=0)
    o.add_field(y=d["edge_deg"])
    for w in sorted({w for ws, _ in PRIMARY.values() for w in ws}):
        o.add_wavelength(w, is_primary=w == 0.533)
    return o


def pupil(n=9):
    """Points spread evenly over a unit disc, in rings, so every point carries the same light."""
    pts = [(0.0, 0.0)]
    for r in range(1, n):
        k = 6 * r
        pts += [(r / (n - 0.5) * np.cos(2 * np.pi * j / k), r / (n - 0.5) * np.sin(2 * np.pi * j / k)) for j in range(k)]
    return np.array(pts)


class Tracer:
    """Rays through the Optiland model for any view angle and any place of the eye."""

    def __init__(self, d):
        self.d, self.o = d, optiland(d)
        s, self.media, self.mirrors = designs.arrays(d)
        self.clear = np.array([d["surfaces"][j]["semi"] for j, *_ in designs.steps(d)])

    def launch(self, x, y, ty, wave, tx=0.0):
        """Trace rays that start at x, y in the pupil plane with direction tangents tx, ty.

        Returns the landing points, mm, and which rays stay inside every lens."""
        from optiland.rays import RealRays
        x, y, tx, ty = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, y, tx, ty)))
        n = 1 / np.sqrt(1 + tx**2 + ty**2)
        r = RealRays(x - tx, y - ty, -np.ones_like(x), tx * n, ty * n, n, np.ones_like(x), np.full_like(x, wave))
        g = self.o.surface_group
        g.trace(r, skip=1)
        k = len(self.clear)                                     # the last k + 1 recorded surfaces are the lens and the display
        self.path = [np.asarray(v)[-k - 1:] for v in (g.x, g.y, g.z)]
        h = np.hypot(self.path[0][:-1], self.path[1][:-1])
        inside = np.all(h <= self.clear[:, None], 0) & np.isfinite(np.asarray(r.y))
        return np.asarray(r.x), np.asarray(r.y), inside


def diffraction(freq_mm, efl, eye, wave=0.55e-3):
    u = np.minimum(freq_mm * wave * efl / eye, 1.0)
    return 2 / np.pi * (np.arccos(u) - u * np.sqrt(1 - u * u))


def look(t, deg, shift=(0.0, 0.0), eye=EYE, freqs=(9.0, 18.0)):
    """Score one point of the view, deg off the axis, for an eye whose pupil is moved by shift."""
    p = pupil() * eye / 2 + np.array(shift)
    tan = np.tan(np.radians(deg))
    # degrees at the eye per mm on the display, across (sagittal) and along (tangential) the direction of view
    e = 0.05
    _, y1, _ = t.launch([shift[0]], [shift[1]], np.tan(np.radians(deg - e)), 0.533)
    _, y2, _ = t.launch([shift[0]], [shift[1]], np.tan(np.radians(deg + e)), 0.533)
    along = (y2[0] - y1[0]) / (2 * e)
    x3, _, _ = t.launch([shift[0]], [shift[1]], tan, 0.533, tx=np.tan(np.radians(e)))
    x4, y4, _ = t.launch([shift[0]], [shift[1]], tan, 0.533)
    across = (x3[0] - x4[0]) / (e * np.cos(np.radians(deg)))
    var, otf, light, mid = 0.0, np.zeros((len(freqs), 2), complex), 0.0, {}
    for name, (waves, share) in PRIMARY.items():
        xs, ys = [], []
        for w in waves:
            x, y, ok = t.launch(p[:, 0], p[:, 1], tan, w)
            xs.append(x[ok]), ys.append(y[ok])
            light += share * ok.mean() / 3
        x, y = np.concatenate(xs), np.concatenate(ys)
        if len(x) < 30:
            return None
        mid[name] = y.mean()
        u, v = (x - x.mean()) / across, (y - y.mean()) / along              # degrees at the eye
        var += share * (u**2 + v**2).mean()
        for i, f in enumerate(freqs):
            otf[i] += share * np.array([np.exp(2j * np.pi * f * v).mean(), np.exp(2j * np.pi * f * u).mean()])
    pix = t.d["pixel"]
    scale = np.sqrt(abs(along * across))
    lim = [diffraction(f / scale, t.d["efl"], eye) for f in freqs]
    return dict(view_deg=round(float(deg), 2), display_mm=round(float(y4[0]), 3),
                pixel_arcmin=round(60 * pix / scale, 2), blur_arcmin=round(60 * float(np.sqrt(var)), 2),
                blur_pixels=round(float(np.sqrt(var)) * scale / pix, 2), light=round(float(light), 2),
                contrast={"%g cycles/deg" % f: [round(float(abs(v)) * float(q), 2) for v in o]
                          for f, o, q in zip(freqs, otf, lim)},
                colour_split_pixels=round(abs(mid["red"] - mid["blue"]) / pix, 1))


def focused(d):
    """The same lens with its screen where 0, 10 and 20 degrees together are sharpest, as in tolerance.py, for an eye that looks straight ahead."""
    edge, steps = d["edge_deg"], np.linspace(-0.3, 0.3, 121)
    blur = sum(w * ring.blurs(d, 0, a, 0.0, steps) ** 2 for a, w in ((0, 2.0), (min(10.0, 0.5 * edge), 2.0), (min(20.0, 0.85 * edge), 1.4)))
    last = max(i for i, q in enumerate(d["surfaces"]) if "part" not in q)                   # after it comes the gap that the ring changes
    return dict(d, surfaces=[dict(q, thickness=q["thickness"] + (float(steps[np.argmin(blur)]) if i == last else 0)) for i, q in enumerate(d["surfaces"])])


def score(name, relief=None):
    d = designs.load(name)
    d = focused(dict(d, eye_relief=relief) if relief else d)
    t = Tracer(d)
    edge = d["edge_deg"]
    out = dict(design=name, eye_relief_mm=d["eye_relief"], eye_pupil_mm=EYE)
    x, y, _ = t.launch([0.0], [0.0], 0.001, 0.533)
    out["efl_mm"] = round(float(y[0] / 0.001), 3)
    out["length_mm"] = round(sum(q["thickness"] for q in d["surfaces"]), 2)
    out["lens_mass_g"], out["elements_g"] = designs.mass(d)
    out["lens_diameter_mm"] = round(2 * max(q["semi"] for q in d["surfaces"]), 1)
    grid = [edge * f for f in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    out["straight"] = [look(t, a) for a in grid]
    out["gaze"] = [look(t, a, shift=(0.0, TURN * np.sin(np.radians(a)))) for a in grid if a <= 25.5]
    out["eye_moved"] = [dict(moved_mm=m, centre=look(t, 0.0, shift=(0.0, m)), side=look(t, 0.6 * edge, shift=(0.0, -m)))
                        for m in (0, 1, 2, 3, 4)]
    # widest view that still gets half its light into an eye looking straight ahead
    ang = np.linspace(0, 60, 121)
    p = pupil(7) * EYE / 2
    lit = []
    for a in ang:
        _, y, ok = t.launch(p[:, 0], p[:, 1], np.tan(np.radians(a)), 0.533)
        lit.append((ok & (np.abs(y) <= d["display"][0] / 2)).mean())
    lit = np.array(lit)
    out["view_half_light_deg"] = round(2 * float(ang[np.argmax(lit < 0.5)]), 1) if (lit < 0.5).any() else None
    return out, t


def _offline_index_data():
    """RayOptics downloads refractiveindex.info when it is first imported. Point it at the copy inside Optiland instead."""
    import optiland.database as db
    src = os.path.dirname(db.__file__)
    folder = os.path.join(tempfile.gettempdir(), "rii-from-optiland")
    os.makedirs(folder, exist_ok=True)
    for link, target in (("catalog-nk.yml", "catalog-nk.yml"), ("data", "data-nk")):
        if not os.path.lexists(os.path.join(folder, link)):
            os.symlink(os.path.join(src, target), os.path.join(folder, link))
    os.environ.setdefault("refractiveindexinfodb", folder)


def second_program(t):
    """Trace a spread of rays in RayOptics as well; report the largest disagreement on the display."""
    _offline_index_data()
    from rayoptics.elem.profiles import EvenPolynomial
    from rayoptics.optical.opticalmodel import OpticalModel
    from rayoptics.raytr import raytrace
    from rayoptics.raytr.opticalspec import FieldSpec, PupilSpec, WvlSpec
    d = t.d
    worst, count = 0.0, 0
    for wave in (0.462, 0.533, 0.618):
        om = OpticalModel()
        sm, osp = om["seq_model"], om["optical_spec"]
        osp["pupil"] = PupilSpec(osp, key=["object", "epd"], value=d["pupil"])
        osp["fov"] = FieldSpec(osp, key=["object", "angle"], value=d["edge_deg"], flds=[0.0, 1.0], is_relative=True)
        osp["wvls"] = WvlSpec([(wave * 1000, 1.0)], ref_wl=0)
        om.radius_mode = False
        sm.do_apertures = False
        sm.gaps[0].thi = 1e10
        sm.add_surface([0.0, d["eye_relief"]])
        sm.set_stop()
        for j, thick, medium, mirror in designs.steps(d):
            q = d["surfaces"][j]
            radius, conic, coef = around(q)
            c = 1 / radius
            sm.add_surface([c, thick, "REFL"] if mirror else [c, thick] if medium == "AIR" else
                           [c, thick, float(T.index(medium, [wave])[0])])
            if any(coef):
                sm.ifcs[sm.cur_surface].profile = EvenPolynomial(c=c, cc=conic, coefs=coef)
        om.update_model()
        for frac in (0.0, 0.5, 1.0):
            a = np.radians(d["edge_deg"] * frac)
            for px, py in ((0, 0), (0, 2.5), (0, -2.5), (2.5, 0), (1.5, 3.0)):
                ray = raytrace.trace_raw(sm.path(wl=wave * 1000, start=1), np.array([px, py, 0.0]),
                                         np.array([0.0, np.sin(a), np.cos(a)]), wave * 1000)[0][-1][0]
                x, y, _ = t.launch([px], [py], np.tan(a), wave)
                worst, count = max(worst, np.hypot(x[0] - ray[0], y[0] - ray[1])), count + 1
    return dict(program="RayOptics", rays=count, largest_difference_um=round(float(worst) * 1000, 4))


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    for arg in sys.argv[1:]:                                    # name, or name@20 for another eye relief
        name, _, relief = arg.partition("@")
        r, t = score(name, float(relief) if relief else None)
        if not relief:
            r["cross_check"] = second_program(t)
        json.dump(r, open(os.path.join(HERE, "results", arg.replace("@", "-at-") + ".json"), "w"), indent=1)
        print("%s  relief %.0f  EFL %.2f  length %.1f  lens %.0f mm, %.0f g  view with half light %s deg  %s" % (
            arg, r["eye_relief_mm"], r["efl_mm"], r["length_mm"], r["lens_diameter_mm"], r["lens_mass_g"],
            r["view_half_light_deg"], r.get("cross_check", "")))
        for key in ("straight", "gaze"):
            for q in r[key]:
                print("  %-8s" % key, q if q is None else "%5.1f deg  y %6.2f mm  pixel %.2f'  blur %.2f' = %.2f px  light %.2f  contrast %s  colours %.1f px" % (
                    q["view_deg"], q["display_mm"], q["pixel_arcmin"], q["blur_arcmin"], q["blur_pixels"], q["light"],
                    list(q["contrast"].values()), q["colour_split_pixels"]))
        for q in r["eye_moved"]:
            print("  moved %d mm: centre %s px, side %s px" % (q["moved_mm"], q["centre"] and q["centre"]["blur_pixels"], q["side"] and (q["side"]["blur_pixels"], q["side"]["light"])))
