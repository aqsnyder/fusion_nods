"""Radio waves in a box of cells: Maxwell's equations, stepped forward in time (finite differences on Yee's grid).

A Box has cells of one size, or small ones in one place that grow from there. Each may be metal, or stuff that lets waves in and warms up in them, such as
a head. On top of that single edges of the grid may be wires, carry a capacitor, or be the place where a transmitter feeds in. The box ends in a skin that
swallows the waves which come to it: the convolutional perfectly matched layer of Roden and Gedney (Microwave and Optical Technology Letters 27, 2000).

Lengths are in metres here. H is kept times the impedance of empty space, so that E and H have the same unit, V/m.
"""
import numpy as np
from numba import njit, prange

C, EPS, ETA = 299792458.0, 8.8541878e-12, 376.730313
SKIN = 8                        # cells of the skin on every side
LEAK = 0.005                    # S/m, how fast the skin forgets what stands still in it. Ten times as much disturbs a plain wave below 100 MHz
GROWS = 1.4                     # how much wider a cell may be than the one before it
BAND = 2.4e9                    # Hz, above it the pulse holds less than a millionth
AROUND = ((1, 2), (2, 0), (0, 1))


@njit(parallel=True, fastmath=True, cache=True)
def electric(e, h, m, a, b, psi, pb, pc, skin, qx, qy, qz):
    """Half a step: the magnetic field changes the electric one. m tells for each edge which row of a and b is its stuff; q are 1 / m from one place of H to the next."""
    _, nx, ny, nz = e.shape
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            hx, hy, hz = h[0, i, j], h[1, i, j], h[2, i, j]
            hxj, hzj, hyi, hzi = h[0, i, j - 1], h[2, i, j - 1], h[1, i - 1, j], h[2, i - 1, j]
            ex, ey, ez, mx, my, mz = e[0, i, j], e[1, i, j], e[2, i, j], m[0, i, j], m[1, i, j], m[2, i, j]
            x, y = qx[i], qy[j]
            for k in range(1, nz - 1):                                                  # one loop for each is more than twice as fast as one for all
                ex[k] = a[mx[k]] * ex[k] + b[mx[k]] * (y * (hz[k] - hzj[k]) - qz[k] * (hy[k] - hy[k - 1]))
            for k in range(1, nz - 1):
                ey[k] = a[my[k]] * ey[k] + b[my[k]] * (qz[k] * (hx[k] - hx[k - 1]) - x * (hz[k] - hzi[k]))
            for k in range(1, nz - 1):
                ez[k] = a[mz[k]] * ez[k] + b[mz[k]] * (x * (hy[k] - hyi[k]) - y * (hx[k] - hxj[k]))
            if pc[0, i] != 0:
                p, q = psi[0, i, j], psi[1, i, j]
                for k in range(1, nz - 1):
                    p[k] = pb[0, i] * p[k] + pc[0, i] * x * (hz[k] - hzi[k])
                    q[k] = pb[0, i] * q[k] + pc[0, i] * x * (hy[k] - hyi[k])
                    ey[k] -= b[my[k]] * p[k]
                    ez[k] += b[mz[k]] * q[k]
            if pc[1, j] != 0:
                p, q = psi[2, i, j], psi[3, i, j]
                for k in range(1, nz - 1):
                    p[k] = pb[1, j] * p[k] + pc[1, j] * y * (hz[k] - hzj[k])
                    q[k] = pb[1, j] * q[k] + pc[1, j] * y * (hx[k] - hxj[k])
                    ex[k] += b[mx[k]] * p[k]
                    ez[k] -= b[mz[k]] * q[k]
            p, q = psi[4, i, j], psi[5, i, j]
            for low, high in ((1, skin + 1), (nz - skin - 1, nz - 1)):
                for k in range(low, high):
                    p[k] = pb[2, k] * p[k] + pc[2, k] * qz[k] * (hy[k] - hy[k - 1])
                    q[k] = pb[2, k] * q[k] + pc[2, k] * qz[k] * (hx[k] - hx[k - 1])
                    ex[k] -= b[mx[k]] * p[k]
                    ey[k] += b[my[k]] * q[k]


