"""Clay: a detailed figure made of simple shapes that melt into each other, like modelling by hand.
Every shape knows the distance from a point to its surface. Space here is x right, y up, z forward, in meters.
"""
import numpy as np


def turned(rx=0, ry=0, rz=0):
    """Rotation matrix, degrees, around x, then y, then z."""
    a, b, c = np.radians((rx, ry, rz))
    x = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return z @ y @ x


class Ball:
    """An ellipsoid."""
    def __init__(self, at, radii, turn=None):
        self.at = np.array(at, float); self.r = np.broadcast_to(np.array(radii, float), 3); self.turn = np.eye(3) if turn is None else turn
        reach = self.r.max(); self.low, self.high = self.at - reach, self.at + reach

    def distance(self, p):
        q = (p - self.at) @ self.turn; a = np.linalg.norm(q / self.r, axis=-1); b = np.linalg.norm(q / self.r ** 2, axis=-1)
        return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -self.r.min())


class Bone:
    """A rod with round ends of different thickness. Flat: how many times thinner it is along the given axis."""
    def __init__(self, a, b, ra, rb=None, flat=1.0, axis=(0, 0, 1)):
        self.a, self.b, self.ra, self.rb = np.array(a, float), np.array(b, float), ra, ra if rb is None else rb
        self.flat = flat; n = np.array(axis, float); self.axis = n / np.linalg.norm(n); r = max(self.ra, self.rb)
        self.low, self.high = np.minimum(self.a, self.b) - r, np.maximum(self.a, self.b) + r

    def distance(self, p):
        ab = self.b - self.a; t = np.clip((p - self.a) @ ab / (ab @ ab), 0, 1); q = p - self.a - t[..., None] * ab
        if self.flat != 1.0: q = q + (q @ self.axis)[..., None] * self.axis * (self.flat - 1)
        return np.linalg.norm(q, axis=-1) - (self.ra + (self.rb - self.ra) * t)


class Box:
    def __init__(self, at, half, round_=.005, turn=None):
        self.at, self.half, self.round = np.array(at, float), np.array(half, float), round_; self.turn = np.eye(3) if turn is None else turn
        reach = np.abs(self.turn) @ self.half; self.low, self.high = self.at - reach, self.at + reach

    def distance(self, p):
        q = np.abs((p - self.at) @ self.turn) - self.half + self.round
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - self.round


class Trunk:
    """A body or a skirt from rows of (height, middle x, middle z, half width, half depth). Square: 2 is an ellipse, more is boxier."""
    def __init__(self, rows, square=2.3):
        self.rows = np.array(sorted(rows), float); r = self.rows; self.square = square
        self.low = np.array((min(r[:, 1] - r[:, 3]), r[0, 0], min(r[:, 2] - r[:, 4]))); self.high = np.array((max(r[:, 1] + r[:, 3]), r[-1, 0], max(r[:, 2] + r[:, 4])))

    def distance(self, p):
        r = self.rows; y = p[..., 1]; cx, cz, w, d = (smooth_line(y, r[:, 0], r[:, i]) for i in (1, 2, 3, 4)); x, z = np.abs(p[..., 0] - cx), np.abs(p[..., 2] - cz)
        k = ((x / w) ** self.square + (z / d) ** self.square) ** (1 / self.square); side = (k - 1) * np.minimum(w, d); cap = np.maximum(r[0, 0] - y, y - r[-1, 0])
        return np.where((side > 0) & (cap > 0), np.hypot(side, cap), np.maximum(side, cap))


class Cut:
    """The part of a shape on one side of a plane: where (p - at) looks along the normal."""
    def __init__(self, shape, at, normal, soft=0.0):
        self.shape, self.at = shape, np.array(at, float); n = np.array(normal, float); self.n = n / np.linalg.norm(n); self.soft = soft; self.low, self.high = shape.low, shape.high

    def distance(self, p): return melt_out(self.shape.distance(p), (p - self.at) @ self.n, self.soft)


class Shell:
    """A thin layer around a shape."""
    def __init__(self, shape, grow, thick):
        self.shape, self.grow, self.thick = shape, grow, thick; self.low, self.high = shape.low - grow - thick, shape.high + grow + thick

    def distance(self, p): return np.abs(self.shape.distance(p) - self.grow) - self.thick


