"""Simple shapes for a room: soft boxes, cushions, turned things, tubes, cloth and walls with holes.
Space here is like in the game: x right, y up, z to the viewer, in meters. Every corner of every face
has its own normal and its own place on the texture, so edges are soft without many polygons.
"""
import json
from contextlib import contextmanager
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
COLORS = list(json.loads((HERE / 'colors.json').read_text()))
PRINTS = json.loads((HERE / 'prints.json').read_text())
# Material: how many times its texture repeats in one meter.
TILES = dict(pine_panel=1.35, pine=1.1, cabinet=1.2, floor_planks=.9, carpet_beige=.8, plaid=2.3, blanket=1.5, linen=2.5, curtain_mustard=2.2, rug=1.7, ceiling=.6, counter=.9, tile=1.7, leather=2.2,
             wallpaper=1.5)


def turned(yaw=0, pitch=0, roll=0):
    a, b, c = np.radians((yaw, pitch, roll)); y = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    x = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return y @ x @ z


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def newell(p): return np.cross(p - p[0], np.roll(p, -1, 0) - p[0]).sum(0)


def flat(p):
    """The places of the corners of a flat face on its own plane."""
    n = unit(newell(p)); edge = np.roll(p, -1, 0) - p; a = unit(edge[np.linalg.norm(edge, axis=1).argmax()]); return np.stack([p @ a, p @ np.cross(n, a)], -1)


