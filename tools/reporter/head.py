"""Build the head of the reporter from the reference picture.
Usage: python head.py reference.png ../../game/assets/reporter

The head is modelled exactly in the pose of the picture: turned a little to the right and tilted.
In this pose every point of the mesh lies on its own pixel, so the picture itself is the texture.
Then the mesh is turned straight. Pixels below are pixels of the reference, 1402 x 1122.
Saves reporter_head.glb and three textures: mouth closed, open and wide open.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.append(str(Path(__file__).parent.parent / 'host_head'))
from mesh import Mesh, save
from texture import spline

YAW, ROLL, METERS = np.radians(19), np.radians(-10.2), .00063      # pose of the head, size of a pixel
EYES = np.array((734, 389.5))                                      # between the pupils
LEFT, TOP, WIDTH, HEIGHT = 480, 170, 420, 480                      # part of the picture used as the texture
LIGHT = 1.88                                                       # the picture is dimmed
rng = np.random.default_rng(6)

_turn = np.array([[np.cos(YAW), 0, np.sin(YAW)], [0, 1, 0], [-np.sin(YAW), 0, np.cos(YAW)]])
_tilt = np.array([[np.cos(ROLL), -np.sin(ROLL), 0], [np.sin(ROLL), np.cos(ROLL), 0], [0, 0, 1]])
POSE = _tilt @ _turn
FRONT = .080                                                       # from the axis of the head to the eyes
SHIFT = POSE @ (0, 0, FRONT)

# The straight head: height, half width, front, back. Meters, zero is between the eyes.
ROWS = np.array([
    (-.1135, .012, .062, .000), (-.110, .023, .073, .004), (-.100, .034, .079, .020), (-.088, .043, .079, .036), (-.078, .0495, .079, .048), (-.0705, .0535, .080, .056),
    (-.063, .0565, .079, .062), (-.054, .060, .079, .068), (-.045, .0635, .079, .074), (-.036, .066, .079, .080), (-.020, .069, .0795, .090), (-.007, .0705, .079, .096),
    (.007, .071, .080, .098), (.018, .071, .084, .099), (.036, .070, .085, .100), (.062, .066, .079, .098), (.090, .054, .062, .085)])
ACROSS = np.array([0, .085, .2, .34, .47, .62, .78, .91, 1.0])
# Push out (+) or in (-) at a row, for every column of ACROSS, in millimeters.
SHAPE = {.018: (1.5, 1, 0, .5, 1, .5, 0, 0, 0), .007: (3.5, 2, -3, -4, -3, -2, -1, 0, 0), -.007: (6.5, 4.5, -2, -3, -2.5, -1.5, 0, 0, 0),
         -.020: (11, 8, 0, 0, 0, 1, 1, 0, 0), -.036: (17, 13, 2, 0, .5, 1.5, 1.5, 0, 0), -.045: (18, 14, 6, 0, 0, .5, .5, 0, 0), -.054: (5, 4, 1, 0, 0, 0, 0, 0, 0),
         -.063: (4, 4, 2.5, 0, 0, 0, 0, 0, 0), -.0705: (3, 3, 2, 0, -1, 0, 0, 0, 0), -.078: (4.5, 4, 2.5, 0, 0, 0, 0, 0, 0), -.088: (0, 0, 0, 0, 0, 0, 0, 0, 0), -.100: (3, 3, 2, 1, 0, 0, 0, 0, 0)}

# Pixel of the picture: place on the straight face, millimeters. The depth is given where the face turns away.
LANDMARKS = {
    (687, 382): (-31, 0), (781, 398): (31, 0), (651, 374): (-46, 2), (708, 390): (-16, -2), (757, 394): (16, -1), (801, 398): (45, 1),  # eyes
    (660, 346): (-44, 20), (722, 357): (-10, 17), (759, 363): (9, 17), (803, 368): (44, 19),                                          # brows
    (742, 440): (0, -39), (709, 450): (-13, -45), (752, 455): (13, -45), (729, 458): (0, -49),                                        # nose
    (680, 487): (-23, -70), (750, 497): (23, -70), (724, 482): (0, -64), (720, 512): (0, -83),                                        # mouth
    (710, 552): (0, -112), (655, 531): (-30, -104, 55), (627, 512): (-42, -93, 40), (748, 540): (30, -100, 52),                     # chin
    (617, 480): (-55, -70, 28), (613, 446): (-64, -30, 25), (802, 432): (64, -24, 30), (788, 480): (51, -54, 34), (768, 515): (40, -82, 38),  # cheeks
    (742, 275): (0, 72), (690, 292): (-34, 62), (800, 308): (45, 58)}                                                                 # forehead

# The hair, from the crown down: the edge of the outline and the edge of the face. Four or more points give the whole row.
CROWN = (745, 186)
LEFT_HAIR = [
    [(664, 193), (738, 200)], [(622, 199), (735, 216)], [(601, 228), (730, 237)], [(580, 258), (722, 266)], [(560, 288), (704, 274)], [(540, 315), (688, 296)],
    [(535, 345), (668, 328)], [(530, 380), (651, 357)], [(524, 410), (636, 384)], [(518, 440), (622, 412)], [(511, 472), (606, 446)], [(505, 503), (616, 478)],
    [(499, 524), (540, 520), (580, 517), (613, 508)], [(522, 534), (566, 543), (602, 552), (627, 542)]]
RIGHT_HAIR = [
    [(775, 205), (738, 200)], [(800, 220), (735, 216)], [(822, 236), (730, 237)], [(840, 250), (722, 266)], [(851, 262), (768, 281)], [(857, 285), (791, 288)],
    [(861, 305), (799, 308)], [(865, 335), (803, 338)], [(870, 370), (803, 370)], [(877, 405), (802, 404)], [(876, 427), (801, 434)], [(867, 446), (795, 460)],
    [(873, 490), (842, 496), (808, 500), (778, 498)], [(882, 552), (858, 536), (836, 568), (764, 571)]]
PARTING = (.026, .047, .066, .084)                                 # how far forward the parting comes, the first four rows
BETWEEN = (.36, .72)                                               # more points inside of a row


def view(p): return p @ POSE.T
def to_pixels(v): return EYES + np.stack([v[..., 0] - SHIFT[0], SHIFT[1] - v[..., 1]], -1) / METERS
def from_pixels(q): q = np.asarray(q, float); return np.stack([(q[..., 0] - EYES[0]) * METERS + SHIFT[0], SHIFT[1] - (q[..., 1] - EYES[1]) * METERS], -1)
def uv(q): return (np.asarray(q, float) - (LEFT, TOP)) / (WIDTH, HEIGHT)


def skin(x, y):
    """How far forward the straight face comes at a place."""
    w, front = (np.interp(y, ROWS[:, 0], ROWS[:, i]) for i in (1, 2)); u = min(abs(x) / w, 1)
    push = [np.interp(u, ACROSS, np.array(SHAPE.get(h, np.zeros(9))) / 1000) for h in ROWS[:, 0]]
    return front * (1 - u ** 2.5) ** (1 / 2.1) + np.interp(y, ROWS[:, 0], push)


def warp():
    """Carries the pixels of the plain mesh to the pixels of the picture."""
    place = np.array([(p[0] / 1000, p[1] / 1000, p[2] / 1000 if len(p) == 3 else skin(p[0] / 1000, p[1] / 1000)) for p in LANDMARKS.values()])
    a = to_pixels(view(place)); b = np.array(list(LANDMARKS), float)
    print('landmarks move by', np.linalg.norm(a - b, axis=1).round().astype(int), 'pixels')
    return lambda q: spline(a, b, q)


def face():
    m = Mesh(); rings = []; fit = warp()
    for y, w, front, back in ROWS:
        push = np.array(SHAPE.get(y, np.zeros(9))) / 1000
        half = [(u * w, front * (1 - u ** 2.5) ** (1 / 2.1) + d) for u, d in zip(ACROSS, push)]
        behind = [(w * np.cos(t), -back * .86 * np.sin(t)) for t in np.radians((22, 45, 68))]
        right = half + behind; ring = [(-x, z) for x, z in right[:0:-1]] + right + [(0, -back * .86)]
        v = view(np.array([(x, y, z) for x, z in ring])); q = to_pixels(v)
        ahead = np.array([z > .012 for x, z in ring]); near = fit(q); q = np.where(ahead[:, None], near, q)
        v[:, :2] = from_pixels(q)
        # the sides under the hair take a plain color of the cheek
        color = q.copy(); color[~ahead] = [(645, 452) if x < 0 else (776, 448) for x, z in np.array(ring)[~ahead]]
        rings.append([m.add(p, c) for p, c in zip(v, color)])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): k = (i + 1) % len(a); m.quad(a[i], a[k], b[k], b[i])
    low = m.add(np.mean([m.v[i] for i in rings[0]], 0), (706, 548)); top = m.add(np.mean([m.v[i] for i in rings[-1]], 0) + (0, .01, 0), (735, 240))
    n = len(rings[0])
    for i in range(n): k = (i + 1) % n; m.f += [(low, rings[0][k], rings[0][i]), (top, rings[-1][i], rings[-1][k])]
    return m


def hair(surface):
    m = Mesh(); v = np.array(surface.v); v = v[v[:, 2] > .0]; back = -POSE[:, 2]; middle = to_pixels(np.zeros(3))[0]
    def above(q):
        """The skin under a pixel."""
        p = from_pixels(q); d = np.linalg.norm(v[:, :2] - p, axis=1); i = np.argsort(d)[:4]; w = 1 / (d[i] + .001); return (v[i, 2] * w).sum() / w.sum()
    def panel(rows, side):
        out = []
        for n, row in enumerate(rows):
            outer, inner = np.array(row[0], float), np.array(row[-1], float)
            start = -.004; end = PARTING[n] if n < 4 else above(inner) + .008 if n < 13 else above(np.clip(inner, 0, (740, 540))) - .004
            pts = [np.array(p, float) for p in row] if len(row) == 4 else [inner + (outer - inner) * u for u in (1, *BETWEEN[::-1], 0)]
            line = []
            for j, q in enumerate(pts):
                u = np.linalg.norm(q - inner) / np.linalg.norm(outer - inner); z = start + (end - start) * np.sqrt(max(0, 1 - u ** 2.3))
                if 0 < j < 3: z += rng.normal(.003, .003)
                line.append(m.add((*from_pixels(q), z), q))
            out.append(line)
        return out
    left, right = panel(LEFT_HAIR, -1), panel(RIGHT_HAIR, 1); crown = m.add((*from_pixels(CROWN), -.012), (742, 192))
    for a, b in zip(left, left[1:]):
        for i in range(3): m.quad(b[i], b[i + 1], a[i + 1], a[i])
    for a, b in zip(right, right[1:]):
        for i in range(3): m.quad(b[i + 1], b[i], a[i], a[i + 1])
    for i in range(3): m.f += [(left[0][i], left[0][i + 1], crown), (right[0][i + 1], right[0][i], crown)]
    # around the back of the head, from one edge of the outline to the other
    rows = []
    for n, (a, b) in enumerate(zip(left, right)):
        A, B = m.v[a[0]], m.v[b[0]]; t = np.clip((n + 1) / 7, 0, 1); deep = .122 * np.sqrt(1 - (1 - t) ** 2) * np.interp(n, (9, 13), (1, .86)); line = [a[0]]
        for k, s in enumerate(np.radians((22, 46, 70, 90, 90, 110, 134, 158))):   # the middle twice: the halves have their own locks
            u = .5 - .5 * np.sign(np.cos(s)) * abs(np.cos(s)) ** .8; p = A + (B - A) * u + back * deep * np.sin(s) ** .75
            if n < 13 and s != np.pi / 2: p = p + rng.normal(0, .0028, 3)
            src = (LEFT_HAIR if k < 4 else RIGHT_HAIR)[max(n, 1)]          # locks of the front, mirrored
            q = np.array(src[0], float) + (np.array(src[-1], float) - src[0]) * (.40, .88, .45, .80, .80, .45, .88, .40)[k]
            line.append(m.add(p, q))
        rows.append(line + [b[0]])
    for a, b in zip(rows, rows[1:]):
        for i in (0, 1, 2, 3, 5, 6, 7, 8): m.quad(a[i], a[i + 1], b[i + 1], b[i])
    m.f += [(rows[0][i + 1], rows[0][i], crown) for i in (0, 1, 2, 3, 5, 6, 7, 8)]
    return m


def lining(shell):
    """The dark inner side of the back of the hair, seen under the chin and behind the neck."""
    m = Mesh(); behind = {i for i, p in enumerate(shell.v) if (p @ POSE)[2] < .004}
    m.v = [p * (.97, 1, .97) for p in shell.v]; m.at = [np.array((770., 548.))] * len(m.v)
    m.f = [(a, c, b) for a, b, c in shell.f if {a, b, c} <= behind]; return m


def arrays(m, hard):
    """Turns the mesh straight and gives it normals."""
    v, at, f = np.array(m.v) @ POSE, uv(m.at), np.array(m.f)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if hard: v, at, normal, f = v[f].reshape(-1, 3), at[f].reshape(-1, 2), np.repeat(n, 3, 0), np.arange(len(f) * 3).reshape(-1, 3)
    else:
        normal = np.zeros_like(v)
        for i in range(3): np.add.at(normal, f[:, i], n)
    return v, normal / np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None], at, f


def outline_mask():
    from PIL import ImageDraw
    points = [CROWN] + [r[0] for r in RIGHT_HAIR] + [(858, 536), (836, 568), (764, 571), (742, 572), (744, 615), (608, 615), (606, 552), (566, 543), (522, 534)] + [r[0] for r in LEFT_HAIR[-2::-1]]
    im = Image.new('L', (WIDTH, HEIGHT)); c = np.array(points, float) - (LEFT, TOP); mid = np.array((225, 200))
    ImageDraw.Draw(im).polygon([tuple(p + (mid - p) / np.linalg.norm(mid - p) * 5) for p in c], fill=255); return np.asarray(im) > 0


def texture(picture):
    a = np.asarray(Image.open(picture).convert('RGB').crop((LEFT, TOP, LEFT + WIDTH, TOP + HEIGHT)), float) * LIGHT
    known = outline_mask().astype(float); a = a * known[..., None]
    while (known == 0).any():                                      # grow the hair outwards over the street
        s = np.zeros_like(a); n = np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(a, (dy, dx), (0, 1)); n += np.roll(known, (dy, dx), (0, 1))
        new = (known == 0) & (n > 0); a[new] = s[new] / n[new][:, None]; known[new] = 1
    return a


def talk(a, gap):
    """Moves the lower lip and the chin down by gap pixels and shows the dark inside."""
    out = a.copy(); chin = 548 - TOP; teeth = np.array((176, 160, 148.)); inside = np.array((44, 20, 22.))
    for x in range(684 - LEFT, 749 - LEFT):
        px = x + LEFT; line = np.interp(px, (682, 700, 722, 750), (490, 493, 496, 498)) - TOP; d = gap * max(0, 1 - abs((px - 717) / 33) ** 2.4) ** .8
        if d < 1: continue
        y = np.arange(int(round(line)), chin); src = line + (y - line - d) * (chin - line) / (chin - line - d)
        j = np.clip(src, line, chin - 1).astype(int); col = a[j, x].copy(); dark = y < line + d; col[dark] = inside
        if gap > 9: col[dark & (y < line + d * .26) & (abs(px - 717) < 23)] = teeth
        out[y, x] = col
    return out


if __name__ == '__main__':
    picture, folder = sys.argv[1:3]
    skin_mesh = face(); shell = hair(skin_mesh)
    save({'face': arrays(skin_mesh, False), 'hair': arrays(shell, True), 'lining': arrays(lining(shell), True)}, f'{folder}/reporter_head.glb', dict.fromkeys(('face', 'hair', 'lining'), 'reporter_head'))
    plain = texture(picture)
    for name, a in (('', plain), ('_open', talk(plain, 7)), ('_wide', talk(plain, 13))): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{folder}/reporter_head{name}.png')