class Folded:
    """A shape with soft folds, like cloth. Size: how big the folds are along x, y and z."""
    def __init__(self, shape, deep, size=(.07, .028, .07), seed=0):
        self.shape, self.deep, self.size, self.seed = shape, deep, size, seed; self.low, self.high = shape.low - deep, shape.high + deep

    def distance(self, p):
        q = p + np.stack([p[..., 1] * .5, p[..., 0] * .4, 0 * p[..., 0]], -1); return self.shape.distance(p) - self.deep * (cloud(q, self.size, self.seed) * 1.3 + .5 * cloud(q, np.array(self.size) * .5, self.seed + 1))


def smooth_line(x, xs, ys):
    """Like np.interp, but without corners at the points."""
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); slope = np.gradient(ys, xs); h = xs[i + 1] - xs[i]; t = np.clip((x - xs[i]) / h, 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * slope[i] + (3 * t ** 2 - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t ** 2) * h * slope[i + 1]


def cloud(p, size, seed=0):
    """Soft noise in space from -1 to 1 with spots of about the given size (one number or three)."""
    q = p / np.array(size, float) + 100.5; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for n in range(8):
        c = np.array((n & 1, n >> 1 & 1, n >> 2 & 1)); k = i + c; h = (k[..., 0] * 374761393 + k[..., 1] * 668265263 + k[..., 2] * 1440662683 + seed * 974634777) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = h ^ (h >> 16); out = out + (h / 0xffffffff * 2 - 1) * np.prod(np.where(c, f, 1 - f), -1)
    return out


def near_line(p, line):
    """Distance from points to a broken line and the place on it, from 0 to 1. Works in two or three dimensions."""
    line = np.array(line, float); best = np.full(p.shape[:-1], 9.0); where = np.zeros(p.shape[:-1]); n = len(line) - 1
    for i in range(n):
        a, b = line[i], line[i + 1]; ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(p - a - t[..., None] * ab, axis=-1); closer = d < best
        best = np.where(closer, d, best); where = np.where(closer, (i + t) / n, where)
    return best, where


def bell(d, width): return np.exp(-(d / width) ** 2)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k): return a + (np.array(b, float) - a) * np.clip(k, 0, 1)[..., None]


def melt(a, b, k):
    """Two distances become one, with a soft joint about k wide."""
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4


def melt_out(a, b, k): return -melt(-a, b, k)


class Clay:
    """An ordered list of shapes: added, or carved out of what is there already."""
    def __init__(self): self.steps = []

    def add(self, shape, blend=.01, part='', bone=''): self.steps.append((shape, blend, part, bone, False)); return self
    def carve(self, shape, blend=.004, part=''): self.steps.append((shape, blend, part, '', True)); return self

    def both(self, make, blend=.01, part='', bone='', carve=False):
        """The same shape on both sides. make(side) gets -1 and 1, "*" in the names becomes L or R of the person."""
        for side in (-1, 1):
            names = [n.replace('*', 'R' if side < 0 else 'L') for n in (part, bone)]
            self.steps.append((make(side), blend, *names, carve))
        return self

    def grid(self, voxel):
        """Distances in a box around the figure, and the corner of this box."""
        solid = [s for s, _, _, _, carve in self.steps if not carve]; pad = voxel * 4
        low = np.min([s.low for s in solid], 0) - pad; high = np.max([s.high for s in solid], 0) + pad
        axes = [low[i] + np.arange(int((high[i] - low[i]) / voxel) + 2) * voxel for i in range(3)]; out = np.full([len(a) for a in axes], .03, np.float32)
        for shape, blend, _, _, carve in self.steps:
            reach = blend * 2.5 + pad; cut = tuple(slice(max(0, np.searchsorted(a, l - reach)), np.searchsorted(a, h + reach)) for a, l, h in zip(axes, shape.low, shape.high))
            if any(s.start >= s.stop for s in cut): continue
            p = np.stack(np.meshgrid(*[a[s] for a, s in zip(axes, cut)], indexing='ij'), -1).astype(np.float32); d = shape.distance(p)
            out[cut] = melt_out(out[cut], d, blend) if carve else melt(out[cut], np.minimum(d, .03), blend)
        return out, low

    def nearest(self, points, which, soft=.006):
        """How much every named part (which=2) or bone (which=3) owns each point. Returns names and weights."""
        names = []; near = []
        for step in self.steps:
            if step[4] or not step[which]: continue
            d = step[0].distance(points)
            if step[which] in names: i = names.index(step[which]); near[i] = np.minimum(near[i], d)
            else: names.append(step[which]); near.append(d)
        d = np.stack(near, -1); w = np.exp(-np.clip((d - d.min(-1, keepdims=True)) / soft, 0, 30)); return names, w / w.sum(-1, keepdims=True)
