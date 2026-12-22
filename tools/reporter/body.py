"""Build the coat, the neck and the microphone of the reporter, after the same picture as head.py.
Usage: python body.py ../../game/assets/reporter

Meters, zero is at the base of the neck, x to the right of the picture, y up, z towards the camera.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path += [str(Path(__file__).parent.parent / 'host_head'), str(Path(__file__).parent.parent / 'textures')]
from mesh import Mesh, save
from head import uv
from surface import Brush

rng = np.random.default_rng(3)
# The coat: height, half width, front, back.
COAT = np.array([(.004, .058, .050, .066), (-.022, .105, .066, .080), (-.050, .164, .082, .092), (-.080, .190, .096, .100), (-.120, .186, .112, .104), (-.200, .176, .122, .102),
                 (-.300, .162, .116, .096), (-.400, .160, .112, .096), (-.520, .180, .126, .116), (-.700, .198, .158, .138), (-.960, .220, .196, .166)])
# Pieces that lie on the coat: rows of height, inner and outer edge. The right side is a mirror.
SWEATER = [(.004, 0, .050), (-.020, 0, .056), (-.050, 0, .046), (-.093, 0, .034), (-.160, 0, .021), (-.225, 0, .009), (-.262, 0, .002)]
COLLAR = [(.052, .046, .054), (.034, .047, .064), (.010, .050, .084), (-.011, .051, .099), (-.050, .043, .115), (-.093, .032, .131)]
LAPEL = [(-.088, .031, .080), (-.104, .029, .095), (-.116, .026, .105), (-.160, .018, .077), (-.213, .007, .044), (-.268, -.004, .010)]


def surface(x, y):
    w, front = (np.interp(-y, -COAT[:, 0], COAT[:, i]) for i in (1, 2)); return front * np.sqrt(max(0, 1 - min(abs(x) / w, .98) ** 2.2))


def loft():
    m = Mesh(); rings = []; turns = np.radians(np.arange(0, 361, 12) + 12)       # the last one is the first one again, for the cloth
    for y, w, front, back in COAT:
        ring = []
        for t in turns:
            s, c = np.sin(t), np.cos(t); x = w * np.sign(s) * abs(s) ** .86; z = (front if c > 0 else back) * np.sign(c) * abs(c) ** .86
            ring.append(m.add((x, y, z), (t / np.pi, -y * 2)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a) - 1): m.quad(b[i], b[i + 1], a[i + 1], a[i])
    top = m.add((0, .004, -.01), (0, 0)); m.f += [(top, rings[0][i], rings[0][i + 1]) for i in range(len(turns) - 1)]
    return m


def patch(rows, lift, grow=0.0, sides=(1, -1), stand=False):
    """A piece of cloth on the coat. Grow makes it larger, for the dark edge under it."""
    m = Mesh()
    for s in sides:
        lines = []
        for n, (y, a, b) in enumerate(rows):
            a, b = a - grow, b + grow; y += grow * (1 if n == 0 else -1 if n == len(rows) - 1 else 0); line = []
            for x in np.linspace(a, b, 4):
                z = surface(x, y) + lift
                if stand and y > -.02: z = np.interp(y, (-.02, .052), (z, .016 - abs(x - .05) * .6 + lift))       # the collar stands around the neck
                line.append(m.add((s * x, y, z), (x * 4, -y * 4)))
            lines.append(line)
        for p, q in zip(lines, lines[1:]):
            for i in range(3): m.quad(*((q[i], q[i + 1], p[i + 1], p[i]) if s > 0 else (q[i + 1], q[i], p[i], p[i + 1])))
    return m


def nape():
    """The collar at the back."""
    m = Mesh(); rows = []
    for y, r, d in ((.052, .054, .062), (.030, .066, .076), (-.030, .118, .104)):
        rows.append([m.add((r * np.sin(t), y, .010 + (d if np.cos(t) < 0 else .02) * np.cos(t)), (t, -y * 4)) for t in np.radians((82, 105, 130, 155, 180, 205, 230, 255, 278))])
    for a, b in zip(rows, rows[1:]):
        for i in range(8): m.quad(b[i], b[i + 1], a[i + 1], a[i])
    return m


def neck():
    """Its color is the neck in the picture."""
    m = Mesh(); rings = []; turns = np.radians(np.arange(0, 360, 36))
    for y, r in ((.085, .040), (.050, .0405), (.020, .043), (-.030, .050)):
        rings.append([m.add((r * np.sin(t), y, r * np.cos(t) * .96 - .004), uv((674 + 62 * np.sin(t), np.interp(y, (-.03, .085), (612, 566))))) for t in turns])
    for a, b in zip(rings, rings[1:]):
        for i in range(10): k = (i + 1) % 10; m.quad(b[i], b[k], a[k], a[i])
    return m


def tube(rows, sides=10):
    m = Mesh(); rings = [[m.add((r * np.sin(t), y, r * np.cos(t)), (t, y * 8)) for t in np.linspace(0, 2 * np.pi, sides, False)] for y, r in rows]
    for a, b in zip(rings, rings[1:]):
        for i in range(sides): k = (i + 1) % sides; m.quad(b[i], b[k], a[k], a[i])
    top = m.add((0, rows[0][0], 0), (0, 0)); m.f += [(top, rings[0][i], rings[0][(i + 1) % sides]) for i in range(sides)]
    return m


def flag(w=.042, h=.028):
    """The cube of the channel, the same picture on four sides."""
    m = Mesh()
    for t in range(4):
        c, s = np.cos(t * np.pi / 2), np.sin(t * np.pi / 2)
        p = [m.add((x * c + w * s, y, -x * s + w * c), (.5 + x / w / 2, .5 - y / h / 2)) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]; m.quad(*p)
    for y in (h, -h): p = [m.add((x, y, z), (.03, .06)) for x, z in ((-w, -w), (w, -w), (w, w), (-w, w))]; m.quad(*p)
    return m


def smooth(m, crease=62):
    """Light goes softly over the folds, only edges sharper than the crease stay hard."""
    v, at, f = np.array(m.v), np.array(m.at), np.array(m.f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); size = np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    place = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].reshape(-1)[f]; around = {}
    for i, corners in enumerate(place):
        for c in set(corners): around.setdefault(c, []).append(i)
    unit = n / size; out = np.zeros((len(f), 3, 3))
    for i, corners in enumerate(place):
        for j, c in enumerate(corners): near = [k for k in around[c] if unit[k] @ unit[i] > np.cos(np.radians(crease))]; out[i, j] = n[near].sum(0) if near else unit[i]
    out = out.reshape(-1, 3); return v[f].reshape(-1, 3), out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None], at[f].reshape(-1, 2), np.arange(len(f) * 3).reshape(-1, 3)


def hard(m):
    v, at, f = np.array(m.v), np.array(m.at), np.array(m.f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.repeat(n, 3, 0); return v[f].reshape(-1, 3), n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None], at[f].reshape(-1, 2), np.arange(len(f) * 3).reshape(-1, 3)


def cloth(brush, color, kind, name):
    """A tile is half a meter wide: woven, knitted or plain."""
    brush.save(name, brush.paint(color, 2, 1.5, 128, 128) if kind == 'plain' else brush.weave(color, 4, 84, depth=.09) if kind == 'woven' else brush.weave(color, 5, 40, depth=.22, ribs=True))


if __name__ == '__main__':
    folder = sys.argv[1]
    parts = {'coat': loft(), 'sweater': patch(SWEATER, .003), 'collar_edge': patch(COLLAR, .0080, .003, stand=True), 'lapel_edge': patch(LAPEL, .0045, .003), 'lapel': patch(LAPEL, .0105), 'collar': patch(COLLAR, .0135, stand=True), 'nape': nape(), 'neck': neck()}
    save({k: smooth(m) for k, m in parts.items()}, f'{folder}/reporter_body.glb',
         {'coat': 'coat', 'sweater': 'sweater', 'collar_edge': 'seam', 'lapel_edge': 'seam', 'lapel': 'lapel', 'collar': 'lapel', 'nape': 'lapel', 'neck': 'reporter_head'})
    ball = tube([(.112, .012), (.108, .022), (.096, .031), (.078, .0355), (.060, .034), (.044, .028), (.030, .021)]); handle = tube([(-.026, .015), (-.10, .0135), (-.215, .0115), (-.222, .006)], 8)
    save({'ball': smooth(ball), 'handle': smooth(handle), 'flag': hard(flag())}, f'{folder}/reporter_mic.glb', {'ball': 'foam', 'handle': 'seam', 'flag': 'flag'})
    brush = Brush(3, folder)
    for name, color, kind in (('coat', (54, 49, 56), 'woven'), ('lapel', (64, 58, 66), 'woven'), ('seam', (30, 27, 30), 'plain'), ('sweater', (44, 40, 48), 'knit'), ('foam', (56, 47, 47), 'woven'), ('hand', (182, 142, 122), 'plain')): cloth(brush, color, kind, 'reporter_' + name)
    im = Image.new('RGB', (384, 256), (52, 58, 128)); d = ImageDraw.Draw(im); d.rectangle((0, 224, 383, 255), fill=(40, 44, 100))
    d.text((190, 120), '86', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Italic.ttf', 208), fill=(226, 224, 226), anchor='mm'); im.save(f'{folder}/reporter_flag.png')