@njit(parallel=True, fastmath=True, cache=True)
def magnetic(e, h, s, psi, pb, pc, skin, qx, qy, qz):
    """The other half: the electric field changes the magnetic one. q are 1 / m from one node to the next."""
    _, nx, ny, nz = e.shape
    for i in prange(0, nx - 1):
        for j in range(0, ny - 1):
            ex, ey, ez = e[0, i, j], e[1, i, j], e[2, i, j]
            exj, ezj, eyi, ezi = e[0, i, j + 1], e[2, i, j + 1], e[1, i + 1, j], e[2, i + 1, j]
            hx, hy, hz = h[0, i, j], h[1, i, j], h[2, i, j]
            x, y = qx[i], qy[j]
            for k in range(0, nz - 1):
                hx[k] += s * (qz[k] * (ey[k + 1] - ey[k]) - y * (ezj[k] - ez[k]))
            for k in range(0, nz - 1):
                hy[k] += s * (x * (ezi[k] - ez[k]) - qz[k] * (ex[k + 1] - ex[k]))
            for k in range(0, nz - 1):
                hz[k] += s * (y * (exj[k] - ex[k]) - x * (eyi[k] - ey[k]))
            if pc[3, i] != 0:
                p, q = psi[6, i, j], psi[7, i, j]
                for k in range(0, nz - 1):
                    p[k] = pb[3, i] * p[k] + pc[3, i] * x * (ezi[k] - ez[k])
                    q[k] = pb[3, i] * q[k] + pc[3, i] * x * (eyi[k] - ey[k])
                    hy[k] += s * p[k]
                    hz[k] -= s * q[k]
            if pc[4, j] != 0:
                p, q = psi[8, i, j], psi[9, i, j]
                for k in range(0, nz - 1):
                    p[k] = pb[4, j] * p[k] + pc[4, j] * y * (ezj[k] - ez[k])
                    q[k] = pb[4, j] * q[k] + pc[4, j] * y * (exj[k] - ex[k])
                    hx[k] -= s * p[k]
                    hz[k] += s * q[k]
            p, q = psi[10, i, j], psi[11, i, j]
            for low, high in ((0, skin), (nz - skin - 1, nz - 1)):
                for k in range(low, high):
                    p[k] = pb[5, k] * p[k] + pc[5, k] * qz[k] * (ey[k + 1] - ey[k])
                    q[k] = pb[5, k] * q[k] + pc[5, k] * qz[k] * (ex[k + 1] - ex[k])
                    hx[k] += s * p[k]
                    hy[k] -= s * q[k]


@njit(parallel=True, fastmath=True, cache=True)
def hear(sums, field, turn, i0, j0, k0):
    """Adds the field of this moment to its spectrum: one sum for every frequency."""
    nf, nc, nx, ny, nz = sums.shape
    for f in prange(nf):
        for c in range(nc):
            for i in range(nx):
                for j in range(ny):
                    for k in range(nz):
                        sums[f, c, i, j, k] += turn[f] * field[c, i0 + i, j0 + j, k0 + k]


@njit(parallel=True, fastmath=True, cache=True)
def gather(field, one, two):
    """For each wave the sum of field[f, i, j] over a face, turned as the wave is there: one[wave, f, i] * two[wave, f, j]."""
    waves, nf, ni = one.shape
    out = np.zeros((waves, nf), np.complex128)
    for w in prange(waves):
        for f in range(nf):
            for i in range(ni):
                row = 0j
                for j in range(two.shape[2]):
                    row += field[f, i, j] * two[w, f, j]
                out[w, f] += row * one[w, f, i]
    return out