class Kit:
    def __init__(self, seed=86):
        self.rng = np.random.default_rng(seed); self.parts = {}; self.solids = []; self.worn = []; self.turn, self.move = np.eye(3), np.zeros(3); self.group = 'Room'

    @contextmanager
    def at(self, x=0, y=0, z=0, yaw=0, pitch=0, roll=0):
        """Everything inside of the block is built around this place."""
        old = self.turn, self.move; self.move = self.move + self.turn @ np.array((x, y, z), float); self.turn = self.turn @ turned(yaw, pitch, roll)
        try: yield self
        finally: self.turn, self.move = old

    @contextmanager
    def named(self, group):
        """Another object of the file, for things that are not a part of the walls and the furniture."""
        old, self.group = self.group, group
        try: yield self
        finally: self.group = old

    def face(self, material, points, normals, uvs, chart=None):
        """Chart: its number and the places of the corners on it in meters. A chart is a flat piece of the map of light."""
        p = np.asarray(points, float) @ self.turn.T + self.move; n = unit(np.asarray(normals, float) @ self.turn.T); chart = chart or (self.chart(), flat(p)); self.parts.setdefault(self.group, []).append((material, p, n, np.asarray(uvs, float), self.piece, chart[0], np.asarray(chart[1], float)))

    piece = charts = 0
    def new(self): Kit.piece += 1; self.piece = Kit.piece
    def chart(self): Kit.charts += 1; return Kit.charts

    def spot(self, material, size=1.0):
        """Returns the real material and a function from meters to the texture. A color is a small patch of colors.png."""
        name, _, gloss = material.partition('+')
        if name in COLORS:
            i = COLORS.index(name); cell = np.array((i % 8, i // 8), float); s = .76 / max(size, .2)
            return ('gloss' if gloss else 'matte'), lambda q: (cell + .5 + np.clip(np.asarray(q, float) * s, -.38, .38)) / 8
        k = TILES.get(name, 1.0); return name, lambda q: np.asarray(q, float) * k

    def box(self, at, size, material, soft=.004, grain='y', skip='', loose=True, yaw=0, pitch=0, roll=0, solid=False):
        """A box by its middle and full size. Skip: sides nobody sees, for example '-y-z'."""
        with self.at(*at, yaw, pitch, roll): self._box(np.array(size, float) / 2, material, soft, grain, skip, loose)
        if solid: self.solid(at, size, yaw)

    def _box(self, h, material, soft, grain, skip, loose):
        self.new(); mat, uv = self.spot(material, h.max() * 2); g = 'xyz'.index(grain); move = self.rng.uniform(0, 1, 2) if loose and mat not in ('matte', 'gloss') else np.zeros(2); r = min(soft, h.min() * .6); base = np.zeros(3) if loose else self.move

        def where(p, axis):
            others = [i for i in range(3) if i != axis]; v = g if g in others else others[1]; u = [i for i in others if i != v][0]; p = np.asarray(p) + base; return uv(np.stack([p[..., u], -p[..., v]], -1)) + move
        hidden = {('xyz'.index(skip[i + 1]), 1 if skip[i] == '+' else -1) for i in range(0, len(skip), 2)}

        def corner(axis, side, su, sv):
            """A corner of a big side: pulled in from the edge."""
            o = [i for i in range(3) if i != axis]; p = np.zeros(3); p[axis] = side * h[axis]; p[o[0]] = su * (h[o[0]] - r); p[o[1]] = sv * (h[o[1]] - r); return p
        charts = {}

        def light(p, axis, side):
            """A soft edge is too narrow for the map of light: it takes the light from the edge of a big side."""
            o = [i for i in range(3) if i != axis]; return charts[axis, side], np.clip(np.asarray(p), r - h, h - r)[:, o]
        for axis in range(3):
            for side in (-1, 1):
                n = np.zeros(3); n[axis] = side
                if (axis, side) in hidden: continue
                charts[axis, side] = self.chart()
                q = [corner(axis, side, su, sv) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                if np.dot(np.cross(q[1] - q[0], q[2] - q[1]), n) < 0: q = q[::-1]
                self.face(mat, q, [n] * 4, where(q, axis), light(q, axis, side))
        if r <= 0: return
        for a in range(3):                                        # twelve soft edges
            b = (a + 1) % 3; c = 3 - a - b
            for sa in (-1, 1):
                for sb in (-1, 1):
                    if (a, sa) in hidden or (b, sb) in hidden: continue
                    na, nb = np.zeros(3), np.zeros(3); na[a] = sa; nb[b] = sb; pts, nor = [], []
                    for axis, side, other, sign, n, order in ((a, sa, b, sb, na, (-1, 1)), (b, sb, a, sa, nb, (1, -1))):
                        for sc in order: p = np.zeros(3); p[axis] = side * h[axis]; p[other] = sign * (h[other] - r); p[c] = sc * (h[c] - r); pts.append(p); nor.append(n)
                    if np.dot(np.cross(pts[1] - pts[0], pts[2] - pts[1]), na + nb) < 0: pts, nor = pts[::-1], nor[::-1]
                    self.face(mat, pts, nor, where(pts, a), light(pts, *((a, sa) if h[a] < h[b] else (b, sb))))
        for s in np.ndindex(2, 2, 2):                             # eight corners
            s = np.array(s) * 2 - 1
            if any((i, s[i]) in hidden for i in range(3)): continue
            pts = [s * (h - r * (np.arange(3) != i)) for i in range(3)]; nor = [np.eye(3)[i] * s[i] for i in range(3)]
            if np.dot(np.cross(pts[1] - pts[0], pts[2] - pts[1]), s) < 0: pts, nor = pts[::-1], nor[::-1]
            i = int(h.argmin()); self.face(mat, pts, nor, where(pts, 1), light(pts, i, s[i]))

    def solid(self, at, size, yaw=0):
        """Nobody walks through this box."""
        h = np.array(size, float) / 2; t = turned(yaw); pts = [self.turn @ (np.array(at, float) + t @ (h * (np.array(s) * 2 - 1))) + self.move for s in np.ndindex(2, 2, 2)]; (self.worn if self.group == 'Wear' else self.solids).append(pts)

    def mesh(self, material, points, faces, uvs, angle=50.0, flip=False, charts=None):
        """Any mesh: faces that meet at less than the angle become smooth. uvs: one for each corner of each face."""
        self.new(); points = np.asarray(points, float); keys = {}; ids = [keys.setdefault(tuple(np.round(p, 5)), len(keys)) for p in points]; normals = []; around = {}
        if flip: faces = [f[::-1] for f in faces]; uvs = [u[::-1] for u in uvs]; charts = charts and [(c, q[::-1]) for c, q in charts]
        for f in faces:
            q = points[list(f)]; normals.append(newell(q))
        ways = [unit(n) for n in normals]
        for i, f in enumerate(faces):
            for v in f: around.setdefault(ids[v], []).append(i)
        limit = np.cos(np.radians(angle))
        for i, f in enumerate(faces):
            if np.linalg.norm(normals[i]) < 1e-12: continue
            self.face(material, points[list(f)], [sum(normals[j] for j in around[ids[v]] if ways[i] @ ways[j] >= limit) for v in f], uvs[i], charts and charts[i])

    def grid(self, material, points, uvs, closed=False, flip=False, angle=60.0):
        """A net of points [rows, columns, 3]."""
        points, uvs = np.asarray(points, float), np.asarray(uvs, float); rows, cols = points.shape[:2]; faces, places, charts = [], [], []; one = self.chart()
        way = lambda axis, mean: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=axis), axis=-1).max(mean))]); light = np.stack(np.meshgrid(way(1, 0), way(0, 1)), -1).reshape(-1, 2)
        for i in range(rows - 1):
            for j in range(cols - 1): q = [i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j]; faces.append(q); places.append(uvs.reshape(-1, 2)[q]); charts.append((one, light[q]))
        self.mesh(material, points.reshape(-1, 3), faces, places, angle, flip, charts)

    def cushion(self, at, size, material, round_=.06, puff=.015, fold=.003, n=5, turn=(0, 0, 0), sag=0.0, seed=None):
        """A stuffed thing: round edges, the middle of every side stands out, soft folds. The pattern goes over the front edge without a break."""
        h = np.array(size, float) / 2; r = min(round_, h.min() * .98); mat, uv = self.spot(material, h.max() * 2); move = self.rng.uniform(0, 1, 2) * (mat not in ('matte', 'gloss')); seed = self.rng.uniform(0, 50, 9) if seed is None else seed
        line = lambda a: np.unique(np.round(np.concatenate([-a + r * np.array((0, .2, .5, 1)), np.linspace(-(a - r), a - r, n + 2), a - r * np.array((1, .5, .2, 0))]), 6)); pts, faces, places, charts = [], [], [], []

        def shape(p):
            core = np.clip(p, -(h - r), h - r); d = p - core; long = np.linalg.norm(d, axis=-1, keepdims=True); out = np.where(long > 0, core + d / np.maximum(long, 1e-9) * r * np.minimum(1, np.abs(d).max(-1, keepdims=True) / r), p); k = 1 - np.clip(np.abs(p) / h, 0, 1) ** 2
            for i in range(3): o = [j for j in range(3) if j != i]; side = np.where(np.abs(p[..., i]) > h[i] - 1e-6, np.sign(p[..., i]), 0); out[..., i] += side * puff * k[..., o[0]] * k[..., o[1]] * 1.6
            out[..., 1] -= sag * np.where(p[..., 1] > 0, 1, 0) * k[..., 0] * k[..., 2]; w = sum(np.sin(p[..., i] * f + p[..., (i + 1) % 3] * f * .6 + s) for i, f, s in ((0, 31, seed[0]), (2, 37, seed[1]), (1, 41, seed[2]), (0, 13, seed[3]), (2, 17, seed[4]))); return out + unit(out) * (w * fold / 2.2)[..., None]
        for axis in range(3):
            o = [i for i in range(3) if i != axis]; a, b = line(h[o[0]]), line(h[o[1]])
            for side in (-1, 1):
                g = np.zeros((len(a), len(b), 3)); g[..., o[0]] = a[:, None]; g[..., o[1]] = b[None]; g[..., axis] = side * h[axis]; down = h[1] - g[..., 1]
                q = np.stack([g[..., 0], g[..., 2] * (1 if side > 0 else -1)], -1) if axis == 1 else np.stack([g[..., 0], side * (h[2] + down)], -1) if axis == 2 else np.stack([side * (h[0] + down), g[..., 2]], -1)
                q = uv(q) + move; base = len(pts); pts.extend(shape(g).reshape(-1, 3)); q = q.reshape(-1, 2); m = len(b); one = self.chart(); light = np.stack(np.meshgrid(a, b, indexing='ij'), -1).reshape(-1, 2)
                for i in range(len(a) - 1):
                    for j in range(m - 1): f = [i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1]; f = f if (side > 0) != (axis == 1) else f[::-1]; faces.append([base + v for v in f]); places.append(q[f]); charts.append((one, light[f]))
        with self.at(*at, *turn): self.mesh(mat, pts, faces, places, 80, charts=charts)

    def lathe(self, at, line, material, n=20, turn=(0, 0, 0), angle=45.0, flip=False, turns=1.0):
        """A turned thing: line is (radius, height) from the bottom to the top."""
        line = np.array(line, float); mat, uv = self.spot(material, max(np.ptp(line[:, 1]), line[:, 0].max() * 2)); a = np.linspace(0, 2 * np.pi, n + 1); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); wide = line[:, 0].max()
        pts = np.stack([np.stack([r * np.sin(a), np.full(n + 1, y), r * np.cos(a)], -1) for r, y in line]); q = np.stack([np.stack([(a / (2 * np.pi) - .5) * (2 * np.pi * wide if mat not in ('matte', 'gloss') else .05), np.full(n + 1, -s)], -1) for s in long])
        q = np.stack([np.stack([a / (2 * np.pi) * turns, np.full(n + 1, s / long[-1])], -1) for s in long]) if mat.startswith('shade') else uv(q)
        with self.at(*at, *turn): self.grid(mat, pts, q, flip=flip, angle=angle)

    def tube(self, path, radius, material, n=8, smooth=0):
        """A bent rod. The path is a list of points; smooth adds points between them."""
        p = np.array(path, float)
        for _ in range(smooth): p = np.concatenate([p[:1], np.stack([p[:-1] * .75 + p[1:] * .25, p[:-1] * .25 + p[1:] * .75], 1).reshape(-1, 3), p[-1:]])
        way = unit(np.gradient(p, axis=0)); side = unit(np.cross(way[0], (0, 1, 0) if abs(way[0][1]) < .9 else (1, 0, 0))); rows = []; a = np.linspace(0, 2 * np.pi, n + 1); radius = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(radius)), np.atleast_1d(radius))
        for i in range(len(p)): side = unit(side - way[i] * (side @ way[i])); up = np.cross(way[i], side); rows.append(p[i] + radius[i] * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * up))
        mat, uv = self.spot(material, 9); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); q = uv(np.stack([np.broadcast_to(a * radius.max(), (len(p), n + 1)), np.repeat(long[:, None], n + 1, 1)], -1)); self.grid(mat, rows, q, angle=80)
        for i, s in ((0, -1), (-1, 1)): self.mesh(mat, rows[i][:-1], [list(range(n))[::s]], [q[i][:-1][::s]], 20)

    def push(self, at, outline, depth, material, turn=(0, 0, 0), soft=40.0, caps=True, swell=0.0):
        """An outline (x, y), counterclockwise, pushed along z by depth. The middle is at zero."""
        o = np.array(outline, float); m = len(o); ring = np.concatenate([o, o[:1]]); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]); mat, uv = self.spot(material, max(depth, np.ptp(o[:, 0]), np.ptp(o[:, 1]))); move = self.rng.uniform(0, 1, 2) * (mat not in ('matte', 'gloss')); mid = o.mean(0)
        zs = np.array((-depth / 2, depth / 2)) if not swell else np.array((-depth / 2, -depth / 2 + swell, 0, depth / 2 - swell, depth / 2)); k = np.ones(len(zs)) if not swell else np.array((1 - swell * 2.2, 1, 1, 1, 1 - swell * 2.2)); small = lambda s: mid + (ring - mid) * s
        pts = np.stack([np.concatenate([small(s), np.full((m + 1, 1), z)], 1) for z, s in zip(zs, k)]); q = np.stack([np.stack([np.full(m + 1, z), long], -1) for z in zs])
        with self.at(*at, *turn):
            self.grid(mat, pts, uv(q) + move, angle=soft)
            if caps:
                for i, order in ((-1, 1), (0, -1)): c = pts[i][:-1][::order]; self.mesh(mat, c, [list(range(m))], [uv(c[:, :2] * (1, -1)) + move], 10)

    def card(self, name, at, size, turn=(0, 0, 0), material='prints', bend=0.0):
        """A printed picture that looks to +z. The size is its width and height."""
        w, h = np.array(size, float) / 2; u, v, du, dv = PRINTS[name] if isinstance(name, str) else name; n = 1 if not bend else 6; t = np.linspace(-1, 1, n + 1)
        pts = np.stack([np.stack([t * w, np.full(n + 1, y), bend * t ** 2], -1) for y in (-h, h)]); q = np.stack([np.stack([u + du * (t + 1) / 2, np.full(n + 1, y)], -1) for y in (v + dv, v)])
        with self.at(*at, *turn): self.grid(material, pts, q)

    def sheet(self, corners, material, chart=None):
        """A flat piece of a room. The texture is laid by the place in the room."""
        p = np.array(corners, float); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); mat, uv = self.spot(material, 99); axis = int(np.abs(n).argmax()); q = p @ self.turn.T + self.move; side = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[axis]
        self.new(); self.face(mat, p, [n] * len(p), uv(np.stack([q[:, side[0]], -q[:, side[1]] if axis != 1 else q[:, side[1]]], -1)), chart)

    def wall(self, a, b, material, low=0.0, high=2.5, holes=(), solid=True):
        """A wall from a to b (x, z). The room is on the right hand when you walk from a to b. Holes: (from, to, bottom, top) along the wall."""
        a, b = np.array(a, float), np.array(b, float); long = np.linalg.norm(b - a); way = (b - a) / long; xs = sorted({0.0, long, *[v for h in holes for v in h[:2]]}); ys = sorted({low, high, *[v for h in holes for v in h[2:]]}); at = lambda s, y: (a[0] + way[0] * s, y, a[1] + way[1] * s); one = self.chart()
        for x0, x1 in zip(xs, xs[1:]):
            free = [h for h in holes if h[0] <= x0 and h[1] >= x1]; y0 = low
            for y in ys[1:]:
                hole = any(h[2] <= y0 and h[3] >= y for h in free)
                if not hole: self.sheet([at(x0, y0), at(x1, y0), at(x1, y), at(x0, y)], material, (one, [(x0, y0), (x1, y0), (x1, y), (x0, y)]))
                y0 = y
            if solid and not any(h[2] <= .3 for h in free): mid = at((x0 + x1) / 2, 1.25); self.solid((mid[0] + way[1] * .05, 1.25, mid[2] - way[0] * .05), (x1 - x0, 2.5, .1), np.degrees(np.arctan2(-way[1], way[0])))


