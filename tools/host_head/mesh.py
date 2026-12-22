"""Build the low-poly head of the host as a GLB. Usage: python mesh.py host_head.glb

The texture is projected from the front, see texture.py. Zero is between the eyes, meters,
x to the right of the picture, y up, z towards the camera.
"""
import json, struct, sys
import numpy as np
from texture import LEFT, RIGHT, BOTTOM, TOP, outline

rng = np.random.default_rng(4)

# height, half width, front, back
ROWS = np.array([
    (-.1165, .016, .060, .000), (-.113, .029, .073, .004), (-.103, .0405, .080, .022), (-.090, .049, .080, .040), (-.080, .0545, .080, .052), (-.0735, .0575, .0815, .058),
    (-.066, .060, .080, .064), (-.058, .0625, .080, .070), (-.049, .065, .080, .076), (-.040, .067, .080, .082), (-.022, .0695, .0805, .092), (-.007, .071, .080, .098),
    (.007, .072, .081, .100), (.017, .072, .086, .101), (.036, .071, .087, .102), (.066, .067, .081, .100), (.095, .058, .066, .090), (.115, .036, .040, .060)])
# across the front as a part of the half width
ACROSS = np.array([0, .085, .2, .34, .47, .62, .78, .91, 1.0])
# push out (+) or in (-) at a row, for every column of ACROSS, in millimeters
SHAPE = {.017: (3, 2, 0, 1, 1.5, 1, 0, 0, 0), .007: (4.5, 2.5, -4, -5, -4, -3, -1, 0, 0), -.007: (7.5, 5, -3, -4, -3.5, -2, 0, 0, 0),
         -.022: (13, 9.5, 0, -1, 0, 1, 1, 0, 0), -.040: (20, 16, 3, 0, 0, 1, 1, 0, 0), -.049: (22, 18, 9, -1, -1, 0, 0, 0, 0), -.058: (5, 4, 1, -1, -1, -1, 0, 0, 0),
         -.066: (2.5, 3, 2, 0, -1, -1, 0, 0, 0), -.0735: (2, 2, 1.5, -.5, -2, -1, 0, 0, 0), -.080: (3, 3, 2, 0, -1, 0, 0, 0, 0), -.090: (-1, -1, -1, 0, 0, 0, 0, 0, 0), -.103: (3, 3, 2, 1, 0, 0, 0, 0, 0)}


class Mesh:
    def __init__(self): self.v, self.f, self.at = [], [], []
    def add(self, p, at=None):
        """at is the place in the front view where the color comes from, by default the point itself."""
        self.v.append(np.array(p, float)); self.at.append(np.array(at if at is not None else p[:2], float)); return len(self.v) - 1
    def quad(self, a, b, c, d): self.f += [(a, b, c), (a, c, d)]


def face():
    m = Mesh(); rings = []
    for y, w, front, back in ROWS:
        push = np.array(SHAPE.get(y, np.zeros(9))) / 1000
        half = [(u * w, front * (1 - u ** 2.6) ** (1 / 2.2) + d) for u, d in zip(ACROSS, push)]
        behind = [(w * np.cos(t), -back * np.sin(t)) for t in np.radians((22, 45, 68))]
        right = half + behind; ring = [(-x, z) for x, z in right[:0:-1]] + right + [(0, -back)]
        # skin on the sides takes its color from the cheek, not from the hair next to it
        rings.append([m.add((x, y, z), (np.clip(x, -w * .92, w * (.85 if y > -.015 else .80)), max(y, -.110))) for x, z in ring])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): k = (i + 1) % len(a); m.quad(a[i], a[k], b[k], b[i])
    low = m.add((0, -.113, .03), (0, -.110)); top = m.add((0, .118, 0), (0, .06))
    for i in range(len(rings[0])): k = (i + 1) % len(rings[0]); m.f += [(low, rings[0][k], rings[0][i]), (top, rings[-1][i], rings[-1][k])]
    return m


def ears():
    """Both ears take the color of the one that is seen better."""
    m = Mesh()
    rim = [(-.069, .004, .010), (-.080, .012, -.006), (-.0915, .009, -.016), (-.0965, -.006, -.017), (-.092, -.024, -.010), (-.081, -.040, .002), (-.071, -.042, .010)]
    for s in (1, -1):
        p = [m.add((s * x, y, z), (x, y)) for x, y, z in rim]
        inner = m.add((s * -.078, -.012, -.008), (-.082, -.014)); back = m.add((s * -.070, -.016, -.022), (-.086, -.030))
        for a, b in zip(p, p[1:]): m.f += [(a, b, inner) if s > 0 else (b, a, inner), (b, a, back) if s > 0 else (a, b, back)]
        m.f.append((p[-1], p[0], inner) if s > 0 else (p[0], p[-1], inner))
    return m