class Box:
    """Cells from the corner `low` to the corner `high` (metres), with `cell` as their edge, and room for the skin round them. near = (low, high, cell) asks for
    smaller cells between two other corners."""

    def __init__(self, low, high, cell, near=None):
        self.cell, self.at, (start, end, self.small) = cell, [], near or (low, high, cell)
        for n in range(3):
            nodes = start[n] + self.small * np.arange(int(np.ceil((end[n] - start[n]) / self.small - 1e-6)) + 1)
            below, above = [], []
            for widths, room in ((below, start[n] - low[n]), (above, high[n] - nodes[-1])):
                last = self.small
                while sum(widths) < room - 1e-9 or last < cell:
                    last = min(last * GROWS, cell)
                    widths.append(last)
                widths += [cell] * (SKIN + 1)
            self.at.append(np.concatenate([start[n] - np.cumsum(below)[::-1], nodes, nodes[-1] + np.cumsum(above)]))
        self.shape = tuple(len(a) for a in self.at)
        self.wide = [np.append(np.diff(a), cell) for a in self.at]                      # from each node to the next
        self.gap = [(w + np.roll(w, 1)) / 2 for w in self.wide]                         # and from the middle before it to the one behind it
        self.dt = 0.99 / C / np.sqrt(sum(1 / w.min() ** 2 for w in self.wide))
        self.metal = np.zeros(self.shape, bool)
        self.eps, self.sigma = np.ones(self.shape, np.float32), np.zeros(self.shape, np.float32)
        self.wire = np.zeros((3,) + self.shape, bool)          # single edges of metal
        self.farads, self.siemens = {}, {}                     # edge: capacitor, conductor across it
        self.ports = []                                        # two pieces of metal and what joins them: ({edge: +1 or -1, its way from the first to the second}, ohms)
        self.sheet = None                                      # a plain wave comes from here: the axis of its electric field, the axis it runs along, the plane's number

    def node(self, point):
        return tuple(int(np.argmin(np.abs(a - p))) for a, p in zip(self.at, point))

    def middle(self, edge):
        """Where the middle of an edge is."""
        axis, *at = edge
        return np.array([a[n] + (w[n] / 2 if k == axis else 0) for k, (a, w, n) in enumerate(zip(self.at, self.wide, at))])

    def span(self, edges):
        """The lengths of edges, all along one axis or not, and the areas that belong to them."""
        return np.array([[self.wide[axis][at[axis]], np.prod([self.gap[n][at[n]] for n in AROUND[axis]])] for axis, *at in edges]).T

    def lead(self, points):
        """A wire along these points: edges of the grid from node to node. Gives them in their order, each with its direction."""
        at, way = self.node(points[0]), []
        for p, q in zip(points[:-1], points[1:]):
            p, q = np.asarray(p, float), np.asarray(q, float)
            for t in np.linspace(0, 1, 2 + int(4 * np.linalg.norm(q - p) / self.small)):
                to = self.node(p + t * (q - p))
                for axis in range(3):
                    while at[axis] != to[axis]:
                        step = 1 if to[axis] > at[axis] else -1
                        edge = list(at)
                        edge[axis] = min(at[axis], at[axis] + step)
                        self.wire[(axis,) + tuple(edge)] = True
                        way.append(((axis,) + tuple(edge), step))
                        at = tuple(at[n] + (step if n == axis else 0) for n in range(3))
        return way

    def edges(self):
        """The stuff of every edge as a number into two short tables."""
        rows = []
        for axis, (u, v) in enumerate(AROUND):
            def mean(cells):                                                            # of the four cells round each edge, by their shares in its area
                for n in (u, v):
                    share = (self.wide[n] / 2 / self.gap[n]).astype(np.float32).reshape([-1 if k == n else 1 for k in range(3)])
                    cells = cells * share + np.roll(cells, 1, n) * (1 - share)
                return cells.round(3)
            eps, sigma = mean(self.eps), mean(self.sigma)
            metal = self.metal | np.roll(self.metal, 1, u)
            metal = metal | np.roll(metal, 1, v) | self.wire[axis]
            for edge, farad in self.farads.items():
                if edge[0] == axis:
                    long, area = self.span([edge])[:, 0]
                    eps[edge[1:]] += farad * long / area / EPS
            for edge, s in list(self.siemens.items()) + [(k, 1 / ohms / len(edges)) for edges, ohms in self.ports for k in edges]:
                if edge[0] == axis:
                    long, area = self.span([edge])[:, 0]
                    sigma[edge[1:]] += s * long / area
                    metal[edge[1:]] = False
            rows.append(np.where(metal, -1, eps.astype(np.complex64) + 1j * sigma))
        kinds, which = np.unique(np.stack(rows), return_inverse=True)
        loss = np.where(kinds.real > 0, kinds.imag * self.dt / (2 * EPS * np.maximum(kinds.real, 1)), 0)
        a = np.where(kinds.real > 0, (1 - loss) / (1 + loss), 0)
        b = np.where(kinds.real > 0, C * self.dt / np.maximum(kinds.real, 1) / (1 + loss), 0)
        return which.reshape((3,) + self.shape).astype(np.uint16), a.astype(np.float32), b.astype(np.float32)

    def skin(self):
        """What the skin does, layer by layer: for the three axes at the electric places, then at the magnetic ones."""
        most = 0.8 * 4 / (ETA * self.cell)
        b, c = np.zeros((6, max(self.shape)), np.float32), np.zeros((6, max(self.shape)), np.float32)
        for n in range(6):
            size, place = self.shape[n % 3], np.arange(self.shape[n % 3]) + (0.5 if n > 2 else 0)
            deep = np.clip(np.maximum(SKIN - place, place - (size - 1 - SKIN)) / SKIN, 0, 1)
            sigma, alpha = most * deep ** 3, LEAK * (1 - deep)
            decay = np.exp(-(sigma + alpha) * self.dt / EPS)
            b[n, :size] = decay
            c[n, :size] = np.where(deep > 0, sigma / (sigma + alpha + 1e-30) * (decay - 1), 0)
        return b, c

    def run(self, pulse, seconds, frequencies, drive=None, hears=(), quiet=1e-4):
        """Lets the waves run. The pulse (volts at a time) comes from a source in line with the ohms of port number `drive`, or as volts per metre from the
        sheet. Gives for each frequency, for one volt or one volt per metre of the pulse, the volts at the ports and the fields E and H in the boxes `hears`
        (low, high). Stops when the last fifth of the time has brought less than `quiet` of the most."""
        m, a, b = self.edges()
        pb, pc = self.skin()
        e, h, psi = (np.zeros((n,) + self.shape, np.float32) for n in (3, 3, 12))
        e += 1e-20                                                                      # far less than counts, but no number gets so small that the processor stumbles over it
        s, steps, omega = np.float32(C * self.dt), int(seconds / self.dt), 2j * np.pi * np.asarray(frequencies)
        along_e, along_h = ([(1 / w).astype(np.float32) for w in widths] for widths in (self.gap, self.wide))
        sums = [np.zeros((len(omega), 3) + tuple(np.subtract(high, low)), np.complex64) for low, high in hears for _ in (0, 1)]
        every = max(1, int(1 / (max(frequencies) + BAND) / self.dt))                    # as rarely as nothing of the pulse can be taken for something else
        ports = []
        for edges, ohms in self.ports:
            at, way, (long, area) = tuple(np.array(list(edges)).T), np.array(list(edges.values())), self.span(edges)
            ports.append((at, (way * long / len(way)).astype(np.float32), way * b[m[at]] * ETA / ohms / len(way) / area))
        given, heard = np.zeros(steps), np.zeros((steps, len(ports)))
        for n in range(steps):
            magnetic(e, h, s, psi, pb, pc, SKIN, *along_h)
            electric(e, h, m, a, b, psi, pb, pc, SKIN, *along_e)
            given[n] = volts = pulse((n + 0.5) * self.dt)
            if drive is not None:
                at, _, feeds = ports[drive]
                e[at] += (feeds * volts).astype(np.float32)
            if self.sheet:                                                              # a sheet of current sends a plain wave to both sides
                axis, along, at = self.sheet
                plane = [axis] + [slice(1, -1)] * 3
                plane[1 + along] = at
                e[tuple(plane)] += b[m[tuple(plane)]] * np.float32(2 * volts / self.gap[along][at])
            for i, (at, tells, _) in enumerate(ports):
                heard[n, i] = np.sum(e[at] * tells)
            if n % every == 0:
                for i, (low, high) in enumerate(hears):
                    hear(sums[2 * i], e, np.exp(-omega * (n + 1) * self.dt).astype(np.complex64) * every * self.dt, *low)
                    hear(sums[2 * i + 1], h, np.exp(-omega * (n + 0.5) * self.dt).astype(np.complex64) * every * self.dt, *low)
            if ports and n % 200 == 199 and n * self.dt > seconds / 5:
                last = np.abs(heard[4 * n // 5:n + 1]).max(axis=0) / (np.abs(heard[:n + 1]).max(axis=0) + 1e-30)
                if last.max() < quiet:
                    break
        time = np.arange(1, n + 2) * self.dt
        turn = np.exp(-omega[:, None] * time[None, :]) * self.dt
        given = turn @ given[:n + 1] * np.exp(omega * self.dt / 2)                      # the source is half a step earlier
        return {"volts": turn @ heard[:n + 1] / given[:, None], "fields": [x / given[:, None, None, None, None] for x in sums], "steps": n + 1}

    def network(self, pulse, seconds, frequencies, **more):
        """Drives each port in turn. Gives the impedances between them, one matrix for each frequency: the ports' own ohms are not in them."""
        return self.impedances([self.run(pulse, seconds, frequencies, drive=n, **more) for n in range(len(self.ports))])

    def impedances(self, runs):
        """The same from runs in which one port after the other was driven."""
        ohms, volts = np.array([x for _, x in self.ports]), np.stack([r["volts"] for r in runs], axis=2)
        amperes = (np.eye(len(ohms)) - volts) / ohms[:, None]                           # into the metal, at each port's first side
        return volts @ np.linalg.inv(amperes)

    def open(self, impedances, volts):
        """The volts that a wave makes at the ports if nothing joins them, from those at the ports with their ohms."""
        ohms = np.array([x for _, x in self.ports])
        return volts + np.einsum("fij,...fj->...fi", impedances, volts / ohms)

    def shell(self):
        """Six faces round everything but the skin, as boxes to hear in: each with the layer of nodes before it."""
        low, high, faces = np.full(3, SKIN + 3), np.array(self.shape) - SKIN - 4, []
        for axis in range(3):
            for face in (low[axis], high[axis]):
                start, end = low.copy(), high + 1
                start[axis], end[axis] = face - 1, face + 1
                faces.append((tuple(start), tuple(end)))
        return faces

    def arriving(self, run, port, frequencies, ways, fields):
        """The volts that plain waves of 1 V/m bring to a port with its ohms, one way (its unit vector) and one direction of the electric field for each, in step
        with the wave at the place 0, 0, 0. No wave runs for it. What a port sends out on a way while it is driven, it also gets from there (Lorentz's
        reciprocity), so it takes the run in which it was driven, heard on the shell."""
        ways, fields = np.asarray(ways, float), np.asarray(fields, float)
        magnets, volts = np.cross(ways, fields), 0
        turn = -2j * np.pi * np.asarray(frequencies)[None, :, None] / C
        for n, (low, high) in enumerate(self.shell()):
            axis = n // 2
            u, v = AROUND[axis]
            e, h = (np.transpose(x, (0, 1, 2 + axis, 2 + u, 2 + v)) for x in run["fields"][2 * n:2 * n + 2])
            e, h = e[:, :, 1], (h[:, :, 0] + h[:, :, 1]) / 2
            nodes, halves = [], []
            for k in (u, v):                                                            # the wave's phase at the nodes and between them, times the length that belongs to each
                place, wide = self.at[k][low[k]:high[k]], self.wide[k][low[k]:high[k]].copy()
                wide[-1] = 0
                for out, x, share in ((nodes, place, (wide + np.roll(wide, 1)) / 2), (halves, place + wide / 2, wide)):
                    out.append(np.exp(turn * ways[:, None, None, k] * x) * share)
            sums = [gather(np.ascontiguousarray(x), *there) for x, there in ((h[:, v], (halves[0], nodes[1])), (e[:, u], (halves[0], nodes[1])),
                                                                             (h[:, u], (nodes[0], halves[1])), (e[:, v], (nodes[0], halves[1])))]
            f, g = fields.T[:, :, None], magnets.T[:, :, None]
            out = f[u] * sums[0] - g[v] * sums[1] - f[v] * sums[2] + g[u] * sums[3]
            volts = volts + (-1, 1)[n % 2] * out * np.exp(turn[:, :, 0] * ways[:, None, axis] * self.at[axis][low[axis] + 1])
        return volts * self.ports[port][1] / ETA


def pulse(peak=400e6):
    """The slope of a bell curve: no steady part, most of it at `peak` Hz."""
    tau = 1 / (2 * np.pi * peak)
    return lambda t: float((t - 5 * tau) / tau * np.exp(0.5 - ((t - 5 * tau) / tau) ** 2 / 2))
