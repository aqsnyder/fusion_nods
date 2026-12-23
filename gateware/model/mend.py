"""Bad pixels of a camera, in the same whole numbers as rtl/correct/mend.sv, and the list of them that the FPGA wants."""
import numpy as np


def words(bad):
    """Table for the pixels marked in `bad`, a picture of the camera's size with the row above and the one below it."""
    r, c = np.nonzero(bad)
    where = r.astype(np.int64) << 14 | (c >> 2) << 4
    groups, at = np.unique(where, return_inverse=True)
    which = np.zeros(len(groups), np.int64)
    np.bitwise_or.at(which, at, 1 << (c & 3))
    assert len(groups) < 1024, f"{len(groups)} groups with bad pixels, there is room for 1023"
    return np.append(groups | which, 0xfff << 14)


def mend(raw, black, hot, bad=None):
    """Listed pixels take the mean of the nearest good neighbours in the row, up to two away. Then single pixels that stand out by a
    quarter and `hot` steps are taken down to their brightest neighbour."""
    h, w = raw.shape
    x = np.zeros((h, w + 4), np.int32)
    x[:, 2:-2] = raw
    if bad is not None and bad.any():
        m = np.ones((h, w + 4), bool)
        m[:, 2:-2] = bad
        r, c = np.nonzero(bad)
        c = c + 2
        left, right = np.where(m[r, c - 1], x[r, c - 2], x[r, c - 1]), np.where(m[r, c + 1], x[r, c + 2], x[r, c + 1])
        no_left, no_right = m[r, c - 1] & m[r, c - 2], m[r, c + 1] & m[r, c + 2]
        x[r, c] = np.where(no_left & no_right, x[r, c], np.where(no_left, right, np.where(no_right, left, left + right >> 1)))
    near = np.maximum(np.maximum(np.maximum(x[:, :-4], x[:, 1:-3]), np.maximum(x[:, 3:-1], x[:, 4:])), black)
    mid = x[:, 2:-2]
    return np.where(mid > near + (near - black >> 2) + hot, near, mid).astype(np.uint16)
