"""The picture path calculated without rounding, step by step the same as the FPGA's. What the simulation draws is measured against it."""
import numpy as np

import goggle as g
import signs
import tables


def corrected(x, black=tables.START["BLACK"], smooth=0, gain=256, half=False):
    """Camera picture of 2162 x 3840 values, or half as many each way, as brightness on the screen, 0 to 255, 2160 x 3456. It may have fewer
    rows. Its bad pixels are mended already, and its noise taken out."""
    x = np.maximum(x.astype(np.float32) - black, 0)
    if half:
        x = np.repeat(np.repeat(x, 2, 0), 2, 1)[1:-1]
    s = smooth / 256
    x = x[1:-1] + s * (x[:-2] + x[2:] - 2 * x[1:-1])
    edge = g.CAM_SIDE
    x = x[:, edge:-edge] + s * (x[:, edge - 1:-edge - 1] + x[:, edge + 1:-edge + 1] - 2 * x[:, edge:-edge])
    return tables.brightness(np.minimum(x * gain / 256, 4095)).astype(np.float32)


def spread(px, last, plateau=tables.START["PLATEAU"], even=tables.START["EVEN"]):
    """What rtl/thermal/agc.sv and fade.sv make of a thermal picture after they have seen `last`, in whole numbers."""
    lo, span = int(last.min()), int(last.max()) - int(last.min())
    sh = next(s for s in range(7) if span >> s < 1024)
    bins = lambda p: np.minimum(np.maximum(p.astype(np.int64) - lo, 0) >> sh, 1023)
    each = g.CORE.cols * g.CORE.rows // last.size                               # of a small picture every pixel counts four times
    count = np.minimum(np.bincount(bins(last).ravel(), minlength=1024) * each, plateau) + even * (np.arange(1024) <= span >> sh)
    table = np.minimum((np.cumsum(count) >> 3) * ((255 << 17) // (count.sum() >> 3)) >> 17, 255)
    r, c = np.ogrid[0:px.shape[0], 0:px.shape[1]]
    f = np.minimum(np.minimum(np.minimum(r, px.shape[0] - 1 - r), np.minimum(c, px.shape[1] - 1 - c)) + 1, 8)
    return (table[bins(px)] * f >> 3).astype(np.float32)


def cubic(picture, u, v):
    """Interpolates between 4 x 4 pixels (Catmull-Rom). Rows above and below the picture are dark."""
    h, w = picture.shape
    p = np.zeros((h + 8, w + 8), np.float32)
    p[4:-4, 4:-4] = picture
    u, v = np.clip(u, -3, w + 1), np.clip(v, -3, h + 1)
    iu, iv = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = (u - iu).astype(np.float32), (v - iv).astype(np.float32)
    weights = lambda f: (((-0.5 * f + 1) * f - 0.5) * f, (1.5 * f - 2.5) * f * f + 1, ((-1.5 * f + 2) * f + 0.5) * f, (0.5 * f - 0.5) * f * f)
    wu, wv = weights(fu), weights(fv)
    at, flat, out = (iv + 3) * (w + 8) + iu + 3, p.ravel(), 0
    for j in range(4):
        out = out + wv[j] * sum(wu[i] * flat[at + j * (w + 8) + i] for i in range(4))
    return out


def between(nodes, x, y):
    """A table with a point every 64 pixels, in proportion between its points, counted from 0."""
    i, j = x >> 6, y >> 6
    fx, fy = (x & 63) / 64, (y & 63) / 64
    n = nodes / 256.0 - tables.BIAS
    return (n[j, i] * (1 - fx) + n[j, i + 1] * fx) * (1 - fy) + (n[j + 1, i] * (1 - fx) + n[j + 1, i + 1] * fx) * fy


def places(unit, eye):
    """Camera column and row of every screen pixel, for each colour, by the lens table."""
    y, x = np.mgrid[0:g.SCR_ROWS, 0:g.SCR_COLS]
    nu, nv = tables.lens_nodes(unit, eye)
    return [(between(nu[c], x, y), between(nv[c], x, y)) for c in range(3)]


def heat_places(unit, eye):
    """Thermal column and row of every sample of heat: one for every second camera row and column."""
    k, n = np.mgrid[0:unit.rows // 2, 0:g.CAM_COLS // 2]
    nu, nv = tables.heat_nodes(unit, eye)
    return between(nu, n, k), between(nv, n, k)


def heat_layer(unit, eye, thermal, outline=False, limit=tables.START["LIMIT"]):
    """The thermal picture, spread to 8 bits, laid over a camera's."""
    u, v = heat_places(unit, eye)
    iu, iv = np.floor(u), np.floor(v)
    inside = (iu > 0) & (iu < unit.core.cols - 2) & (iv > 0) & (iv < unit.core.rows - 2)
    layer = np.where(inside, np.clip(cubic(thermal, u, v), 0, 255), 0).astype(np.float32)
    if outline:
        hot = np.round(layer) >= limit
        layer = 255 * ((hot != np.roll(hot, 1, 1)) | (hot != np.roll(hot, 1, 0))).astype(np.float32)
    return layer


def heat_at(layer, u, v):
    """The heat at places in the camera's picture. Its samples stand on the odd columns and rows, counted from 0."""
    hu, hv = (u - 1) / 2, (v - 1) / 2
    iu, iv = np.clip(np.floor(hu).astype(int), 0, layer.shape[1] - 2), np.clip(np.floor(hv).astype(int), 0, layer.shape[0] - 2)
    fu, fv = hu - iu, hv - iv
    t = (layer[iv, iu] * (1 - fu) + layer[iv, iu + 1] * fu) * (1 - fv) + (layer[iv + 1, iu] * (1 - fu) + layer[iv + 1, iu + 1] * fu) * fv
    return np.clip(t, 0, 255)


def lit(colour, skip=0, blue=g.FIELD, eyepiece="custom"):
    """Pixels inside the round field, without the rows that are left out above and below. blue: degrees from the middle at which the blue light ends."""
    n = np.arange(g.SCR_COLS // 2)
    half = n < tables.lit(colour, np.arange(g.SCR_ROWS), blue, eyepiece)[:, None]
    half[:skip] = half[g.SCR_ROWS - skip:] = False
    return np.concatenate([half[:, ::-1], half], 1)


def draw(where, camera, layer, mode, eye=0, sign=None, bright=1, skip=0, blue=g.FIELD, eyepiece="custom"):
    """A screen, 1760 x 2560 x 3, from a corrected camera picture (None: the lens is covered) and the heat that lies over it, with the signs for the
    wearer if there are any. bright: what the screen is dimmed to. skip: rows that it leaves out above, and as many below."""
    out = np.empty((g.SCR_ROWS, g.SCR_COLS, 3), np.float32)
    for c, table in enumerate(tables.fusion_table(mode, bright)):
        light = 0 if camera is None else np.clip(cubic(camera, *where[c]), 0, 255)
        t = heat_at(layer, *where[c])
        it = np.minimum(t.astype(int), 254)
        ft = t - it
        keep, add = table & 255, table >> 8
        out[..., c] = np.clip(light * (keep[it] * (1 - ft) + keep[it + 1] * ft + 1) / 256 + add[it] * (1 - ft) + add[it + 1] * ft, 0, 255)
    if sign:
        signs.lay_over(out, *sign, eye)
    return out * np.stack([lit(c, skip, blue, eyepiece) for c in g.COLOURS], -1)


def look(screen, ax, ay, colour):
    """Brightness that the eye sees in directions ax, ay through the lens, looking straight ahead."""
    a = np.hypot(ax, ay)
    k = g.radius_of(a, colour) / np.maximum(a, 1e-9)
    u, v = ax * k + (g.SCR_COLS - 1) / 2, ay * k + (g.SCR_ROWS - 1) / 2
    ok = (u >= 0) & (v >= 0) & (u < g.SCR_COLS - 1) & (v < g.SCR_ROWS - 1) & (a <= g.FIELD)
    iu, iv = np.where(ok, u, 0).astype(int), np.where(ok, v, 0).astype(int)
    fu, fv = u - iu, v - iv
    p = screen[..., g.COLOURS.index(colour)].astype(np.float32)
    return ok * ((p[iv, iu] * (1 - fu) + p[iv, iu + 1] * fu) * (1 - fv) + (p[iv + 1, iu] * (1 - fu) + p[iv + 1, iu + 1] * fu) * fv)


def view(screen, per_degree=20, wide=36.0, high=24.5):
    """The same as a picture: a point at (x, y) degrees lands at ((x + wide) * per_degree, (y + high) * per_degree)."""
    fine = 2                                                                    # points to a pixel of the result, each way
    n = per_degree * fine
    ax, ay = np.meshgrid((np.arange(int(2 * wide * n)) + 0.5) / n - wide, (np.arange(int(2 * high * n)) + 0.5) / n - high)
    shape = ax.shape[0] // fine, fine, ax.shape[1] // fine, fine
    return np.stack([look(screen, ax, ay, c).reshape(shape).mean((1, 3)) for c in g.COLOURS], -1)