def hair():
    """A thick faceted shell. Its front silhouette follows the outline of the picture."""
    m = Mesh(); edge = outline(); top = edge[:, 1].max() - .003
    def side(y, s):
        """Half width of the hair at a height, on one side."""
        x = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(edge, np.roll(edge, -1, 0)) if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]]
        x = [v * s for v in x if v * s > 0]; return max(x) - .002 if x else .03
    turns = np.radians([0, 14, 28, 41, 52, 62, 74, 88, 104, 122, 142, 162, 180, 198, 218, 238, 256, 272, 286, 298, 308, 319, 332, 346])
    # lower edge of the hair, by degrees from the front
    low = lambda a: np.interp(a, [0, 40, 47, 54, 62, 74, 88, 104, 122, 180], [.0665, .0655, .062, .034, -.024, -.026, .004, -.045, -.078, -.088])
    rows = []
    for level, k in enumerate((0, .10, .30, .52, .72, .87, .96)):
        ring = []
        for i, t in enumerate(turns):
            a = np.degrees(t); a = min(a, 360 - a); s = 1 if t < np.pi else -1
            y0 = low(a); y = y0 + (top - y0) * k; dome = np.sqrt(max(0, 1 - max(0, (y - .055) / (top + .003 - .055)) ** 2.3))
            wide = side(min(y, top - .004), s) if y > .0 else np.interp(y, (-.09, -.03, 0), (.062, .076, .088))
            wide = min(wide, .108 * max(dome, .12) if y > .055 else .2)
            front = .104 * max(dome, .10) if y > .055 else .094; behind = -.128 * max(dome, .10) if y > .055 else np.interp(y, (-.09, .055), (-.088, -.128))
            c, q = np.cos(t), np.sin(t)
            x = wide * np.sign(q) * abs(q) ** .72; z = (front if c > 0 else -behind) * np.sign(c) * abs(c) ** .82
            if level == 0:   # the edge lies on the skin
                w = np.interp(y, ROWS[:, 0], ROWS[:, 1]); f = np.interp(y, ROWS[:, 0], ROWS[:, 2]); b = np.interp(y, ROWS[:, 0], ROWS[:, 3])
                if a < 80:
                    x = np.sign(q) * np.interp(a, (0, 14, 28, 41, 52, 62, 74), (0, .018, .036, .051, .062, .0675, .0715)); u = min(abs(x) / w, .995)
                    z = f * (1 - u ** 2.6) ** (1 / 2.2) + .003
                else: x = np.sign(q) * abs(q) ** .72 * (w + .004); z = (f if c > 0 else b + .006) * np.sign(c) * abs(c) ** .82
            elif level < 6: x += rng.normal(0, .0016); z += rng.normal(0, .0035); y += rng.normal(0, .0025)
            at = np.array((x, y))
            if c < .25: at = np.array((x * .7, .084 + (y + .09) / (top + .09) * .044))   # sides and back: colors of the front locks
            if level == 0 and a < 80: at = at + np.array((0, .006)) if a < 45 else at + np.array((np.sign(x) * .006, .004))
            ring.append(m.add((x, y, z), at))
        rows.append(ring)
    n = len(turns)
    for r, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            k = (i + 1) % n
            if (i + r) % 3: m.quad(a[i], a[k], b[k], b[i])     # uneven cut, so it looks like locks
            else: m.f += [(a[i], a[k], b[i]), (a[k], b[k], b[i])]
    tip = m.add((.004, top + .002, -.005), (.004, top - .006))
    m.f += [(rows[-1][i], rows[-1][(i + 1) % n], tip) for i in range(n)]
    return m


def arrays(m, hard):
    v, at, f = np.array(m.v), np.array(m.at), np.array(m.f)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if hard: v, at, normal, f = v[f].reshape(-1, 3), at[f].reshape(-1, 2), np.repeat(n, 3, 0), np.arange(len(f) * 3).reshape(-1, 3)
    else:
        normal = np.zeros_like(v)
        for i in range(3): np.add.at(normal, f[:, i], n)
    normal = normal / np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
    uv = np.stack([(at[:, 0] - LEFT) / (RIGHT - LEFT), (TOP - at[:, 1]) / (TOP - BOTTOM)], -1)
    return v, normal, uv, f


def save(parts, path, materials=None):
    """materials: name of the part to name of its material, host_head by default."""
    materials = materials or {}; names = sorted({materials.get(k, 'host_head') for k in parts})
    blob = b''; views, accessors, meshes, nodes = [], [], [], []
    def put(a, kind, target, comp):
        nonlocal blob
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': target}); blob += a.tobytes(); blob += b'\0' * (-len(blob) % 4)
        accessors.append({'bufferView': len(views) - 1, 'componentType': comp, 'count': len(a) if kind != 'SCALAR' else a.size, 'type': kind} | ({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if kind == 'VEC3' else {}))
        return len(accessors) - 1
    for name, (v, n, uv, f) in parts.items():
        at = {'POSITION': put(v.astype('<f4'), 'VEC3', 34962, 5126), 'NORMAL': put(n.astype('<f4'), 'VEC3', 34962, 5126), 'TEXCOORD_0': put(uv.astype('<f4'), 'VEC2', 34962, 5126)}
        meshes.append({'name': name, 'primitives': [{'attributes': at, 'indices': put(f.astype('<u2').reshape(-1), 'SCALAR', 34963, 5123), 'material': names.index(materials.get(name, 'host_head'))}]}); nodes.append({'name': name, 'mesh': len(meshes) - 1})
        print(name, len(f), 'triangles')
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes,
                    'materials': [{'name': n, 'pbrMetallicRoughness': {'metallicFactor': 0}} for n in names], 'bufferViews': views, 'accessors': accessors, 'buffers': [{'byteLength': len(blob)}]}).encode()
    j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)


if __name__ == '__main__':
    save({'face': arrays(face(), False), 'ears': arrays(ears(), True), 'hair': arrays(hair(), True)}, sys.argv[1])
