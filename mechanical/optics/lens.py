"""The two lenses that are bought and tried for the low-light cameras, as their maker draws them: how large, how wide, how fine.

    python3 lens.py                 # prints the table

Both open to f/1.0, have an M16 x 0.5 thread and are sold under many names. They are not what those names say. The maker, YTOT, gives 8.45 mm
for the one that the shops call 6 mm (its number YT10153), and 5.1 mm for the one that they call 4 mm (YT10093), each to 5 %. Its sheets are among the
pictures of the offer https://www.aliexpress.us/item/3256808493002556.html, read on 2026-12-24. More angles for the short one are at
https://aico-lens.com/product/f1-0-m16-mount-super-starlight-cctv-lens-acof10093/, and for a twin of the long one, 8.42 mm, at
https://ja.vehviscam.com/1-1-8-8-42mm-8mp-4k-f1-0-ultra-starlight-m16-lens_p138.html. Nothing is measured yet.

A sheet gives the angles that a lens shows on sensors of several sizes. That says where on the sensor each direction lands. Between those points, and
from 33 degrees to the edge of our picture, the curve here goes on smoothly.
"""
from typing import NamedTuple

import numpy as np

PIXEL = 2.9e-3                          # mm, of the IMX585
HALF = (3840 * PIXEL / 2, 2160 * PIXEL / 2)     # half its picture, across and down
FIELD = 36.0                            # degrees from the middle to the edge of the eyepiece's round picture
HIGH = 25.1                             # degrees up and down that the 1760 rows of a screen show at most


class Lens(NamedTuple):
    name: str
    focal: float                        # mm
    circle: float                       # mm across: as large as its maker says the picture is, or None
    seen: tuple                         # half the size of a sensor, mm, and half the angle on it, degrees

    def bent(self):
        """How the size on the sensor falls behind that of a lens that keeps lines straight: 1 + a (angle / 36)^2 + b (angle / 36)^4."""
        r, a = np.array(self.seen).T
        straight = self.focal * np.tan(np.radians(a))
        return np.linalg.lstsq(np.stack([straight * (a / FIELD) ** 2, straight * (a / FIELD) ** 4], 1), r - straight, rcond=None)[0]

    def size(self, angle):
        """Where a direction lands, mm from the middle."""
        a, b = self.bent()
        return self.focal * np.tan(np.radians(angle)) * (1 + a * (angle / FIELD) ** 2 + b * (angle / FIELD) ** 4)

    def angle(self, size):
        """The direction that lands so many mm from the middle."""
        q = np.linspace(0, 45, 4501)
        return np.interp(size, self.size(q), q)

    def shorter(self, angle):
        return 1 - self.size(angle) / (self.focal * np.tan(np.radians(angle)))

    def fine(self, angle=0.0):
        """Pixels per degree along the picture's radius."""
        return (self.size(angle + 0.5) - self.size(angle - 0.5)) / PIXEL if angle else self.focal * np.radians(1) / PIXEL

    def picture(self):
        """How wide and how high the picture is, degrees: what the eyepiece, the screen and the sensor leave of it."""
        return tuple(2 * min(most, float(self.angle(h))) for most, h in zip((FIELD, HIGH), HALF))


LONG = Lens('8.45 mm, sold as "6 mm"', 8.45, 9.3, ((3.84, 57.1 / 2), (2.16, 30.4 / 2), (4.406, 66.3 / 2)))
SHORT = Lens('5.1 mm, sold as "4 mm"', 5.1, 9.2, ((3.84, 93.1 / 2), (2.16, 49.6 / 2), (4.406, 110.8 / 2), (3.6, 86.3 / 2), (2.025, 46.4 / 2), (4.1305, 101.8 / 2)))
LENSES = (LONG, SHORT)
TWIN = Lens("8.42 mm, the twin of the long one", 8.42, None, ((3.83, 57.1 / 2), (2.15, 30.2 / 2), (4.4, 67.2 / 2), (3.075, 44.5 / 2), (1.745, 24.2 / 2), (3.44, 50.5 / 2), (2.875, 41.3 / 2),
                                                        (1.62, 22.4 / 2), (3.295, 48.1 / 2)))


def table():
    for c in LENSES + (TWIN,):
        r, a = np.array(c.seen).T
        wide, high = c.picture()
        circle = f", its maker's circle ends {float(c.angle(c.circle / 2)):.1f} from the middle" if c.circle else ""
        print(f"{c.name}: shows {wide:.0f} x {high:.1f} degrees{circle}; draws {100 * c.shorter(high / 2):.0f} % shorter at the top edge, {100 * c.shorter(FIELD):.0f} % at 36 degrees, "
              f"{c.size(FIELD):.2f} mm from the middle; the curve misses the sheet by at most {1e3 * np.abs(c.size(a) - r).max():.0f} um")
        print("    pixels per degree by day, half as many at night: " + ", ".join(f"{c.fine(q):.0f} at {q}" for q in (0, 10, 20, 30, 36)))


if __name__ == "__main__":
    table()
