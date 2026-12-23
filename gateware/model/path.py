"""The picture path calculated without rounding, step by step the same as the FPGA's. What the simulation draws is measured against it."""
import numpy as np

import goggle as g
import tables


def corrected(raw, black=tables.START["BLACK"], hot=tables.START["HOT"], smooth=0, gain=256):
    """Camera picture of 2162 x 3840 values as brightness on the screen, 0 to 255, 2160 x 3200."""
    x = np.maximum(raw.astype(np.float32) - black, 0)
    n = np.maximum(np.maximum(x[:, :-4], x[:, 1:-3]), np.maximum(x[:, 3:-1], x[:, 4:]))
    mid = x[:, 2:-2]
    x[:, 2:-2] = np.where(mid > n + np.floor(n / 4) + hot, n, mid)
    s = smooth / 256
    x = x[1:-1] + s * (x[:-2] + x[2:] - 2 * x[1:-1])
    edge = (g.CAM_ALL - g.CAM_COLS) // 2
    x = x[:, edge:-edge] + s * (x[:, edge - 1:-edge - 1] + x[:, edge + 1:-edge + 1] - 2 * x[:, edge:-edge])
    return tables.brightness(np.minimum(x * gain / 256, 4095)).astype(np.float32)


def spread(px, last, plateau=tables.START["PLATEAU"], even=tables.START["EVEN"]):
    """What rtl/thermal/agc.sv makes of a thermal picture after it has seen `last`, in whole numbers."""
    lo, span = int(last.min()), int(last.max()) - int(last.min())
    sh = next(s for s in range(7) if span >> s < 1024)
    bins = lambda p: np.clip((p.astype(np.int64) - lo) >> sh, 0, 1023) * (p >= lo)
    count = np.minimum(np.bincount(bins(last).ravel(), minlength=1024), plateau) + even * (np.arange(1024) <= span >> sh)
    table = np.minimum(np.cumsum(count) * ((255 << 20) // count.sum()) >> 20, 255)
    return table[bins(px)].astype(np.float32)


def cubic(picture, u, v):
    """Interpolates between 4 x 4 pixels (Catmull-Rom). Points too near the border come out as nan."""
    iu, iv = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    ok = (iu >= 1) & (iv >= 1) & (iu < picture.shape[1] - 2) & (iv < picture.shape[0] - 2)
    iu, iv, fu, fv = np.where(ok, iu, 1), np.where(ok, iv, 1), (u - iu).astype(np.float32), (v - iv).astype(np.float32)
    w = lambda f: (((-0.5 * f + 1) * f - 0.5) * f, (1.5 * f - 2.5) * f * f + 1, ((-1.5 * f + 2) * f + 0.5) * f, (0.5 * f - 0.5) * f * f)
    wu, wv = w(fu), w(fv)
    at, out = (iv - 1) * picture.shape[1] + iu - 1, 0
    flat = picture.ravel()
    for j in range(4):
        out = out + wv[j] * sum(wu[i] * flat[at + j * picture.shape[1] + i] for i in range(4))
    return np.where(ok, out, np.nan)


def between(nodes, x, y):
    """A table with a point every 64 pixels, in proportion between its points, counted from 0."""
    i, j = x >> 6, y >> 6
    fx, fy = (x & 63) / 64, (y & 63) / 64
    n = nodes / 256.0 - tables.BIAS
    return ((n[j, i] * (1 - fx) + n[j, i + 1] * fx) * (1 - fy) + (n[j + 1, i] * (1 - fx) + n[j + 1, i + 1] * fx) * fy).astype(np.float64)


def draw(unit, eye, camera, thermal, mode="heat", limit=200):
    """A screen, 1760 x 2560 x 3, from a corrected camera picture and a thermal picture of 8 bits. Also the camera places of every pixel."""
    k, n = np.mgrid[0:g.CAM_ROWS // 2, 0:g.CAM_COLS // 2]
    nu, nv = tables.heat_nodes(unit, eye)
    layer = np.nan_to_num(np.clip(cubic(thermal, between(nu, n, k), between(nv, n, k)), 0, 255)).astype(np.float32)
    if mode == "low-light":
        layer[:] = 0
    if mode == "outline":
        hot = np.round(layer) >= limit
        layer = 255 * ((hot != np.roll(hot, 1, 1)) | (hot != np.roll(hot, 1, 0))).astype(np.float32)
    y, x = np.mgrid[0:g.SCR_ROWS, 0:g.SCR_COLS]
    out, places = np.empty((g.SCR_ROWS, g.SCR_COLS, 3), np.float32), []
    table = tables.fusion_table(mode)
    lens = tables.lens_nodes(unit, eye)
    for c in range(3):
        u, v = between(lens[0][c], x, y), between(lens[1][c], x, y)
        light = np.clip(cubic(camera, u, v), 0, 255)
        hu, hv = (u - 1) / 2, (v - 1) / 2                                       # a sample of heat stands at column 2n + 1, row 2k + 1
        iu, iv = np.clip(np.floor(hu).astype(int), 0, layer.shape[1] - 2), np.clip(np.floor(hv).astype(int), 0, layer.shape[0] - 2)
        fu, fv = hu - iu, hv - iv
        t = (layer[iv, iu] * (1 - fu) + layer[iv, iu + 1] * fu) * (1 - fv) + (layer[iv + 1, iu] * (1 - fu) + layer[iv + 1, iu + 1] * fu) * fv
        t = np.clip(t, 0, 255)
        it = np.minimum(t.astype(int), 254)
        ft = t - it
        keep, add = table[c] & 255, table[c] >> 8
        out[..., c] = np.clip(light * (keep[it] * (1 - ft) + keep[it + 1] * ft) / 255 + add[it] * (1 - ft) + add[it + 1] * ft, 0, 255)
        places.append((u, v))
    return out, places