def pack(charts, size=2048, gap=2):
    """Lays the charts on the map of light: {number: (width, height) in meters} -> {number: (x, y, w, h) in pixels}.
    Small things get more pixels for a meter. The scale is the biggest one that fits."""
    names = list(charts); wide = np.array([charts[n] for n in names]); more = np.clip((.7 / np.maximum(wide.max(1), 1e-4)) ** .5, 1, 2.0)

    def lay(scale):
        px = np.clip(np.ceil(wide * (scale * more)[:, None]) + 1, 2, size - gap).astype(int); turn = px[:, 1] > px[:, 0]; box = np.where(turn[:, None], px[:, ::-1], px); order = np.lexsort((-box[:, 0], -box[:, 1])); out = {}; free = []; top = 0
        for i in order:                                           # shelves: the first one with a place
            w, h = box[i] + gap
            for s in free:
                if s[0] + w <= size and h <= s[2]: break
            else:
                if top + h > size: return None
                s = [0, top, h]; free.append(s); top += h
            out[names[i]] = (s[0], s[1], *box[i], bool(turn[i])); s[0] += w
            if size - s[0] < 6: free.remove(s)
        return out
    low, high = 20.0, 400.0; best = lay(low); assert best, 'the map is too small'
    while high - low > 1: mid = (low + high) / 2; found = lay(mid); low, high, best = (mid, high, found) if found else (low, mid, best)
    print('map of light: %d charts, %.0f pixels in a meter, full by %.2f' % (len(names), low, sum(b[2] * b[3] for b in best.values()) / size ** 2)); return best
