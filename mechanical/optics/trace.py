"""A small ray tracer for centred systems, fast enough to search lens shapes.

It traces many copies of a system at once (one per row), so a full Jacobian costs about as much as one ordinary trace.
Everything runs backwards, from the eye's pupil to the display, in millimetres. Results are checked in Optiland and
RayOptics by check.py; this file is only the search engine.

A system is a list of surfaces. Surface i has curvature c, conic k, aspheric terms a (in mm of sag at the reference
radius R0 for r^4, r^6, r^8, r^10), the distance t to the next surface, and the medium after it.
"""
import numpy as np

R0 = 12.0                       # reference radius of the aspheric terms, mm
# blue, both edges of the green band, and red, um. The processor can shift whole colours, so only the spread inside green counts
WAVES = np.array([0.462, 0.512, 0.556, 0.618])
W_WAVE = np.array([0.15, 0.50, 0.50, 0.35])
GREEN = (1, 2)

# Plastics from refractiveindex.info (Sultanova 2009) and glasses from the makers' catalogues, both as shipped with Optiland,
# so the search and the check use the same numbers.
PLASTIC = {"COP": ("ZeonexE48R", "Sultanova"), "PMMA": ("poly(methyl_methacrylate)", "Sultanova"),
           "PC": ("polycarbonate", "Sultanova"), "PS": ("polystyren", "Sultanova")}
DENSITY = {"COP": 1.01, "PMMA": 1.19, "PC": 1.20, "PS": 1.05}


def material(name):
    """The Optiland material for a short name: COP, PMMA, PC, PS or a glass written maker:name, for example ohara:S-LAL18."""
    from optiland.materials import Material
    if name in PLASTIC:
        return Material(PLASTIC[name][0], reference=PLASTIC[name][1])
    maker, glass = name.split(":")
    return Material(glass, reference=maker)


def index(name, wl=WAVES):
    wl = np.atleast_1d(np.asarray(wl, float))
    if name == "AIR":
        return np.ones_like(wl)
    m = material(name)
    return np.array([float(np.squeeze(m.n(w))) for w in wl])


def sag(r2, c, k, a):
    """Sag and dz/d(r^2) of a conic with even terms r^4 to r^10."""
    q = np.sqrt(np.maximum(1 - (1 + k) * c * c * r2, 1e-6))
    z = c * r2 / (1 + q)
    dz = c / (2 * q)
    u = r2 / R0**2
    z = z + u * u * (a[0] + u * (a[1] + u * (a[2] + u * a[3])))
    dz = dz + u * (2 * a[0] + u * (3 * a[1] + u * (4 * a[2] + u * 5 * a[3]))) / R0**2
    return z, dz


def _lean(x, y, z, u, v, back=False):
    """Rotate vectors by u about the y axis and v about the x axis (or back)."""
    cu, su, cv, sv = np.cos(u), np.sin(u), np.cos(v), np.sin(v)
    if back:
        y, z = cv * y + sv * z, -sv * y + cv * z
        return cu * x + su * z, y, -su * x + cu * z
    x, z = cu * x - su * z, su * x + cu * z
    return x, cv * y - sv * z, sv * y + cv * z


def trace(sys, x, y, l, m, n, n_index, mirror=(), keep=False):
    """Trace rays through sys. sys arrays have shape (copies, surfaces[, 4]); rays (rays,). n_index: (surfaces + 1, rays).

    Rays start in the plane z = 0 of the pupil; sys['t0'] is the distance from there to the first surface vertex.
    Returns the position in the last surface's plane, the direction, how badly it went, and with keep the height on every surface
    (keep="places": x and y there).
    sys may also hold 'shift' and 'tilt', shape (copies, surfaces, 2): how far each surface sits off the axis in x and y, mm,
    and how far it leans in x and y, radians, about its own vertex.
    """
    shift, tilt = sys.get("shift"), sys.get("tilt")
    c, k, a, t, t0 = sys["c"], sys["k"], sys["a"], sys["t"], sys["t0"]
    copies, surfaces = c.shape
    one = np.ones((copies, 1))
    x, y, l, m, n = (one * v for v in (x, y, l, m, n))
    z = -t0[:, None] * np.ones_like(x)
    heights, bad = [], np.zeros_like(x)
    sign = 1.0
    for i in range(surfaces):
        ci, ki, ai = c[:, i:i + 1], k[:, i:i + 1], [a[:, i:i + 1, j] for j in range(4)]
        if shift is not None:                                   # into the frame of the displaced surface
            x, y = x - shift[:, i:i + 1, 0], y - shift[:, i:i + 1, 1]
            u, v = tilt[:, i:i + 1, 0], tilt[:, i:i + 1, 1]
            (x, y, z), (l, m, n) = _lean(x, y, z, u, v), _lean(l, m, n, u, v)
        s = -z / n                                              # to the vertex plane, then Newton on the surface
        for _ in range(5):
            xs, ys = x + s * l, y + s * m
            sg, d = sag(xs * xs + ys * ys, ci, ki, ai)
            f = z + s * n - sg
            s = s - f / (n - 2 * d * (xs * l + ys * m))
        x, y = x + s * l, y + s * m
        r2 = x * x + y * y
        zs, d = sag(r2, ci, ki, ai)
        bad += np.abs(z + s * n - zs)
        nx, ny, nz = -2 * d * x, -2 * d * y, np.ones_like(x)
        g = 1 / np.sqrt(nx * nx + ny * ny + 1)
        nx, ny, nz = nx * g, ny * g, nz * g
        cosi = l * nx + m * ny + n * nz
        if i in mirror:
            l, m, n = l - 2 * cosi * nx, m - 2 * cosi * ny, n - 2 * cosi * nz
            sign = -sign
        else:
            mu = n_index[i] / n_index[i + 1]
            root = 1 - mu * mu * (1 - cosi * cosi)
            bad += np.maximum(-root, 0) * 100
            cost = np.sqrt(np.maximum(root, 1e-6)) * np.sign(cosi)
            q = cost - mu * cosi
            l, m, n = mu * l + q * nx, mu * m + q * ny, mu * n + q * nz
        if keep:
            heights.append((x, y) if keep == "places" else np.sqrt(r2))
        z = zs
        if shift is not None:
            (x, y, z), (l, m, n) = _lean(x, y, z, u, v, back=True), _lean(l, m, n, u, v, back=True)
            x, y = x + shift[:, i:i + 1, 0], y + shift[:, i:i + 1, 1]
        z = z - t[:, i:i + 1]
    s = -z / n
    return x + s * l, y + s * m, (l, m, n), bad, heights
